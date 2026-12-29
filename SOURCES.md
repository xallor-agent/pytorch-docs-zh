# 来源与许可

- 网站和 README 共用 [PyTorch 官方文档图标](https://docs.pytorch.org/favicon.ico)，原文件保存在 [assets/favicon.ico](assets/favicon.ico)。

- 页面结构、API、示例和公式：PyTorch 2.16 官方文档，<https://docs.pytorch.org/docs/2.16/>。固定的主文档清单和原始英文 HTML 保存在[2.16 原文发布资产](https://github.com/xallor-agent/pytorch-docs-zh/releases/tag/sources-2.16-cf5f7c936b939d80)，其地址和 SHA256 记录在 [sources.lock.json](sources.lock.json)。
- [PyTorch Tutorials](https://docs.pytorch.org/tutorials/) 来自 [pytorch/tutorials](https://github.com/pytorch/tutorials)，发布路径不含版本号。2026-12-22 采集的 `objects.inv` 标明 v2.16.0+cu132，280 个文档条目与官方搜索索引一致。另保留总索引和 404 页。原始英文 HTML 与主文档原文一起保存在上述发布资产中，搜索由本地中文站统一提供。
- [PyTorch C++ API](https://docs.pytorch.org/cppdocs/) 来自 [pytorch/cppdocs](https://github.com/pytorch/cppdocs) 的 `master`，按提交 `adaa71c091c40448563f148986b89865c52c8443` 固定采集；官方页面清单含 64 个正文页和索引页，官方只提供 `/cppdocs/` 非版本化路径（页面标记 `main`）。它与教程一样作为共享文档树发布到 `/cppdocs/`，原始英文 HTML 一并保存在上述发布资产中。
- 下载、插图及教程专用资源保存在 assets/tutorials/。官方 ecosystem.html 引用的 [ray-data.png](https://docs.pytorch.org/tutorials/_static/img/ray-data.png) 采集时返回 404，保留官方地址。未列入教程清单的旧地址和站外目标不作为本地中文课程；其中 advanced/reinforcement_ppo.html、intermediate/speech_command_classification_with_torchaudio_tutorial.html 和 recipes/foreach_map.py 在原站返回 404。
- 本地中文正文：本仓库 `translations/` 中的 2.16 译稿。构建只读取这些仓库内译稿，不访问其他版本或外部中文站。
- 本仓库包含静态资源、译稿、构建脚本、审查记录和原文快照校验清单；原始英文快照保存在 GitHub Release 资产中，不包含 PyTorch 源代码。使用或再发布前请遵守 PyTorch 项目的许可和上述文档站点的条款。
