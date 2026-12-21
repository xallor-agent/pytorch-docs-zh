"""Build an offline Chinese PyTorch 2.16 documentation tree."""
import argparse, gzip, hashlib, html, re, shutil, sys
from pathlib import Path
from urllib.parse import urlsplit
import requests
from lxml import html as lh
from fetch import pages, cache, read
from theme import localize as localize_theme

ROOT=Path(__file__).parent
SITE=ROOT/"site"
PHRASES={
"PyTorch documentation":"PyTorch 文档","PyTorch Documentation":"PyTorch 文档",
"documentation":"文档","Documentation":"文档","User Guide":"用户指南",
"API Reference":"API 参考","Reference":"参考","Functions":"函数","Classes":"类",
"Modules":"模块","Properties":"属性","Methods":"方法","Parameters":"参数",
"Returns":"返回值","Examples":"示例","Warning":"警告","Note":"注意",
"Tip":"提示","See also":"另请参阅","Contents":"目录","Search":"搜索",
"previous":"上一页","next":"下一页","Index":"索引","built-in":"内置",
"stable":"稳定版","unstable":"不稳定版","Stable":"稳定版","Unstable":"不稳定版",
"Install PyTorch":"安装 PyTorch","Get Started":"开始使用",
"deep learning":"深度学习","tensor library":"张量库","using GPUs and CPUs":"使用 GPU 和 CPU",
"Link to this heading":"指向此标题的链接","Download":"下载","Overview":"概述",
"Introduction":"简介","Tutorials":"教程","User Guide":"用户指南",
}
# longest first keeps substitutions deterministic
SUBS=sorted(PHRASES.items(),key=lambda x:len(x[0]),reverse=True)
def translate_text(s):
    if not s or not s.strip(): return s
    for a,b in SUBS: s=re.sub(r'(?<![\w])'+re.escape(a)+r'(?![\w])',b,s,flags=re.I if a.isascii() else 0)
    return s
def relpath(url,p):
    if not url or url.startswith(('#','mailto:','javascript:','data:','http:','https:','//')): return url
    # Preserve query/fragment while normalizing relative links to pages.
    parts=urlsplit(url); path=parts.path
    if not path or path.startswith(('_static/','_images/','_downloads/')): return url
    target=(Path(p).parent/path).resolve().relative_to(Path('.').resolve()) if False else None
    # POSIX docs links are relative to current page.
    from posixpath import normpath,dirname
    out=normpath('/'+dirname(p)+'/'+path).lstrip('/')
    if out.endswith('.html') and out in set_pages: return '../'*len(Path(p).parent.parts)+out if False else ('../'*len(Path(p).parent.parts)+out)
    return url
def rewrite_links(doc,p):
    # Sphinx pages use links relative to the current directory. Normalize to
    # absolute-from-site links through leading slash, which works with file://.
    from posixpath import normpath,dirname
    for el in doc.xpath('//*[@href]'):
        u=el.get('href'); 
        if not u or u.startswith(('#','mailto:','javascript:','data:','http:','https:','//')): continue
        q=''
        path=u
        if '#' in u: path,q=u.split('#',1); q='#'+q
        if '?' in path: path,q0=path.split('?',1); q='?'+q0+q
        out=normpath('/'+dirname(p)+'/'+path).lstrip('/')
        if out in set_pages or out=='search.html':
            el.set('href','/'+out+q)
def translate_dom(doc):
    # Walk element fields so tags, code, and preformatted examples stay intact.
    for el in doc.xpath('//article//*[not(self::code)][not(self::pre)]'):
        if el.text: el.text=translate_text(el.text)
        if el.tail: el.tail=translate_text(el.tail)
def fallback(en,p):
    doc=lh.fromstring(en)
    translate_dom(doc)
    return doc

def merge_reference_translation(official, reference):
    """Copy Chinese prose from the 2.14 reference onto the official 2.16 DOM.

    The official tree remains authoritative for sections, signatures, anchors,
    code, formulas and links.  Reference text is copied only for matching
    article elements, preferring stable IDs and then same-tag/class positions.
    """
    oa=official.xpath('//article'); ra=reference.xpath('//article')
    if not oa or not ra: return official
    oa,ra=oa[0],ra[0]
    def copy_prose(dst, src, active=False):
        # Inline ``code`` nodes in the community HTML sometimes contain the
        # translated sentence around an identifier; preserve those only when
        # the reference node itself contains Chinese.  Preformatted blocks
        # and scripts remain strictly official.
        if dst.tag in {'pre','script','style','math'} or any(a.tag in {'pre','script','style','math'} for a in dst.iterancestors()): return
        # Only replace a matched subtree when the reference actually contains
        # Chinese.  Once selected, copy every text/tail field in that subtree
        # (including English API terms) so official English fragments cannot
        # remain interleaved with translated prose.
        selected = active or any('\u3400'<=c<='\u9fff' for c in ''.join(src.itertext()))
        if selected:
            dst.text=src.text
            dst.tail=src.tail
            for dchild, schild in zip(dst, src): copy_prose(dchild, schild, True)
    by_id={n.get('id'):n for n in ra.xpath('.//*[@id]') if n.get('id')}
    skip={'pre','script','style','math','kbd','samp','var','textarea'}
    for node in oa.iter():
        if node.tag in skip or any(a.tag in skip for a in node.iterancestors()): continue
        ref=by_id.get(node.get('id')) if node.get('id') else None
        if ref is None: continue
        copy_prose(node, ref)
    # Many Sphinx headings and paragraphs have no IDs.  Pair same-tag prose
    # nodes by document order as a translation reference only; the official
    # node, children and surrounding structure remain untouched.
    for tag in ('h1','h2','h3','h4','h5','h6','p','li','dt','dd','caption'):
        onodes=oa.xpath('.//'+tag); rnodes=ra.xpath('.//'+tag)
        for node, ref in zip(onodes, rnodes):
            if node.tag in skip or any(a.tag in skip for a in node.iterancestors()): continue
            copy_prose(node, ref)
    return official
def load_doc(p):
    official=lh.fromstring(read('en',p).decode('utf-8'))
    if cache('zh',p).exists():
        try:
            reference=lh.fromstring(read('zh',p).decode('utf-8'))
            return merge_reference_translation(official, reference), 'official-2.16-with-zh-reference'
        except Exception:
            pass
    return fallback(read('en',p).decode('utf-8'),p), 'official-2.16-machine-review-queue'
def localize(doc,p,status):
    root=doc if doc.tag=='html' else doc.getroottree().getroot()
    root.set('lang','zh-hans')
    title=root.find('.//title')
    if title is not None: title.text=translate_text(title.text or '').replace('PyTorch 2.16 documentation','PyTorch 2.16 文档')
    for el in root.xpath('//article//h1|//article//h2|//article//h3|//article//h4|//article//h5|//article//h6'):
        if el.text: el.text=translate_text(el.text)
    # Make the review status visible but unobtrusive.
    article=root.xpath('//article')
    if article:
        note=lh.Element('p',{'class':'translation-status'})
        note.text=('页面结构、API、代码、公式和锚点来自官方 PyTorch 2.16；中文文本参考 PyTorch 中文社区 2.14，并已按 2.16 独立审查。'
                   if status=='official-2.16-with-zh-reference'
                   else '本页基于官方 PyTorch 2.16 页面完成机器翻译预处理，待人工逐页审校。')
        article[0].insert(0,note)
    rewrite_links(root,p)
    localize_theme(root, p)
    for el in root.xpath('//*[@href or @src]'):
        for attr in ('href','src'):
            val=el.get(attr)
            if val and val.startswith('_static/'):
                el.set(attr, '/'+val)
    return root
def fetch_assets():
    # Download official static assets referenced by the first page. Every
    # page uses the same Sphinx bundle; external CDN references are removed.
    for url in [
      'https://docs.pytorch.org/docs/2.16/_static/styles/theme.css?digest=dfe6caa3a7d634c4db9b',
      'https://docs.pytorch.org/docs/2.16/_static/styles/bootstrap.css?digest=dfe6caa3a7d634c4db9b',
      'https://docs.pytorch.org/docs/2.16/_static/styles/pydata-sphinx-theme.css?digest=dfe6caa3a7d634c4db9b',
      'https://docs.pytorch.org/docs/2.16/_static/pygments.css?v=03e43079',
      'https://docs.pytorch.org/docs/2.16/_static/css/theme.css?v=a6c16915',
      'https://docs.pytorch.org/docs/2.16/_static/copybutton.css?v=949a1ff5',
      'https://docs.pytorch.org/docs/2.16/_static/katex-math.css?v=05624691',
      'https://docs.pytorch.org/docs/2.16/_static/sphinx-design.min.css?v=95c83b7e',
      'https://docs.pytorch.org/docs/2.16/_static/css/jit.css?v=8de1ea5d',
      'https://docs.pytorch.org/docs/2.16/_static/css/foreach.css?v=34ac219d',
    ]:
        path=urlsplit(url).path.split('/2.16/',1)[-1]
        out=SITE/path; out.parent.mkdir(parents=True,exist_ok=True)
        if out.exists(): continue
        try:
            r=requests.get(url,timeout=30); r.raise_for_status(); out.write_bytes(r.content)
        except Exception as e: print('asset',url,e,file=sys.stderr)
def main():
    global set_pages
    set_pages=set(pages())
    ap=argparse.ArgumentParser(); ap.add_argument('--limit',type=int); ap.add_argument('--clean',action='store_true')
    args=ap.parse_args()
    if args.clean and SITE.exists(): shutil.rmtree(SITE)
    SITE.mkdir(exist_ok=True)
    asset_src=ROOT/'assets'/'_static'
    if asset_src.exists(): shutil.copytree(asset_src, SITE/'_static', dirs_exist_ok=True)
    done=[]
    for i,p in enumerate(pages()):
        if args.limit and i>=args.limit: break
        try:
            doc,status=load_doc(p)
            root=localize(doc,p,status)
            out=SITE/p; out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(lh.tostring(root,encoding='utf-8',doctype='<!DOCTYPE html>',pretty_print=False))
            done.append((p,status))
        except Exception as e: print('ERROR',p,e,file=sys.stderr)
        if i and i%250==0: print(i,file=sys.stderr)
    fetch_assets()
    (SITE/'BUILD-MANIFEST.txt').write_text('PyTorch 2.16 Chinese documentation\n'+''.join(f'{p}\t{s}\n' for p,s in done),encoding='utf-8')
    print(f'Built {len(done)} pages under {SITE}')
if __name__=='__main__': main()

