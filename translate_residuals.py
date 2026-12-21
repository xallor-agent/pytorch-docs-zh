"""Translate natural-language English residuals in community-based pages."""
from pathlib import Path
import concurrent.futures as cf, json, re
from lxml import html
from translate_missing import google

ROOT=Path(__file__).parent; SITE=ROOT/"site"
SKIP={"code","pre","script","style","math","kbd","samp","var","textarea"}
EN=re.compile(r"[A-Za-z]{2,}")
ZH=re.compile(r"[㐀-鿿]")

def candidate(node):
    p=node.getparent()
    while p is not None:
        if p.tag in SKIP or set((p.get("class") or "").lower().split()) & {"math","highlight","literal-block"}:
            return False
        p=p.getparent()
    s=node.strip()
    return len(s)>20 and len(EN.findall(s))>=4 and not ZH.search(s)

def pages_with_residuals():
    out=[]
    for line in (ROOT/"reviews/pages.jsonl").read_text(encoding="utf8").splitlines():
        row=json.loads(line)
        if any(x["kind"]=="long_english_runs" for x in row["language_review"]["signals"]):
            out.append(row["page"])
    return out

def translate_page(page):
    path=SITE/page; root=html.fromstring(path.read_text(encoding="utf8"))
    nodes=[x for x in root.xpath("//article//text()") if candidate(x)]
    keys=[]; seen=set()
    for n in nodes:
        k=n.strip()
        if k not in seen: seen.add(k); keys.append(k)
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        vals=dict(zip(keys,pool.map(google,keys)))
    dirty=False
    for n in nodes:
        k=n.strip(); v=vals.get(k)
        if not v or v==k: continue
        p=n.getparent()
        if getattr(n,"is_text",False): p.text=n.replace(k,v,1)
        else: p.tail=n.replace(k,v,1)
        dirty=True
    if dirty: path.write_bytes(html.tostring(root,encoding="utf8",doctype="<!DOCTYPE html>"))
    return page, len(keys), dirty

def main():
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument("--limit",type=int,default=0); args=ap.parse_args()
    todo=pages_with_residuals()
    if args.limit: todo=todo[:args.limit]
    print("pages",len(todo),flush=True)
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for i,(p,n,d) in enumerate(pool.map(translate_page,todo),1):
            if i%10==0: print(i,p,n,d,flush=True)
    print("done",len(todo))
if __name__=="__main__": main()
