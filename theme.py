"""Offline Chinese theme adjustments for the PyTorch HTML tree.

``localize`` deliberately operates on the document shell only.  The article
node is excluded so generated API text and examples remain byte-for-byte
untouched.  It is safe to call this function more than once.
"""

from __future__ import annotations

from lxml import html
from fetch import VERSION


def _select(root, selector):
    """Small selector adapter; keeps lxml's optional cssselect package out."""
    table = {
        "article": ".//article",
        "head": ".//head",
        "head > title": ".//head/title",
        "head meta": ".//head/meta",
        "head script": ".//head/script",
        "script, iframe": ".//script | .//iframe",
        "head link": ".//head/link",
        "form": ".//form",
        "input": ".//input",
        ".version-switcher__button": ".//*[contains(concat(' ', normalize-space(@class), ' '), ' version-switcher__button ')]",
        "#google-search": ".//*[@id='google-search']",
        ".search-toggle-container": ".//*[contains(concat(' ', normalize-space(@class), ' '), ' search-toggle-container ')]",
    }
    if selector.startswith('link[href="'):
        value = selector[len('link[href="'):-2]
        return root.xpath(".//link[@href=$value]", value=value)
    return root.xpath(table[selector]) if selector in table else []


_TEXT = {
    "Install PyTorch": "安装 PyTorch",
    "User Guide": "用户指南",
    "Reference API": "API 参考",
    "Tutorials": "教程",
    "Community": "社区",
    "Contributing": "参与贡献",
    "PyTorch Main Components": "PyTorch 主要组件",
    "Developer Notes": "开发者笔记",
    "Accelerator Integration": "加速器集成",
    "torch.compiler": "torch.compiler",
    "torch.export": "torch.export",
    "Tensor Attributes": "张量属性",
    "Tensor Views": "张量视图",
    "Complex Numbers": "复数",
    "Quantization": "量化",
    "Modules": "模块",
    "Type Info": "类型信息",
    "torch.compiler API reference": "torch.compiler API 参考",
    "Understanding CUDA Memory Usage": "了解 CUDA 内存使用",
    "Distributed Data Parallel": "分布式数据并行",
    "Frequently Asked Questions": "常见问题",
    "Autograd mechanics": "Autograd 机制",
    "Broadcasting semantics": "广播语义",
    "CUDA semantics": "CUDA 语义",
    "Numerical accuracy": "数值精度",
    "Reproducibility": "可复现性",
    "Serialization semantics": "序列化语义",
    "Extending PyTorch": "扩展 PyTorch",
    "PyTorch Governance | Build + CI": "PyTorch 治理｜构建与 CI",
    "PyTorch Contribution Guide": "PyTorch 贡献指南",
    "PyTorch Design Philosophy": "PyTorch 设计理念",
    "PyTorch Governance | Mechanics": "PyTorch 治理｜机制",
    "PyTorch Governance | Maintainer Guide": "PyTorch 治理｜维护者指南",
    "PyTorch Governance | Maintainers": "PyTorch 治理｜维护者",
    "Search": "搜索",
    "Search the docs ...": "搜索文档……",
    "On this page": "本页目录",
    "Site navigation": "站点导航",
    "Version switcher list": "版本列表",
    "Go to": "前往",
    "Choose version": f"版本：{VERSION} 中文",
    "Version warning": "版本提示",
    "Previous": "上一页",
    "Next": "下一页",
    "Table of Contents": "目录",
    "Edit this page": "编辑此页",
    "Show Source": "查看源代码",
}


def _outside_article(doc):
    article = _select(doc, "article")
    article = article[0] if article else None
    from lxml.etree import iterwalk
    walk = iterwalk(doc, events=("start",))
    for _,node in walk:
        if node is article:
            walk.skip_subtree()
        else:
            yield node


_TUTORIAL_TEXT = {
    **_TEXT, "Section Navigation": "本节导航", "Intro": "入门", "Deep...": "深度学习…",
    "Compilers": "编译器", "Domains": "应用领域", "Distributed": "分布式",
    "Deep Dive": "深入学习", "Extension": "扩展", "Ecosystem": "生态系统", "More": "更多",
    "Getting Started with PyTorch": "PyTorch 入门", "Learning PyTorch": "学习 PyTorch",
    "Deep Learning with PyTorch: A 60 Minute Blitz": "用 PyTorch 学习深度学习：60 分钟快速入门",
    "Learn the Basics": "学习基础知识", "Quickstart": "快速入门", "Tensors": "张量",
    "Datasets & DataLoaders": "数据集与数据加载器", "Transforms": "变换",
    "Build the Neural Network": "构建神经网络", "Automatic Differentiation with": "自动微分：",
    "Optimizing Model Parameters": "优化模型参数", "Save and Load the Model": "保存与加载模型",
    "A Gentle Introduction to": "入门：", "Neural Networks": "神经网络",
    "Training a Classifier": "训练分类器", "Introduction to PyTorch - YouTube Series": "PyTorch 简介：YouTube 系列视频",
    "Learning PyTorch with Examples": "通过示例学习 PyTorch", "Rate this Page": "为本页评分",
    "Run in Google Colab": "在 Google Colab 中运行", "Download Notebook": "下载笔记本",
    "View on GitHub": "在 GitHub 上查看", "Send Feedback": "发送反馈",
    "previous": "上一页", "next": "下一页", "On this page": "本页目录",
}


def _replace_text(node, labels):
    # Only short shell labels are translated.  Replacing whole text nodes
    # prevents accidental changes to prose containing one of these phrases.
    for attr in ("title", "aria-label", "placeholder", "data-bs-title", "alt"):
        value = node.get(attr)
        if value in labels:
            node.set(attr, labels[value])
    if node.text and node.text.strip() in labels:
        lead = node.text[: len(node.text) - len(node.text.lstrip())]
        tail = node.text[len(node.text.rstrip()) :]
        node.text = lead + labels[node.text.strip()] + tail
    if node.tail and node.tail.strip() in labels:
        lead = node.tail[: len(node.tail) - len(node.tail.lstrip())]
        tail = node.tail[len(node.tail.rstrip()) :]
        node.tail = lead + labels[node.tail.strip()] + tail


def _is_tracking_script(node):
    src = (node.get("src") or "").lower()
    if src.startswith(("http://", "https://", "//")):
        return True
    text = "".join(node.itertext()).lower()
    needles = (
        "googletagmanager", "facebook pixel", "connect.facebook.net",
        "fbq('init'", "minimalanalytics", "cmp.osano", "cse.google.com",
        "google-search-suggestions", "suggestqueries.google", "clients1.google",
        "executegooglesearch", "reinitializegooglesearch", "tracksearchengine",
        "googletagmanager", "datalayer", "pageview", "gtag(", "facebook.com/tr?",
        "runllmconfig", "hbspt.forms", "/cdn-cgi/", "event tracking",
        "location)[p='protocol'][5]",
    )
    return any(x in text for x in needles)


def localize(doc: html.HtmlElement, p: str | None = None) -> html.HtmlElement:
    """Localize and make the shared page shell offline, in place.

    ``p`` is the generated page path (for example ``generated/torch.add.html``)
    and is accepted for callers that process a tree of pages.  Search forms all
    submit to ``search.html?q=...``; the search builder can therefore generate
    one local ``search.html`` independently of this function.
    """
    if doc is None:
        return doc
    root = doc.getroottree().getroot() if hasattr(doc, "getroottree") else doc
    root.set("lang", "zh-hans")

    # Keep the article completely out of the transformation.
    article = _select(root, "article")
    article = article[0] if article else None
    def in_article(n):
        return article is not None and (n is article or article in n.iterancestors())

    title = _select(root, "head > title")
    if title:
        headings = root.xpath("//article//h1")
        heading = headings[0].text_content().rstrip("# ").strip() if headings else ""
        title[0].text = (heading or (p or "PyTorch").split("/")[-1].removesuffix(".html")) + f" — PyTorch {VERSION} 中文文档"
    for meta in _select(root, "head meta"):
        if meta.get("name") in {"docsearch:language", "llm:language"}:
            meta.set("content", "zh")
        if meta.get("name") == "llm:description":
            meta.set("content", f"PyTorch {VERSION} 中文文档")
        if meta.get("name") == "llm:version":
            meta.set("content", VERSION)

    # Theme configuration must not point at the online version manifest.
    for script in _select(root, "head script"):
        if in_article(script):
            continue
        if script.text and "theme_switcher_json_url" in script.text:
            script.text = script.text.replace(
                "DOCUMENTATION_OPTIONS.theme_switcher_json_url = 'https://docs.pytorch.org/docs/pytorch-versions.json';",
                "DOCUMENTATION_OPTIONS.theme_switcher_json_url = '';",
            ).replace("DOCUMENTATION_OPTIONS.show_version_warning_banner = true;", "DOCUMENTATION_OPTIONS.show_version_warning_banner = false;")

    # Remove analytics, consent, Google search and other network-loaded code.
    for node in list(_select(root, "script, iframe")):
        if in_article(node):
            continue
        if node.tag == "script" and ("runllm-widget.js" in (node.get("src") or "") or _is_tracking_script(node)):
            node.getparent().remove(node)
        elif node.tag == "iframe" and (node.get("src", "").startswith(("http:", "https:"))):
            node.getparent().remove(node)
    for image in root.xpath(".//img"):
        if in_article(image):
            continue
        if any(host in (image.get("src") or "").lower() for host in ("facebook.com/tr", "googletagmanager", "google-analytics")):
            image.getparent().remove(image)
    for link in list(_select(root, "head link")):
        href = link.get("href", "")
        if "fonts.googleapis" in href or "fonts.gstatic" in href:
            link.getparent().remove(link)
        elif "katex@" in href:
            link.set("href", "_static/katex/katex.min.css")
        elif href.startswith(("http://", "https://")) and link.get("rel") == "stylesheet":
            link.getparent().remove(link)

    # One local stylesheet provides Chinese font fallbacks and small shell
    # corrections; the local script handles the fixed version label.
    head = _select(root, "head")
    if head:
        for href in ("_static/fonts/fonts.css", "_static/css/offline-zh.css"):
            if not _select(root, f'link[href="{href}"]'):
                head[0].append(html.Element("link", rel="stylesheet", href=href))
    labels = _TUTORIAL_TEXT if p and p.startswith("tutorials/") else _TEXT
    for node in _outside_article(root):
        _replace_text(node, labels)
        if node.tag == "form" and ("search" in (node.get("class") or "") or node.get("id") == "google-search-form"):
            node.set("action", "/search.html")
            node.set("method", "get")
        if node.tag == "input" and node.get("name") == "q":
            node.set("placeholder", "搜索文档……")
            node.set("aria-label", "搜索文档……")

    # The online Google-search alternate is intentionally absent offline.
    for node in list(_select(root, "#google-search")) + list(_select(root, ".search-toggle-container")):
        if not in_article(node) and node.getparent() is not None:
            node.getparent().remove(node)
    for button in _select(root, ".version-switcher__button"):
        if not in_article(button):
            button.text = f"版本：{VERSION} 中文"
            button.set("aria-label", f"当前版本：{VERSION} 中文")
    for node in _outside_article(root):
        if node.tag == "script" and node.text and "Choose version" in node.text:
            node.text = node.text.replace("Choose version", f"版本：{VERSION} 中文")
    return doc


__all__ = ["localize"]
