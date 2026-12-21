# PyTorch 2.16 中文文档

仓库中的 `site/` 是可直接浏览的 PyTorch 2.16 中文文档。阅读无需安装 PyTorch，不需要下载原文。在项目目录执行：

```powershell
python -m http.server 8216 --bind 127.0.0.1 --directory site
```

打开 [首页](http://127.0.0.1:8216/)，按 Ctrl+K 搜索。也可查看[总索引](http://127.0.0.1:8216/genindex.html)和 [Python 模块索引](http://127.0.0.1:8216/py-modindex.html)。站外链接及部分源码入口需要联网。

## 翻译原则

[官方 2.16](https://docs.pytorch.org/docs/2.16/index.html) 决定页面清单、正文和结构。每次构建都从它的 HTML 开始，只翻译自然语言。页内签名、示例、数学公式和行内代码原样保留。翻译状态、审查意见不写入正文。

1. 优先采用 `translations/*.json` 中直接根据当前官方版本编写的页面译文。数组对应原文段落或标题，`{0}`、`{1}` 等依次保留原有的行内元素，`null` 表示保留原文或采用通用标签。
2. `translations/pages/` 保存逐页维护的 2.16 中文译文。每条译文按页面、英文原句和行内元素定位。修改或新增的英文句子不会按段落位置套用译文。
3. `translations/phrases/` 中的通用术语和整句译文只补充没有页面译文的内容。

下载和构建只读取官方 2.16 英文与仓库内的译稿。

构建清单中的 `draft` 仅表示使用了逐页译稿，`source` 表示原样保留，如仅含 API 签名的页面。每个正文页的独立 AI 评审记录保存在 [reviews/peer/](reviews/peer/)，结论与对应版本的中英文页面绑定。英文片段提示可能来自论文题名、维度表达式或原文示例。逐页评审结果见[语言评审汇总](reviews/language_summary.json)。

本仓库固定维护 PyTorch 2.16 中文文档；翻译和评审流程见 [`docs/TRANSLATION_BOOTSTRAP.md`](docs/TRANSLATION_BOOTSTRAP.md)。

## 重建

需要 Python 3.12、`lxml` 和 `requests`。首次构建需联网获取缓存，后续优先使用本地缓存。仓库已包含生成结果和离线资源。

```powershell
python -m pip install requests lxml
python fetch.py
python build.py
python fetch_images.py
python search.py
python review.py
python review_queue.py
python link_check.py
```

只重新生成一页时可运行 `python build.py generated/torch.matmul.html`，随后运行 `python review.py generated/torch.matmul.html`、`python review_queue.py` 和 `python search.py`。修改通用词条或翻译规则后需要全站重建。

[独立评审说明](reviews/README.md) · [语言评审进度](reviews/language_summary.json) · [技术检查](reviews/summary.json) · [资源检查](reviews/link_check.json) · [来源](SOURCES.md)
