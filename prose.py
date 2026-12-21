"""Chinese prose templates; numbered slots retain original inline markup."""
from pathlib import Path
from lxml import html
from fetch import read
import json, re, sys

ROOT = Path(__file__).resolve().parent

def article(page, lang="en"):
    source = read(lang, page).decode()
    return html.fromstring(source[source.index("<article"):source.index("</article>")+10])

def template(node):
    return " ".join(((node.text or "") + "".join(
        "{%d}" % i + (c.tail or "") for i,c in enumerate(node))).split())

def show(page):
    print(page)
    for i, node in enumerate(article(page).xpath(".//p")):
        labels = [" ".join(c.text_content().split())[:60] for c in node]
        print(i, template(node), labels or "")

if __name__ == "__main__":
    for name in sys.argv[1:]:
        show(name if name.endswith(".html") else "generated/torch."+name+".html")

from collections import Counter
from functools import lru_cache
from theme import _TEXT

WORDS = {**_TEXT,
    "PyTorch documentation":"PyTorch 文档", "Indices and tables":"索引和表格","Python Module Index":"Python 模块索引",
    "Stable (API-Stable):":"稳定（API 稳定）：", "Unstable (API-Unstable):":"不稳定（API 不稳定）：",
    "PyTorch Overview":"PyTorch 概览","Get Started":"开始使用","Learn the Basics":"学习基础知识",
    "Meta device":"Meta 设备","Torch Environment Variables":"Torch 环境变量",
    "Automatic Mixed Precision examples":"自动混合精度示例","PyTorch Custom Operators Landing Page":"PyTorch 自定义算子入口",
    "Extending torch.func with autograd.Function":"使用 autograd.Function 扩展 torch.func",
    "Getting Started on Intel GPU":"Intel GPU 入门","Gradcheck mechanics":"梯度检查机制","HIP (ROCm) semantics":"HIP（ROCm）语义",
    "Features for large-scale deployments":"大规模部署功能","LibTorch Stable ABI":"LibTorch 稳定 ABI",
    "LocalTensor Tutorial: Single-Process SPMD Debugging":"LocalTensor 教程：单进程 SPMD 调试",
    "MKLDNN backend":"MKLDNN 后端","MPS backend":"MPS 后端","Multiprocessing best practices":"多进程最佳实践",
    "Out Notes":"out 参数说明","Windows FAQ":"Windows 常见问题","Contributing to PyTorch":"为 PyTorch 做贡献",
    "viable/strict CI Jobs":"viable/strict 持续集成任务","Index":"索引","Module Index":"模块索引",
    "Deprecated since version This:":"弃用提示：","Parameters":"参数","Keyword Arguments":"关键字参数",
    "Keyword arguments":"关键字参数","Returns":"返回值","Return type":"返回类型","Raises":"异常",
    "Example":"示例","Examples":"示例","Examples:":"示例：","Examples::":"示例：","Example:":"示例：","Shape:":"形状：","Shape":"形状",
    "Warning":"警告","Note":"注意","See also":"另请参阅","Tip":"提示","Important":"重要","Caution":"小心",
    "Variables":"变量","Attributes":"属性","Methods":"方法","Arguments":"参数","Yields":"生成值",
    "optional":"可选","broadcastable":"可广播","broadcast":"广播","sparse layouts":"稀疏布局","different precision":"不同的精度",
    "innermost":"最内层","returned index satisfies":"返回的索引满足的条件",
    "linear system":"线性方程组","invertible":"可逆","LU decomposition with partial pivoting":"部分选主元的 LU 分解",
    "permutation matrix":"置换矩阵","LU decomposition without pivoting":"不选主元的 LU 分解","may not exist":"可能不存在",
    "full QR decomposition":"完全 QR 分解","reduced QR decomposition":"简化 QR 分解",
    "least squares problem":"最小二乘问题","condition number":"条件数","full description of these drivers":"这些驱动程序的完整说明",
    "full SVD":"完全 SVD","reduced SVD":"简化 SVD","Sampling width.":"采样位宽。","Sampling bias.":"采样偏差。",
}
SLOT = re.compile(r"\{(\d+)\}")
CJK = re.compile("[\u3400-\u9fff]")
DIGITS = re.compile(r"[0-9]+(?:\.[0-9]+)*")
PROTECTED = {"code","pre","math","script","style","kbd","samp","var","textarea","svg"}
BLOCKS = {"p","h1","h2","h3","h4","h5","h6","dt","caption","figcaption","th","td","li","dd","label","summary","blockquote","div","span","a","strong","em","b","i","small","sup","sub","cite"}
def protected(n):
    return (not isinstance(n.tag,str) or n.tag in PROTECTED or
            not {"sig","math","katex","katex-display","math-block","highlight","headerlink","pre","literal","viewcode-link"}.isdisjoint(n.classes))

def units(root):
    if protected(root):
        return
    if root.tag in BLOCKS and (root.text or any(c.tail for c in root)):
        yield root
    for c in root:
        yield from units(c)

def put(node, text):
    parts = SLOT.split(text)
    if parts[1::2] != list(map(str, range(len(node)))):
        raise ValueError((template(node), text))
    node.text = parts[0] or None
    for c,tail in zip(node, parts[2::2]):
        c.tail = tail or None

def label(n, page):
    value = (n.text or '').strip()
    if n.tag == 'cite':
        if value == 'n times n':
            return 'n × n'
        return "全局" if value=="the" and page.endswith(".einsum.html") else None
    if n.tag in ('em','strong','span','a'):
        special = {"or":"或", "not":"不", "When":"当","is":"为","(default)":"（默认）"}
        if value in special:
            return special[value]
    return WORDS.get(value)

@lru_cache(None)
def curated():
    entries={}
    for path in sorted((ROOT/'translations').glob("*.json")):
        if path.name == "moved.json":
            continue
        group=json.loads(path.read_text(encoding="utf8"))
        if entries.keys() & group.keys():
            raise ValueError("Duplicate page: "+path.name)
        entries.update(group)
    return entries

WORDS.update({"Functional optimizer API":"函数式优化器 API", "AdamW with BF16 optimizer state":"使用 BF16 优化器状态的 AdamW"})
WORDS.update({
    "broadcasting to a common shape":"广播到共同的形状","type promotion":"类型提升",
    "Default gradient layouts":"默认梯度布局","Stream semantics of backward passes":"反向传播的流语义",
    "Disallowing implicit gradient accumulation":"禁止隐式梯度累加","Pinned host memory pools":"主机锁页内存池",
    "Algorithm 1":"算法 1","implementation":"具体实现","backend":"后端",
    "Quantized data in the logical input shape and":"与输入逻辑形状相同的量化数据，以及对应的缩放因子。",
    "CI Integration":"持续集成（CI）接入","NOT":"不","after":"之后","link":"链接","here":"此处",
    "Quickstart":"快速入门","Train script":"训练脚本","Metrics":"指标","Control Plane":"控制平面",
    "Subprocess Handling":"子进程处理","Utilities":"实用工具","Rendezvous":"会合",
})

@lru_cache(None)
def phrases():
    result = {}
    for f in sorted((ROOT/'translations/phrases').glob('*.json')):
        result.update(json.loads(f.read_text(encoding='utf8')))
    return result

def translate(page, root, memory=None):
    fixed=curated().get(page)
    used=set()
    if fixed:
        for tag, texts in fixed.items():
            nodes = root.xpath(".//"+tag)
            if len(nodes)!=len(texts):
                raise ValueError((page,len(nodes),len(texts)))
            for n,t in zip(nodes,texts):
                if t is not None:
                    if protected(n) or any(protected(a) for a in n.iterancestors()):
                        raise ValueError((page,"protected",tag,t))
                    put(n,t)
                    used.add(n)
    counts=Counter()
    leftovers=[]
    for n in units(root):
        if n in used:
            counts['direct']+=1
            continue
        s=template(n)
        if not re.search('[A-Za-z]',s):
            continue
        if s.startswith('Created On:'):
            n.text=n.text.replace('Created On:', '创建日期：').replace('Last Updated On:', '更新日期：')
            counts['date']+=1
            continue
        if s in phrases() and n.tag not in ('cite','sup','sub'):
            put(n,phrases()[s])
            counts['direct']+=1
            continue
        if not any((c.tail or '').strip() for c in n) and (new:=label(n,page)):
            n.text=n.text.replace(n.text.strip(),new)
            counts['label']+=1
            continue
        if not fixed and memory and (new:=memory.get((n.tag,s,identity(n)))):
            put(n,new)
            counts['reference']+=1
            continue
        if is_prose(s) and n.tag != 'cite' and not (n.tag=='em' and s=='of') and not s.startswith(('http://','https://')):
            leftovers.append(s)
    return counts,leftovers

def is_prose(s):
    text=SLOT.sub(" ",s)
    return bool(re.search(r"\b(?:[A-Za-z]+[ -]+){1,}[A-Za-z]+\b",text) or
                re.search(r"\b(?:is|are|for|this|input tensor|of|when|returns?|in-place|and|from|into|along|using|see|alias|with|if|the|can|must|to|by|an|on|its|between)\b",text,re.I))

def identity(n):
    def child(c):
        if not isinstance(c.tag,str):
            return ("comment", c.text)
        if 'math' in c.classes or c.tag=='math':
            return ('math',tuple(c.xpath(".//annotation/text()")))
        text=" ".join(c.text_content().split())
        return (str(c.tag), WORDS.get(text,text))
    return tuple(child(c) for c in n)

def exact_candidates(page):
    """Require a matching English source block AND its technical children.
    Old English and Chinese are paired only within the same section.
    No position in an older document ever selects a 2.16 paragraph.
    """
    from fetch import cache
    oldpage=moved().get(page,page)
    if not all(cache(lang, oldpage).exists() for lang in ('old','zh')):
        return {}
    old,zh=(article(oldpage, lang) for lang in ('old','zh'))
    def blocks(root):
        from collections import defaultdict
        result=defaultdict(list)
        for n in units(root):
            if not template(n) or n.tag in ('div','dd','li','th','td') and len(n):
                continue
            anchor=next((a.get('id') for a in n.iterancestors() if a.get('id')),None)
            result[anchor,n.tag].append(n)
        return result
    src,dst=blocks(old),blocks(zh)
    result={}
    for group, items in src.items():
        refs=dst.get(group,[])
        if len(items)!=len(refs):
            continue
        for n,r in zip(items,refs):
            s,t=template(n),template(r)
            if not CJK.search(t) or not re.search('[a-zA-Z]',s) or n.get('id')!=r.get('id'):
                continue
            if len(n)!=len(r) or Counter(DIGITS.findall(s))!=Counter(DIGITS.findall(t)):
                continue
            if identity(n)!=identity(r) or n.tag=='cite':
                continue
            if re.search(r'\b(?:[a-zA-Z]+\s+){4}[a-zA-Z]+\b',t) or any(k in t for k in ('火炬','火把','湿纸巾','弹性剂','�')):
                continue
            key=(n.tag,s,identity(n))
            if key in result and result[key]!=t:
                result[key]=None
            else:
                result[key]=t
    return result

@lru_cache(None)
def moved():
    return json.loads((ROOT/'translations/moved.json').read_text(encoding='utf8'))

