"""Fetch missing images and downloads only from the official 2.16 site."""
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
        if clean.startswith(('_images/', '_static/img/', '_downloads/')):
            rel=clean
            if not (SITE/rel).exists(): missing.add(rel)
def one(rel):
    out=SITE/rel; out.parent.mkdir(parents=True,exist_ok=True)
    try:
        r=requests.get('https://docs.pytorch.org/docs/2.16/'+rel,timeout=20)
        r.raise_for_status()
        if r.content and 'text/html' not in r.headers.get('Content-Type',''):
            out.write_bytes(r.content); return rel
    except requests.RequestException as exc:
        print(rel, exc)
    return None
with cf.ThreadPoolExecutor(max_workers=8) as pool:
    done=list(pool.map(one,sorted(missing)))
print('requested',len(missing),'downloaded',sum(x is not None for x in done))
if None in done:
    raise SystemExit(1)
