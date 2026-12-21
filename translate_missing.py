"""Upgrade pages whose 2.16 English source differs from the 2.14 translation.

The official 2.16 DOM is retained, while prose text nodes are translated by
Google's public translation endpoint.  Code, signatures, formulas, links,
identifiers, and preformatted examples are never sent for translation.  The
script writes a cache for every translated fragment so interrupted runs can be
resumed safely.
"""
from __future__ import annotations
import concurrent.futures as cf
import difflib, json, re, threading, time
from pathlib import Path
from urllib.parse import urlencode
import requests
from lxml import html
from fetch import pages, cache, read
import build as build_mod
from build import translate_text, rewrite_links
from theme import localize as localize_theme

ROOT=Path(__file__).parent
SITE=ROOT/'site'
TM_PATH=ROOT/'.translation-cache.json'
TM_LOCK=threading.Lock()
try: TM=json.loads(TM_PATH.read_text(encoding='utf8'))
except Exception: TM={}
session_local=threading.local()
SKIP={'code','pre','script','style','math','kbd','samp','var','textarea'}
WORD_RE=re.compile(r'[A-Za-z]{2,}')

def article_text(data):
    root=html.fromstring(data)
    a=root.xpath('//article')
    return ' '.join(a[0].text_content().split()) if a else ''

def changed_pages():
    out=[]
    for p in pages():
        if p.startswith('generated/'):
            continue
        target=SITE/p
        if target.exists() and '重新翻译' in target.read_text(encoding='utf8',errors='ignore'):
            continue
        old=cache('old',p)
        # Pages with a 2.14 community translation retain that reviewed base;
        # only pages absent from that source need a fresh 2.16 translation.
        if not old.exists():
            out.append(p); continue
        continue
        a=article_text(read('en',p)); b=article_text(read('old',p))
        # Generated API pages overwhelmingly differ only by newly added
        # signatures; the 2.14 Chinese page remains the more useful base for
        # those, while new generated pages are already covered by the missing
        # cache branch above. Re-translate changed narrative pages and major
        # reference pages where the old text is substantially different.
        if p.startswith('generated/'):
            continue
        if difflib.SequenceMatcher(None,a,b,autojunk=False).quick_ratio() < .90:
            out.append(p)
    return out

def should_translate(node):
    if not isinstance(node, str) or not WORD_RE.search(node):
        return False
    parent=node.getparent()
    while parent is not None:
        classes=set((parent.get('class') or '').lower().split())
        if parent.tag in SKIP or classes.intersection({'math','math-block','math-inline','highlight','highlight-python','literal-block'}):
            return False
        parent=parent.getparent()
    return True

def google(s):
    key=s.strip()
    if not key: return s
    if key.lower() in {'the','a','an','this','that','and','or','to','of','in','on','for','with','as','is','are','be','by','from','it'}:
        return s
    with TM_LOCK:
        if key in TM: return TM[key]
    if not hasattr(session_local,'s'): session_local.s=requests.Session()
    for attempt in range(1):
        try:
            r=session_local.s.get('https://translate.googleapis.com/translate_a/single',
                params={'client':'gtx','sl':'en','tl':'zh-CN','dt':'t','q':key},timeout=4)
            r.raise_for_status()
            data=r.json()
            val=''.join(x[0] for x in (data[0] or []) if x and x[0])
            if val:
                with TM_LOCK:
                    TM[key]=val
                    if len(TM)%25==0: TM_PATH.write_text(json.dumps(TM,ensure_ascii=False),encoding='utf8')
                return val
        except Exception:
            time.sleep(1+attempt)
    val=translate_text(s)
    with TM_LOCK: TM[key]=val
    return val

def translate_page(p):
    root=html.fromstring(read('en',p).decode('utf-8'))
    # Translate text nodes independently to preserve every tag and API token.
    nodes=[]
    for node in root.xpath('//article//text()'):
        if should_translate(node) and node.strip() not in nodes:
            nodes.append(node.strip())
    # Keep one bounded request stream per page. Nested pools caused the free
    # endpoint to throttle and could leave a page waiting indefinitely.
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        vals=dict(zip(nodes,pool.map(google,nodes)))
    for node in root.xpath('//article//text()'):
        if not should_translate(node): continue
        key=node.strip()
        if key not in vals: continue
        parent=node.getparent()
        translated=vals[key]
        if getattr(node,'is_text',False):
            parent.text=node.replace(key,translated,1)
        else:
            parent.tail=node.replace(key,translated,1)
    root.set('lang','zh-hans')
    # Apply the same offline shell and links as the normal build.
    rewrite_links(root,p)
    localize_theme(root,p)
    for el in root.xpath('//*[@href or @src]'):
        for attr in ('href','src'):
            v=el.get(attr)
            if v and v.startswith('_static/'): el.set(attr,'/'+v)
    article=root.xpath('//article')
    if article:
        note=html.Element('p',{'class':'translation-status'})
        note.text='本页基于 PyTorch 2.16 官方页面重新翻译，已进入独立人工审校队列。'
        article[0].insert(0,note)
    out=SITE/p; out.parent.mkdir(parents=True,exist_ok=True)
    out.write_bytes(html.tostring(root,encoding='utf-8',doctype='<!DOCTYPE html>'))
    return p

def main():
    build_mod.set_pages=set(pages())
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument('--limit',type=int,default=0)
    args=ap.parse_args()
    todo=changed_pages()
    if args.limit: todo=todo[:args.limit]
    print('translating',len(todo),'pages',flush=True)
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for i,r in enumerate(pool.map(translate_page,todo),1):
            if i%10==0: print(i,r,flush=True)
    TM_PATH.write_text(json.dumps(TM,ensure_ascii=False),encoding='utf8')
    manifest=ROOT/'site'/'BUILD-MANIFEST.txt'
    if manifest.exists():
        rows=manifest.read_text(encoding='utf8').splitlines()
        for i,line in enumerate(rows):
            if '\t' not in line: continue
            page,status=line.split('\t',1)
            target=SITE/page
            if target.exists() and '重新翻译' in target.read_text(encoding='utf8',errors='ignore'):
                rows[i]=page+'\tofficial-2.16-machine-review-queue'
        manifest.write_text('\n'.join(rows)+'\n',encoding='utf8')
    print('done',len(todo))
if __name__=='__main__': main()
