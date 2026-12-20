"""Fetch the small set of image assets referenced by community pages."""
from pathlib import Path
from urllib.parse import urlsplit
from posixpath import normpath
from lxml import html
import concurrent.futures as cf, requests, re

ROOT=Path(__file__).parent; SITE=ROOT/'site'
missing=set()
for p in SITE.rglob('*.html'):
    try: root=html.fromstring(p.read_bytes())
    except Exception: continue
    for el in root.xpath('//*[@src or @href]'):
        src=el.get('src') or el.get('href','')
        clean=normpath('/'+urlsplit(src).path).lstrip('/')
        if clean.startswith('_images/') or clean.startswith('_static/img/'):
            rel=clean
            if not (SITE/rel).exists(): missing.add(rel)
def one(rel):
    out=SITE/rel; out.parent.mkdir(parents=True,exist_ok=True)
    for base in ('https://docs.pytorch.org/docs/2.16/','https://docs.pytorch.ac.cn/docs/2.14/'):
        try:
            r=requests.get(base+rel,timeout=15)
            if r.status_code==200 and r.content:
                out.write_bytes(r.content); return rel
        except Exception: pass
    return None
with cf.ThreadPoolExecutor(max_workers=8) as pool:
    done=list(pool.map(one,sorted(missing)))
print('requested',len(missing),'downloaded',sum(x is not None for x in done))
