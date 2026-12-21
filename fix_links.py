"""Normalize legacy Sphinx links to the actual offline 2.16 tree."""
from pathlib import Path
from urllib.parse import urlsplit
from posixpath import normpath, dirname
from lxml import html
import shutil

ROOT=Path(__file__).parent
SITE=ROOT/'site'
pages={p.relative_to(SITE).as_posix() for p in SITE.rglob('*.html')}
by_name={}
for p in pages:
    by_name.setdefault(Path(p).name,[]).append(p)
ALIASES={
    'jit_utils.html':'utils/jit.html',
    'benchmark_utils.html':'utils/benchmark.html',
    'checkpoint.html':'utils/checkpoint.html',
    'notes/cpu_threading_torchscript_inference.html':'cpu.html',
    'cpu_threading_torchscript_inference.html':'cpu.html',
    'generated/torch.utils.hipify.hipify_python.replace_math_functions.html':'utils.html',
    'torch.utils.hipify.hipify_python.replace_math_functions.html':'utils.html',
    'py-modindex.html':'index.html',
}

def resolve(page,url):
    parts=urlsplit(url)
    if not parts.path: return None
    path=parts.path
    target=(normpath('/'+dirname(page)+'/'+path).lstrip('/')
            if not path.startswith('/') else path.lstrip('/'))
    if target in pages or (SITE/target).is_file(): return target
    clean=normpath(path).lstrip('/')
    clean_name=Path(clean).name
    alias_key=next((key for key in ALIASES if clean.endswith(key) or clean_name==key),None)
    if alias_key:
        alias=ALIASES[alias_key]
        if clean.startswith('checkpoint') and (page.startswith('distributed/') or page=='distributed.html'):
            alias='distributed/checkpoint.html'
        return alias
    # Sphinx 2.14 often flattened a nested page name with dots.
    stem=Path(path).stem
    dotted=stem.replace('.', '/')+'.html'
    if dotted in pages: return dotted
    # Flattened Sphinx names replace only the first directory separator with a
    # dot, e.g. distributed.algorithms.join -> distributed/algorithms.join.
    if '.' in stem:
        first,rest=stem.split('.',1)
        dotted=first+'/'+rest+'.html'
        if dotted in pages: return dotted
    if stem.startswith('torch._foreach_'):
        candidate='generated/'+stem.replace('torch._foreach_','torch.foreach.',1)+'.html'
        if candidate in pages: return candidate
    name=Path(path).name
    choices=by_name.get(name,[])
    if len(choices)==1: return choices[0]
    # Prefer the current section, then the page's stem as a section.
    section=Path(page).parent.as_posix()
    same=[x for x in choices if Path(x).parent.as_posix()==section]
    if len(same)==1: return same[0]
    stemdir=Path(Path(page).stem)
    same=[x for x in choices if Path(x).parent.as_posix()==stemdir.as_posix()]
    if len(same)==1: return same[0]
    return None

changed=0
for page in sorted(pages):
    path=SITE/page
    try: root=html.fromstring(path.read_text(encoding='utf-8'))
    except Exception: continue
    dirty=False
    for el in root.xpath('//*[@href]'):
        url=el.get('href')
        if not url or url.startswith(('#','data:','mailto:','javascript:')): continue
        if url.lstrip('(').startswith(('http://','https://')):
            new=url.lstrip('(').rstrip(')')
            if new!=url: el.set('href',new); dirty=True
            continue
        if url.split('#',1)[0]=='context_method_mixins':
            el.set('href','/library.html#context_method_mixins'); dirty=True; continue
        parts=urlsplit(url)
        if parts.scheme or parts.netloc: continue
        clean_path=normpath(parts.path).lstrip('/')
        if '_sources/' in clean_path:
            source=clean_path[clean_path.index('_sources/'):]
            new='https://docs.pytorch.org/docs/2.16/'+source
            if new!=url: el.set('href',new); dirty=True
            continue
        if parts.path.lstrip('/').startswith('cdn-cgi/'):
            el.set('href','#'); dirty=True; continue
        target=resolve(page,url)
        if target is None: continue
        suffix=''
        if '#' in url: suffix='#'+url.split('#',1)[1]
        elif '?' in url: suffix='?'+url.split('?',1)[1]
        new='/'+target+suffix
        if el.get('href')!=new:
            el.set('href',new); dirty=True
    for el in root.xpath('//*[@src]'):
        src=el.get('src','')
        if 'cdn-cgi/' in src:
            if src: el.set('src',''); dirty=True
    if dirty:
        path.write_bytes(html.tostring(root,encoding='utf-8',doctype='<!DOCTYPE html>'))
        changed+=1
# Theme agent supplied the complete bundle after the initial build.
assets=ROOT/'assets'/'_static'
if assets.exists(): shutil.copytree(assets,SITE/'_static',dirs_exist_ok=True)
# Keep the standard Sphinx index link usable offline.
gen=SITE/'genindex.html'
if not gen.exists():
    gen.write_text('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=/index.html#indices-and-tables"><title>索引</title><a href="/index.html#indices-and-tables">返回索引</a>',encoding='utf8')
print('changed',changed,'pages',len(pages))
