import concurrent.futures as cf, threading, zlib, requests, time, sys, gzip, re
from pathlib import Path
from urllib.parse import quote

local=threading.local()
base={'en':'https://docs.pytorch.org/docs/2.16/', 'zh':'https://docs.pytorch.ac.cn/docs/2.14/', 'old':'https://docs.pytorch.org/docs/2.14/'}
def pages():
    inventory=Path('objects.inv')
    if not inventory.is_file():
        r=requests.get(base['en']+'objects.inv',timeout=30)
        r.raise_for_status()
        if b'# Version: 2.16\n' not in r.content[:100]:
            raise ValueError("Expected PyTorch 2.16 inventory")
        inventory.write_bytes(r.content)
    b=inventory.read_bytes()
    if b'# Version: 2.16\n' not in b[:100]:
        raise ValueError("Expected PyTorch 2.16 inventory")
    text=zlib.decompress(b.split(b'\n',4)[-1]).decode()
    return sorted(set(re.findall(r' std:doc -1 (\S+\.html) ',text)))
def cache(lang,p):
    return Path('.cache',lang,p+'.gz')
def read(lang,p):
    return gzip.decompress(cache(lang,p).read_bytes())
def fetch(item):
    lang,p=item
    dest=cache(lang,p)
    if dest.exists(): return
    if not hasattr(local,'session'): local.session=requests.Session()
    for i in range(3):
        try:
            r=local.session.get(base[lang]+quote(p),timeout=30)
            if r.status_code==404: return (item,404)
            if r.status_code==429: time.sleep(20)
            r.raise_for_status()
            b=r.content
            if b'<article' not in b or (lang=='zh' and b'lang="zh' not in b[:500]): return (item,'invalid',r.url)
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(gzip.compress(b,compresslevel=2,mtime=0))
            return
        except Exception as e:
            if i==2: return (item,str(e))
            time.sleep(2+i)
if __name__=='__main__':
    import json
    moved=json.loads(Path('translations/moved.json').read_text(encoding='utf8'))
    jobs=[(lang,p if lang=='en' else moved.get(p,p)) for p in pages() for lang in (sys.argv[1:] or ['en','old','zh'])]
    jobs.extend([('en','genindex.html'),('en','py-modindex.html')])
    print(len(jobs),flush=True)
    with cf.ThreadPoolExecutor(12) as pool:
        for i,res in enumerate(pool.map(fetch,jobs)):
            if res: print(res,flush=True)
            if i%100==0: print(i, time.strftime('%H:%M:%S'),flush=True)
