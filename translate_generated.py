"""Translate the short 2.16 generated API pages absent from the 2.14 site."""
from pathlib import Path
import concurrent.futures as cf
import build as build_mod
from fetch import pages
from translate_missing import translate_page, TM, TM_PATH

ROOT=Path(__file__).parent
def auto_pages():
    rows=(ROOT/'site/BUILD-MANIFEST.txt').read_text(encoding='utf8').splitlines()
    return [line.split('\t',1)[0] for line in rows
            if '\t' in line and line.endswith('auto-2.16') and line.startswith('generated/')]
def main():
    build_mod.set_pages=set(pages())
    todo=auto_pages()
    print('translating',len(todo),'generated pages',flush=True)
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for i,p in enumerate(pool.map(translate_page,todo),1):
            if i%10==0: print(i,p,flush=True)
    manifest=ROOT/'site'/'BUILD-MANIFEST.txt'
    rows=manifest.read_text(encoding='utf8').splitlines()
    for i,line in enumerate(rows):
        if '\t' not in line: continue
        p,_=line.split('\t',1)
        if p in todo: rows[i]=p+'\tofficial-2.16-machine-review-queue'
    manifest.write_text('\n'.join(rows)+'\n',encoding='utf8')
    TM_PATH.write_text(__import__('json').dumps(TM,ensure_ascii=False),encoding='utf8')
    print('done',len(todo))
if __name__=='__main__': main()
