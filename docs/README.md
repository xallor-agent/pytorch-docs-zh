# PyTorch 2.16 中文文档：本地阅读与维护

[在线阅读](https://pytorch.xallor.com/docs/2.16/) · [返回项目首页](../README.md) · [网站部署与回滚](DEPLOY.md)

## 本地阅读

下载并解压[中文站离线包](https://github.com/xallor-agent/pytorch-docs-zh/archive/refs/heads/production.zip)，进入包含 `site/` 的目录。无需安装 PyTorch，用 Python 3 启动本地站点：

```powershell
python -m http.server 8216 --bind 127.0.0.1 --directory site
```

保持终端运行，在浏览器中打开[教程首页](http://127.0.0.1:8216/tutorials/index.html)、[文档首页](http://127.0.0.1:8216/docs/2.16/index.html)或 [C++ API 首页](http://127.0.0.1:8216/cppdocs/index.html)，按 Ctrl+K 搜索。也可查看[总索引](http://127.0.0.1:8216/docs/2.16/genindex.html)和 [Python 模块索引](http://127.0.0.1:8216/docs/2.16/py-modindex.html)。站外链接及部分源码入口需要联网。

[中文教程首页](http://127.0.0.1:8216/tutorials/index.html) 收录 PyTorch Tutorials 2.16 官方清单中的 280 页，包含 101 页入门、62 页中级、29 页高级、55 页实用配方、22 页实验性内容以及 11 页首页、分类与运行时间等内容。另有教程索引和 404 页。可以从 [60 分钟入门](http://127.0.0.1:8216/tutorials/beginner/deep_learning_60min_blitz.html)、[学习基础知识](http://127.0.0.1:8216/tutorials/beginner/basics/intro.html) 或 [从零学习 NLP](http://127.0.0.1:8216/tutorials/intermediate/nlp_from_scratch_index.html) 开始。嵌入视频、Colab 和迁移至其他项目的教程仍需联网。

如需停止本地站点，在终端按 Ctrl+C。仅阅读文档时无需执行下方的重建步骤。

## 翻译原则

[官方 2.16](https://docs.pytorch.org/docs/2.16/index.html) 的主文档清单、[官方教程快照和 C++ API 快照](../SOURCES.md)构成本地站点。每次构建都从对应的官方 HTML 开始，只翻译自然语言。页内签名、示例、数学公式和行内代码原样保留。翻译状态、审查意见不写入正文。官方 C++ API 文档没有版本化路径，本地与官方一致作为共享的 `/cppdocs/` 树维护。

译文保存在 `translations/pages/`，按页面、原文及行内元素匹配。`{0}`、`{1}` 等占位符保留原有行内元素；通用短语在 `translations/phrases/`。构建清单中的 `page` 指页内译文，`source` 指原样保留的内容，例如只包含签名的页面。每页的独立评审见 [reviews/peer/](../reviews/peer/)。

## 跟踪官方更新

[云端工作流](https://github.com/xallor-agent/pytorch-docs-zh/actions/workflows/track.yml) 每天北京时间 08:17 比对 [上游基线](../upstream.json)：PyTorch 正式发布标签、Tutorials 的 gh-pages 发布提交及 C++ API 仓库 `master` 提交。即使主库版本不变，教程或 C++ API 更新也会生成增量翻译草稿 PR。可选云端翻译与独立复审由仓库配置启用，合并由维护者决定。C++ API 页面在合并前必须有 3 个独立评审通过。

[增量翻译与自动跟踪](UPGRADE.md) · [首次建立基线](TRANSLATION_BOOTSTRAP.md)

## 维护入口

| 需要做什么 | 从哪里开始 |
| --- | --- |
| 阅读、离线部署 | [production 分支](https://github.com/xallor-agent/pytorch-docs-zh/tree/production/site) 保存已发布站点。修改正文请从译稿入手。 |
| 修订译文 | [translations/pages/](../translations/pages/) 保存逐页译文，[translations/phrases/](../translations/phrases/) 保存共用短语。 |
| 核对英文来源 | [sources.lock.json](../sources.lock.json) 固定每版官方主文档、教程和 C++ API 快照的发布资产地址、大小和 SHA256。 |
| 核对评审结论 | [reviews/](../reviews/README.md) 包含当前逐页评审和检查报告，历史版本可从 Git 查询。 |
| 维护构建与自动化 | [scripts/](../scripts/) 包含构建、搜索、评审和升级工具；[assets/](../assets/) 保存主题、搜索、社区页、插图和配套下载。 |

版本由 [VERSION](../VERSION) 指定，已验收的上游发布记录在 [upstream.json](../upstream.json)。工作流与本地工具使用同一套脚本。在仓库根目录运行 `python -m unittest discover -s scripts` 验证升级流程。

## 重建

在 `main` 的干净检出中使用 Python 3.12。安装依赖后运行 `python scripts/sources.py ensure`，按 [sources.lock.json](../sources.lock.json) 下载并校验原文压缩包到被忽略的 `sources/` 缓存。首次构建需要联网，之后可离线重建。生成的 `site/` 不提交到源码分支。

```powershell
python -m pip install -r requirements.txt
python scripts/sources.py ensure
python scripts/build.py
python scripts/search.py
python scripts/verify_site.py
python scripts/link_check.py
```

修改正文后，按[评审流程](../reviews/README.md)更新验收基线，再运行发布校验。首次导入、升级上游或干净检出后需要先完成一次全量构建；之后只重新生成一页时可运行 `python scripts/build.py generated/torch.matmul.html`，随后运行 `python scripts/review.py generated/torch.matmul.html`、`python scripts/review_queue.py` 和 `python scripts/search.py`。干净检出中只有部分页面时，搜索脚本会拒绝生成不完整的全站索引。修改通用词条或翻译规则后需要全站重建。

[独立评审说明](../reviews/README.md) · [语言评审进度](../reviews/language_summary.json) · [技术检查](../reviews/summary.json) · [资源检查](../reviews/link_check.json) · [来源](../SOURCES.md)
