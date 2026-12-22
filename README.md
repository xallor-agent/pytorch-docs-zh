# PyTorch 2.16 中文文档

仓库中的 `site/` 是可直接浏览的 PyTorch 2.16 中文文档。阅读无需安装 PyTorch，不需要下载原文。在项目目录执行：

```powershell
python -m http.server 8216 --bind 127.0.0.1 --directory site
```

打开 [首页](http://127.0.0.1:8216/)，按 Ctrl+K 搜索。也可查看[总索引](http://127.0.0.1:8216/genindex.html)和 [Python 模块索引](http://127.0.0.1:8216/py-modindex.html)。站外链接及部分源码入口需要联网。

[中文教程首页](http://127.0.0.1:8216/tutorials/index.html) 收录 PyTorch Tutorials 2.16 官方清单中的 280 页，包含 101 页入门、62 页中级、29 页高级、55 页实用配方、22 页实验性内容以及 11 页首页、分类与运行时间等内容。另有教程索引和 404 页。可以从 [60 分钟入门](http://127.0.0.1:8216/tutorials/beginner/deep_learning_60min_blitz.html)、[学习基础知识](http://127.0.0.1:8216/tutorials/beginner/basics/intro.html) 或 [从零学习 NLP](http://127.0.0.1:8216/tutorials/intermediate/nlp_from_scratch_index.html) 开始。嵌入视频、Colab 和迁移至其他项目的教程仍需联网。

## 翻译原则

[官方 2.16](https://docs.pytorch.org/docs/2.16/index.html) 的主文档清单加上[官方教程快照](SOURCES.md)构成本地站点。每次构建都从对应的官方 HTML 开始，只翻译自然语言。页内签名、示例、数学公式和行内代码原样保留。翻译状态、审查意见不写入正文。

译文保存在 `translations/pages/`，按页面、原文及行内元素匹配。`{0}`、`{1}` 等占位符保留原有行内元素；通用短语在 `translations/phrases/`。构建清单中的 `page` 指页内译文，`source` 指原样保留的内容，例如只包含签名的页面。每页的独立评审见 [reviews/peer/](reviews/peer/)。

## 跟踪官方更新

[云端工作流](https://github.com/xallor-agent/pytorch-docs-zh/actions/workflows/track.yml) 每 30 分钟比对 [上游基线](upstream.json)：PyTorch 正式发布标签及 Tutorials 的 gh-pages 发布提交。即使主库版本不变，教程更新也会生成增量翻译草稿 PR。可选云端翻译与独立复审由仓库配置启用，合并由维护者决定。

[增量翻译与自动跟踪](docs/UPGRADE.md) · [首次建立基线](docs/TRANSLATION_BOOTSTRAP.md)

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
