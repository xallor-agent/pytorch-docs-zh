"""Verify each translated article against its official source, independently of translation."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json, re, time, argparse
from lxml import html
from urllib.parse import urljoin, urlsplit
from fetch import ROOT, pages, read, tutorial_path, local_target, local_href
from site_path import page_relative, public_path
from sources import ensure

REV=ROOT/"reviews"

def read_jsonl(path):
    with path.open(encoding='utf8') as stream:
        yield from map(json.loads, stream)

NUM=re.compile(r"\d+(?:\.\d+)*")
MONTHS="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DATE=re.compile(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d+), (\d{4})")
CNDATE=re.compile(r"(\d{4})\s*年\s*(\d+)\s*月\s*(\d+)\s*日")
def digest(data):
    return sha256(data.replace(b'\r\n',b'\n')).hexdigest()

def article_bytes(data):
    start=data.index(b'<article')
    return data[start:data.index(b'</article>',start)+len(b'</article>')]

def article_hash(data):
    return digest(article_bytes(data))

def body(data):
    markup = article_bytes(data).decode("utf8").replace('\r\n','\n')
    # The upstream unquoted tag list makes "Debugging," an attribute name.
    # Match libxml2 2.11's recovery on 2.14 without altering the source snapshot.
    markup = markup.replace('data-tags=Distributed, Debugging, FlightRecorder>',
                            'data-tags=Distributed, Debugging FlightRecorder>')
    return html.fromstring(markup, parser=html.HTMLParser(huge_tree=True))

def canonical(node):
    return html.tostring(node,encoding='unicode',with_tail=False)

def canonical_href(n, page):
    href=n.get("href")
    if dest := local_target(href):
        href = local_href(href, dest, page)
    if page.startswith('tutorials/') or '/tutorials' in href:
        href=urljoin('https://docs.pytorch.org/'+page,href)
        if dest := tutorial_path(href):
            href=urlsplit(href)._replace(scheme='https',netloc='docs.pytorch.org',path='/'+dest).geturl()
    if href.startswith('/cdn-cgi/l/email-protection#') and '@' in n.text_content():
        href='mailto:'+n.text_content().strip()
    if href=='context_method_mixins': href=page_relative(page, 'library.html') + '#context_method_mixins'
    if href.endswith("py-modindex.html"): href=page_relative(page, 'py-modindex.html')
    if href.startswith('(https://'): href=href[1:].rstrip(')')
    return href

def inspect(root, page=''):
    for n in root.iter():
        if isinstance(n.tag,str) and n.get("href"):
            n.set("href", canonical_href(n, page))
    outline=[]; ids=[]; links=[]; maths=[]; sigs=[]; codes=[]; blocks=[]; numbers=[]; residual=[]
    for n in root.iter():
        if not isinstance(n.tag,str):
            continue
        outline.append((n.tag,n.get("class"),len(n)))
        if n.get("id"): ids.append(n.get("id"))
        if n.get("href"):
            links.append(n.get("href"))
        if n.tag=="code":codes.append(canonical(n))
        if n.tag=="pre":blocks.append(canonical(n))
        if n.tag=="dt" and "sig" in n.classes:sigs.append(canonical(n))
        if n.tag=="math" or "math" in n.classes or 'katex' in n.classes:maths.append(canonical(n))
        # Embedded animation data is executable content, not prose or numeric examples.
        if n.tag in ('script', 'style'):
            codes.append(digest(canonical(n).encode()))
        for s in (None if n.tag in ('script','style') else n.text,n.tail):
            if not s or not s.strip():continue
            s=DATE.sub(lambda m:f"{m[3]}-{MONTHS.index(m[1])+1}-{int(m[2])}",s)
            s=CNDATE.sub(lambda m:f"{m[1]}-{int(m[2])}-{int(m[3])}",s)
            numbers.extend(NUM.findall(s))
            if re.search(r'\b(?:[a-zA-Z]+\s+){4,}[a-zA-Z]+\b',s):
                parent=n if s==n.text else n.getparent()
                if parent is not None and not any(x.tag in ('pre','code','script','style','math','cite') or 'math' in x.classes or 'sig' in x.classes for x in (parent,*parent.iterancestors())):
                    residual.append(' '.join(s.split())[:150])
    return dict(structure=outline,anchors=ids,links=links,math=maths,signatures=sigs,code=codes,examples=blocks,numbers=sorted(numbers)),residual

def check(page):
    en=read('en',page)
    zh=(ROOT/'site'/public_path(page)).read_bytes()
    src,_=inspect(body(en),page)
    dst,residual=inspect(body(zh),page)
    checks={}
    for k,left in src.items():
        right=dst[k]
        v=dict(status="pass" if left==right else "warn",source_count=len(left),target_count=len(right))
        if left!=right:
            v["missing"]=[str(x)[:120] for x in (Counter(left)-Counter(right)).keys()][:5]
            v["extra"]=[str(x)[:120] for x in (Counter(right)-Counter(left)).keys()][:5]
        checks[k]=v
    return dict(page=page,source=dict(sha256=article_hash(en)),target=dict(sha256=article_hash(zh)),
                program_review=dict(status="pass" if src==dst else "warn",checks=checks),
                language_review=dict(status="pending",signals=[dict(kind="english_prose",examples=residual[:4])] if residual else []))

def main():
    ensure()
    ap=argparse.ArgumentParser()
    ap.add_argument("paths",nargs='*')
    args=ap.parse_args()
    paths=pages()
    out=REV/'pages.jsonl'
    rows={r['page']:r for r in read_jsonl(out)} if args.paths else {}
    if not set(args.paths)<=set(paths):raise ValueError('Invalid page path')
    with ProcessPoolExecutor(4) as pool:
        for r in pool.map(check,args.paths or paths,chunksize=10):
            rows[r['page']]=r
    if set(rows)!=set(paths):raise ValueError("Incomplete review")
    tmp=out.with_suffix('.tmp')
    with tmp.open('w',encoding='utf8',newline='\n') as f:
        for p in paths:f.write(json.dumps(rows[p],ensure_ascii=False)+'\n')
    tmp.replace(out)
    summary=dict(pages=len(rows),generated_at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
                 program_status_counts=Counter(r['program_review']['status'] for r in rows.values()),
                 warnings=Counter(k for r in rows.values() for k,v in r['program_review']['checks'].items() if v['status']!='pass'),
                 english_prose_signals=sum(bool(r['language_review']['signals']) for r in rows.values()),
                 language_review="See separately recorded decisions. Machine checks never approve a translation.")
    (REV/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print(summary)

if __name__=="__main__":main()
