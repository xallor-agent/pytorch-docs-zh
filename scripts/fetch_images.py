"""Fetch missing images and downloads only from the official site."""
from fetch import ROOT, BASE, TUTORIALS
from urllib.parse import urljoin, urlsplit
from lxml import html
import concurrent.futures as cf, requests
from site_path import public_path

SITE=ROOT/'site'
ASSETS=ROOT/'assets'
missing=set()
# The inline DCGAN animation exceeds libxml2's default text node limit.
parser=html.HTMLParser(huge_tree=True)
for p in SITE.rglob('*.html'):
    try: root=html.fromstring(p.read_bytes(),parser=parser)
    except Exception: continue
    page='/'+p.relative_to(SITE).as_posix()
    for el in root.xpath('//*[@src or @href]'):
        src=el.get('src') or el.get('href','')
        if src.startswith(('#','http:', 'https:', '//','data:')): continue
        rel=urlsplit(urljoin(page,src)).path.lstrip('/')
        if rel.startswith('docs/'):
            parts=rel.split('/',2)
            if len(parts)==3: rel=parts[2]
        if rel.startswith(('_images/', '_static/img/', '_downloads/', 'tutorials/_images/',
                           'tutorials/_downloads/', 'tutorials/_static/')):
            if not (ASSETS/rel).exists(): missing.add(rel)
def one(rel):
    out=SITE/public_path(rel); out.parent.mkdir(parents=True,exist_ok=True)
    try:
        url=TUTORIALS+rel.removeprefix('tutorials/') if rel.startswith('tutorials/') else BASE+rel
        r=requests.get(url,timeout=20)
        r.raise_for_status()
        if r.content and 'text/html' not in r.headers.get('Content-Type',''):
            asset = ASSETS / rel
            asset.parent.mkdir(parents=True, exist_ok=True)
            asset.write_bytes(r.content)
            out.write_bytes(r.content); return rel
    except requests.RequestException as exc:
        print(rel, exc)
    return None
with cf.ThreadPoolExecutor(max_workers=8) as pool:
    done=list(pool.map(one,sorted(missing)))
print('requested',len(missing),'downloaded',sum(x is not None for x in done))
if None in done:
    raise SystemExit(1)
