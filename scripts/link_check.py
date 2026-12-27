"""Independent offline link and asset checker for every generated page."""
from fetch import ROOT, local_target, local_base
from site_path import base_path, site_url_path
from urllib.parse import unquote, urlsplit
from posixpath import normpath, dirname
from lxml import html
import json, collections

SITE=ROOT/'site'
pages={p.relative_to(SITE).as_posix() for p in SITE.rglob('*.html')}
missing=collections.Counter()
broken_by_page={}
external=collections.Counter()
localizable=collections.Counter()
localizable_by_page={}

def target_for(page,url):
    parts=urlsplit(url)
    path=unquote(parts.path)
    if not path: return None
    if path.startswith('/'):
        target=path.lstrip('/')
        base=base_path().strip('/')
        if base:
            if target == base:
                return 'index.html'
            prefix=base + '/'
            if target.startswith(prefix):
                return target[len(prefix):]
            return '@outside-base/' + target
        return target
    return normpath('/'+dirname(page)+'/'+path).lstrip('/')

for path in sorted(pages):
    try:
        root=html.fromstring((SITE/path).read_bytes(),parser=html.HTMLParser(huge_tree=True))
    except Exception as exc:
        broken_by_page[path]=[f'parse:{exc}']; continue
    bad=[]
    for base in root.xpath('//base[@href]/@href'):
        if dest := local_base(base):
            localizable[(path, base, dest)] += 1
            localizable_by_page.setdefault(path, []).append(f'{base} -> {dest}')
    for el in root.xpath('//*[@href or @src]'):
        if el.tag == 'base':
            continue
        for attr in ('href','src'):
            url=el.get(attr)
            if not url or url.startswith(('#','data:','mailto:','javascript:')):
                continue
            parts=urlsplit(url)
            if parts.scheme or parts.netloc:
                external[parts.netloc or parts.scheme]+=1
                if el.tag == 'a' and (dest := local_target(url)):
                    localizable[(path, url, dest)] += 1
                    localizable_by_page.setdefault(path, []).append(f'{url} -> /{dest}')
                continue
            target=target_for(path,url)
            if not target: continue
            # Fragment-only validation is handled by review.py. Here check the
            # resource itself, including local CSS/JS/image assets.
            if target not in pages and not (SITE/target).is_file():
                bad.append(f'{attr}:{url} -> {target}')
                missing[target]+=1
    if bad: broken_by_page[path]=sorted(set(bad))

report={
    'pages':len(pages),
    'pages_with_broken_internal_resources':len(broken_by_page),
    'broken_references':sum(len(v) for v in broken_by_page.values()),
    'missing_targets':missing.most_common(100),
    'external_hosts':external.most_common(30),
    'localizable_official_references':sum(localizable.values()),
    'pages_with_localizable_official_references':len(localizable_by_page),
    'localizable_official_examples':[
        f'{page}: {url} -> {site_url_path(dest)}' for (page, url, dest), _ in localizable.most_common(20)
    ],
    'pages':len(pages),
}
(ROOT/'reviews/link_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
(ROOT/'reviews/link_check_details.json').write_text(json.dumps(broken_by_page,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
print(json.dumps(report,ensure_ascii=False))
