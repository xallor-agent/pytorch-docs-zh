"""Build the local site from the official versioned HTML, translating prose only."""
import argparse
import json
import re
import shutil
from concurrent.futures import ProcessPoolExecutor
from lxml import html
from posixpath import dirname
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET
from fetch import (CPPDOCS, ROOT, BASE, VERSION, INDEXES, TUTORIALS, cppdocs_indexes,
                   cppdocs_pages, docs_pages, pages, read, tutorials,
                   local_target, local_href, local_base)
from prose import translate
from review import body as article_body
from sources import ensure
from search import utility_pages
from site_path import archive_build, base_path, cppdocs_base, page_relative, public_path, public_url_path, site_url_path
from theme import SITE_URL, indexable_url, localize, page_metadata

SITE = ROOT / 'site'


def prune_stale_html(inventory):
    """Remove HTML pages that no longer belong to the current site inventory."""
    indexes = set(INDEXES)
    if not archive_build():
        indexes.update(cppdocs_indexes())
    allowed = {public_path(p) for p in set(inventory) | indexes | set(utility_pages())}
    site = SITE.resolve()
    for path in list(SITE.rglob('*.html')):
        rel = path.relative_to(SITE).as_posix()
        if rel in allowed:
            continue
        resolved = path.resolve()
        if not resolved.is_relative_to(site):
            raise ValueError(f'Refusing to prune outside site: {path}')
        resolved.unlink()

def write_sitemap(inventory):
    def write(path, selected):
        sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        for page in sorted(selected):
            if url := indexable_url(page, (SITE / public_path(page)).read_bytes()):
                ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = url
        ET.indent(sitemap)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(ET.tostring(sitemap, encoding="utf-8", xml_declaration=True))

    docs = [p for p in inventory if not p.startswith(('tutorials/', 'cppdocs/'))]
    tutorials = [p for p in inventory if p.startswith('tutorials/')]
    cppdocs = [p for p in inventory if p.startswith('cppdocs/')]
    write(SITE / base_path().strip('/') / 'sitemap.xml', docs)
    lines = [f"Sitemap: {SITE_URL}{base_path().lstrip('/')}sitemap.xml"]
    if tutorials:
        write(SITE / 'tutorials' / 'sitemap.xml', tutorials)
        lines.append(f"Sitemap: {SITE_URL}tutorials/sitemap.xml")
    if cppdocs:
        write(SITE / 'cppdocs' / 'sitemap.xml', cppdocs)
        lines.append(f"Sitemap: {SITE_URL}cppdocs/sitemap.xml")
    (SITE / 'robots.txt').write_text(
        "User-agent: *\nAllow: /\n\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
    )

def tutorial_links(doc, page):
    for notice in doc.xpath('//footer//p[@class="copyright"]'):
        notice.text = (notice.text or '').strip()
    sections = {n.getparent().get('id'): n for n in doc.xpath('//article//section/*[self::h1 or self::h2 or self::h3 or self::h4 or self::h5 or self::h6]')}
    first = doc.find('.//article//h1')
    if first is not None:
        sections[''] = first
    for link in doc.xpath('//nav[not(ancestor::article)]//a[starts-with(@href,"#") and (@href!="#" or contains(@class,"nav-link"))]'):
        heading = sections.get(link.get('href')[1:])
        if heading is None:
            continue
        if len(heading) and 'toc-backref' in heading[0].classes:
            heading = heading[0]
        children = [c for c in heading if 'headerlink' not in c.classes]
        if len(children) == len(link):
            link.text = heading.text
            for child, original in zip(link, children):
                child.tail = original.tail
    # A tutorial's relative links belong to the tutorials site, not /docs/.
    for node in doc.xpath('//*[@href or @src]'):
        attr = 'href' if node.get('href') else 'src'
        ref = node.get(attr)
        if not ref or ref.startswith(('#', '//', 'http:', 'https:', 'data:')):
            continue
        url = urljoin('https://docs.pytorch.org/' + page, ref)
        path = urlsplit(url).path.lstrip('/')
        if path == 'tutorials/_static/img/ray-data.png':
            node.set(attr, url)  # Missing upstream too; retain the official source.
        elif path.startswith('tutorials/_static/') and (ROOT/'assets'/path.removeprefix('tutorials/')).is_file():
            node.set(attr, page_relative(page, url.replace(TUTORIALS, '').lstrip('/')))
        elif path == 'tutorials/search.html':
            node.set(attr, page_relative(page, 'search.html'))
        elif path.startswith('tutorials/') and not path.startswith(('tutorials/_static/', 'tutorials/_images/', 'tutorials/_downloads/')) and path not in tutorials():
            node.set(attr, url)
    for script in doc.xpath('//script[not(@src)]'):
        if script.text and 'logo-white.svg' in script.text:
            script.text = re.sub(
                r'src="(?:\.\./)*_static/img/logo-white\.svg',
                'src="' + site_url_path('_static/img/logo-white.svg') + '"',
                script.text,
            )


def cppdocs_links(doc, page):
    """Keep local C++ API links relative and preserve missing upstream targets."""
    known = set(cppdocs_pages()) | set(cppdocs_indexes()) | {'cppdocs/search.html'}
    base = CPPDOCS + page.removeprefix('cppdocs/')
    for node in doc.xpath('//*[@href or @src]'):
        attr = 'href' if node.get('href') else 'src'
        ref = node.get(attr)
        if not ref or ref.startswith(('#', '//', 'http:', 'https:', 'data:', 'mailto:', 'javascript:', '(', '_sources/')):
            continue
        url = urljoin(base, ref)
        path = urlsplit(url).path.lstrip('/')
        if not path.startswith('cppdocs/'):
            continue
        rel = path[len('cppdocs/'):]
        if rel.startswith(('_static/', '_images/', '_downloads/')):
            if not (ROOT / 'assets' / rel).is_file():
                node.set(attr, url)
            continue
        dest = 'cppdocs/' + rel
        if dest in known:
            node.set(attr, local_href(url, dest, page))
        else:
            node.set(attr, url)


def build_page(page):
    raw = read('en', page)
    source = raw.decode('utf8')
    # Unclosed cards on the official gallery pages otherwise absorb the sidebar.
    if page in tutorials():
        source = source[:source.index('<article')] + '<article>' + source[source.index('</article>'):]
    doc = html.fromstring(source)
    body, = doc.xpath('//article')
    if page in tutorials():
        content = article_body(raw)
        content.tail = body.tail
        body.getparent().replace(body, content)
        body = content
    stats, pending = translate(page, body)
    localize(doc, page)
    if page in tutorials():
        tutorial_links(doc, page)
    if page.startswith('cppdocs/'):
        cppdocs_links(doc, page)
    for meta in doc.xpath('//meta[@http-equiv="Refresh"]'):
        content = meta.get('content', '')
        prefix, _, ref = content.partition('url=')
        ref = ref.strip("'")
        if dest := local_target(ref):
            meta.set('content', prefix + "url='" + local_href(ref, dest, page) + "'")
    for script in doc.xpath('//script[starts-with(@src,"/cdn-cgi/")]'):
        script.drop_tree()
    for node in doc.xpath('//base[@href]'):
        if base := local_base(node.get('href')):
            directory = dirname(page)
            marker = directory + '/index.html' if directory else 'index.html'
            expected = public_url_path(marker)[:-len('index.html')]
            if base != expected:
                raise ValueError(f'Unsupported base href on {page}: {base}')
            node.drop_tree()
    for node in doc.xpath('//*[@href]'):
        href = node.get('href')
        if node.tag == 'a' and (dest := local_target(href)):
            node.set('href', local_href(href, dest, page))
            if node.text in ('PyTorch Overview', 'Learn the Basics'):
                node.text = 'PyTorch 概览' if node.text == 'PyTorch Overview' else '学习基础知识'
        elif href.startswith('/cdn-cgi/l/email-protection#') and '@' in node.text_content():
            node.set('href','mailto:'+node.text_content().strip())
        elif href.startswith('/cdn-cgi/l/email-protection#') and page in tutorials():
            node.set('href', urljoin(TUTORIALS, href))
        elif '_sources/' in href and not href.startswith(('https:', 'http:')):
            prefix = CPPDOCS if page.startswith('cppdocs/') else BASE
            node.set('href', prefix + '_sources/' + href.split('_sources/')[-1])
        elif href.endswith('py-modindex.html') and not page.startswith('cppdocs/'):
            node.set('href', page_relative(page, 'py-modindex.html'))
        elif href.split('#')[0]=='context_method_mixins' and not page.startswith('cppdocs/'):
            node.set('href', page_relative(page, 'library.html') + '#context_method_mixins')
        elif href.startswith('(https://'):
            node.set('href',href[1:].rstrip(')'))
    for link in doc.xpath('//link[@rel="search" and @href]'):
        search = 'cppdocs/search.html' if page.startswith('cppdocs/') else 'search.html'
        link.set('href', page_relative(page, search))
    for node in doc.xpath('//link[starts-with(@href, "_static/")]'):
        if page.startswith('cppdocs/'):
            continue
        href = node.get('href')
        if page not in tutorials() or (ROOT/'assets'/urlsplit(href).path).is_file():
            node.set('href', site_url_path(href))
    page_metadata(doc.find('head'), page, body)
    out = SITE / public_path(page)
    out.parent.mkdir(exist_ok=True, parents=True)
    data = html.tostring(doc, encoding="utf-8", doctype="<!DOCTYPE html>")
    if page in tutorials():
        data = re.sub(rb'(?m)^[ \t]+$', b'', data)
    if data.count(b'<article')!=1 or len(data)>max(4_000_000,2*len(raw)):
        raise ValueError(page)
    temp = out.with_suffix('.html.tmp')
    temp.write_bytes(data)
    temp.replace(out)
    mode = "page" if stats["page"] else "phrases" if stats["direct"] else "source"
    return page, mode, stats, pending

def copy_assets(target_root, doc_base, doc_version):
    target_root.mkdir(parents=True, exist_ok=True)
    for entry in (ROOT / 'assets').iterdir():
        if entry.name in {'search', 'tutorials'}:
            continue
        dest = target_root / entry.name
        if entry.is_dir():
            shutil.copytree(entry, dest, dirs_exist_ok=True)
        else:
            shutil.copy2(entry, dest)
    for name in ('documentation_options.js', 'js/theme.js'):
        asset = target_root / '_static' / name
        asset.write_bytes(
            asset.read_bytes()
            .replace(b'__DOC_VERSION__', doc_version.encode())
            .replace(b'__DOC_BASE__', doc_base.encode())
        )
    wechat = target_root / 'community/wechat.html'
    if wechat.is_file():
        wechat.write_bytes(
            wechat.read_bytes()
            .replace(b'__DOC_PREFIX__', doc_base.lstrip('/').encode())
            .replace(b'__DOC_BASE__', doc_base.encode())
            .replace(b'__TUTORIAL_BASE__', public_url_path('tutorials/index.html')[:-len('index.html')].encode())
        )


def main():
    ensure(VERSION)
    parser = argparse.ArgumentParser()
    parser.add_argument("paths",nargs="*",help=f"Optional paths from the {VERSION} inventory")
    parser.add_argument("--jobs",type=int,default=4)
    args = parser.parse_args()
    inventory = (sorted(docs_pages()) if archive_build() else pages()) + INDEXES
    if not archive_build():
        inventory += cppdocs_indexes()
    todo = args.paths or inventory
    if not set(todo)<=set(inventory):
        raise ValueError(f"Not a {VERSION} inventory page")
    # Docs assets live beside the versioned docs; tutorial assets stay unversioned.
    docs_root = SITE / base_path().strip('/')
    copy_assets(docs_root, base_path(), VERSION)
    if not archive_build():
        tutorial_root = SITE / public_path('tutorials/index.html').rsplit('/', 1)[0]
        shutil.copytree(ROOT / 'assets' / 'tutorials', tutorial_root, dirs_exist_ok=True)
        if cppdocs_pages():
            copy_assets(SITE / cppdocs_base().strip('/'), cppdocs_base(), 'main')
    state = ROOT/'reviews'/'coverage.json'
    coverage = json.loads(state.read_text(encoding="utf8")) if args.paths and state.exists() else {}
    pending = {}
    with ProcessPoolExecutor(args.jobs) as pool:
        for i,(page,mode,stats,open_text) in enumerate(pool.map(build_page,todo,chunksize=6),1):
            coverage[page] = dict(mode=mode, **stats, possible_untranslated=len(open_text))
            if open_text:
                pending[page]=open_text
            if i%500==0:
                print(i,flush=True)
    if not args.paths:
        prune_stale_html(inventory)
    coverage_complete = set(coverage) == set(inventory)
    if all((SITE / public_path(page)).is_file() for page in inventory):
        write_sitemap(inventory)
        if coverage_complete:
            manifest=f"PyTorch {VERSION} Chinese documentation\n"
            manifest+="".join(
                f"{p}\tofficial-{'cppdocs' if p.startswith('cppdocs/') else VERSION}-{coverage[p]['mode']}\n"
                for p in inventory
            )
            (SITE/'BUILD-MANIFEST.txt').write_text(manifest, encoding='utf8',newline='\n')
    if coverage_complete:
        state.write_text(json.dumps(coverage,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8',newline='\n')
    name = 'partial' if args.paths else 'pending'
    (ROOT/'.cache').mkdir(exist_ok=True)
    (ROOT/'.cache'/f'{name}.json').write_text(json.dumps(pending,ensure_ascii=False),encoding='utf8')
    print(f"{len(todo)} pages built; {len(pending)} with possible untranslated text")

if __name__=="__main__":
    main()
