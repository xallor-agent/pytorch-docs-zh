"""Build the local site from the official versioned HTML, translating prose only."""
import argparse
import json
import re
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from lxml import html
from fetch import BASE, VERSION, INDEXES, pages, read
from prose import ROOT, translate
from theme import localize

SITE = ROOT / 'site'

def build_page(page):
    doc = html.fromstring(read('en', page).decode('utf8'))
    body, = doc.xpath('//article')
    stats, pending = translate(page, body)
    localize(doc, page)
    for script in doc.xpath('//script[starts-with(@src,"/cdn-cgi/")]'):
        script.drop_tree()
    for node in doc.xpath('//*[@href]'):
        href = node.get('href')
        if href.startswith('/cdn-cgi/l/email-protection#') and '@' in node.text_content():
            node.set('href','mailto:'+node.text_content().strip())
        elif '_sources/' in href and not href.startswith(('https:', 'http:')):
            node.set('href',BASE+'_sources/'+href.split('_sources/')[-1])
        elif href.endswith('py-modindex.html'):
            node.set('href','/py-modindex.html')
        elif href.split('#')[0]=='context_method_mixins':
            node.set('href','/library.html#context_method_mixins')
        elif href.startswith('(https://'):
            node.set('href',href[1:].rstrip(')'))
    for node in doc.xpath('//link[starts-with(@href, "_static/")]'):
        node.set('href','/'+node.get('href'))
    out = SITE / page
    out.parent.mkdir(exist_ok=True, parents=True)
    data = html.tostring(doc, encoding="utf-8", doctype="<!DOCTYPE html>")
    if data.count(b'<article')!=1 or len(data)>max(4_000_000,2*len(read('en',page))):
        raise ValueError(page)
    temp = out.with_suffix('.html.tmp')
    temp.write_bytes(data)
    temp.replace(out)
    mode = "page" if stats["page"] else "phrases" if stats["direct"] else "source"
    return page, mode, stats, pending

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("paths",nargs="*",help=f"Optional paths from the {VERSION} inventory")
    parser.add_argument("--jobs",type=int,default=4)
    args = parser.parse_args()
    inventory = pages() + INDEXES
    todo = args.paths or inventory
    if not set(todo)<=set(inventory):
        raise ValueError(f"Not a {VERSION} inventory page")
    shutil.copytree(ROOT/'assets'/'_static', SITE/'_static', dirs_exist_ok=True)
    for name in ('documentation_options.js', 'js/theme.js'):
        asset = SITE / '_static' / name
        asset.write_bytes(asset.read_bytes().replace(b'__DOC_VERSION__', VERSION.encode()))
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
    if set(coverage)==set(inventory):
        manifest=f"PyTorch {VERSION} Chinese documentation\n"
        manifest+="".join(f"{p}\tofficial-{VERSION}-{coverage[p]['mode']}\n" for p in inventory)
        (SITE/'BUILD-MANIFEST.txt').write_text(manifest, encoding='utf8',newline='\n')
        state.write_text(json.dumps(coverage,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8',newline='\n')
    name = 'partial' if args.paths else 'pending'
    (ROOT/'.cache'/f'{name}.json').write_text(json.dumps(pending,ensure_ascii=False),encoding='utf8')
    print(f"{len(todo)} pages built; {len(pending)} with possible untranslated text")

if __name__=="__main__":
    main()
