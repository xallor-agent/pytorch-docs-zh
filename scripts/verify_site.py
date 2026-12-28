"""Validate the generated site against the versioned sources and accepted articles."""
import json
from posixpath import relpath
from xml.etree import ElementTree as ET

from fetch import INDEXES, ROOT, VERSION, cppdocs_indexes, docs_pages, pages as source_pages, read
from review import REV, article_hash, read_jsonl
from review_queue import current, records
from search import utility_pages
from sources import ensure
from site_path import archive_build, base_path, public_path
from theme import SITE_URL, indexable_url
from upgrade import baseline


def sitemap_urls(path):
    return sorted(loc.text for loc in ET.parse(path).findall('{*}url/{*}loc'))


def verify():
    site = ROOT / 'site'
    accepted = baseline()
    reports = {r['page']: r for r in read_jsonl(REV / 'pages.jsonl')}
    reviews = records()
    all_pages = set(source_pages())
    pages = set(docs_pages()) if archive_build() else all_pages
    if (not pages or accepted['version'] != VERSION or set(reports) != all_pages
            or set(accepted['pages']) != all_pages):
        raise ValueError('Missing or outdated baseline')
    files = list(site.rglob('*'))
    if any(f.is_symlink() for f in files):
        raise ValueError('Unexpected symlink in site')
    actual = {f.relative_to(site).as_posix() for f in files if f.suffix == '.html'}
    indexes = set(INDEXES)
    if not archive_build():
        indexes.update(cppdocs_indexes())
    utilities = utility_pages()
    expected_html = {public_path(p) for p in pages | indexes | utilities}
    if actual != expected_html:
        raise ValueError('HTML inventory does not match the reviewed site')
    docs_prefix = base_path().strip('/')
    index = json.loads((site / docs_prefix / 'search_assets/search-index.json').read_bytes())
    utility = {public_path(p) for p in utilities}
    expected_search = {relpath(p, docs_prefix) for p in expected_html - utility}
    expected_search_urls = {p for p in expected_html - utility}
    if ({row['p'] for row in index} != expected_search or
            {row['u'] for row in index} != expected_search_urls):
        raise ValueError('Search index does not match HTML inventory')
    docs_urls, tutorial_urls, cppdocs_urls = set(), set(), set()
    for page in sorted(pages | indexes | utilities):
        data = (site / public_path(page)).read_bytes()
        if url := indexable_url(page, data):
            if page.startswith('tutorials/'):
                tutorial_urls.add(url)
            elif page.startswith('cppdocs/'):
                cppdocs_urls.add(url)
            else:
                docs_urls.add(url)
        if page not in pages:
            continue
        report, review = reports[page], reviews.get(page)
        en, zh = article_hash(read('en', page)), article_hash(data)
        if (not current(review, en, zh) or review['decision'] != 'pass'
                or report['source']['sha256'] != en or report['target']['sha256'] != zh
                or report['program_review']['status'] != 'pass'
                or accepted['pages'][page]['en'] != en or accepted['pages'][page]['zh'] != zh):
            raise ValueError(f'Not reviewed at this revision: {page}')
    if sitemap_urls(site / docs_prefix / 'sitemap.xml') != sorted(docs_urls):
        raise ValueError('Docs sitemap does not match indexable Chinese docs pages')
    tutorial_sitemap = site / 'tutorials' / 'sitemap.xml'
    if tutorial_urls and sitemap_urls(tutorial_sitemap) != sorted(tutorial_urls):
        raise ValueError('Tutorial sitemap does not match indexable Chinese tutorial pages')
    cppdocs_sitemap = site / 'cppdocs' / 'sitemap.xml'
    if cppdocs_urls and sitemap_urls(cppdocs_sitemap) != sorted(cppdocs_urls):
        raise ValueError('C++ API sitemap does not match indexable Chinese C++ API pages')
    robots = (site / 'robots.txt').read_text('utf8').splitlines()
    expected_robots = [f'Sitemap: {SITE_URL}{base_path().lstrip("/")}sitemap.xml']
    if tutorial_urls:
        expected_robots.append(f'Sitemap: {SITE_URL}tutorials/sitemap.xml')
    if cppdocs_urls:
        expected_robots.append(f'Sitemap: {SITE_URL}cppdocs/sitemap.xml')
    if any(line not in robots for line in expected_robots):
        raise ValueError('Missing sitemap in robots.txt')
    print(f'PyTorch {VERSION}: {len(pages)} accepted pages, {len(index)} search entries, '
          f'{len(docs_urls) + len(tutorial_urls) + len(cppdocs_urls)} sitemap URLs')


if __name__ == '__main__':
    ensure(VERSION)
    verify()
