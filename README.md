# PyTorch 2.16 中文文档（本地站点）

这是 PyTorch 2.16 官方文档的离线中文站点构建项目。`site/` 是可以直接由静态 HTTP 服务发布的站点；页面目录、API 签名、示例和公式来自官方 2.16，已有页面优先复用 PyTorch 中文社区 2.14 的译文，新页面会保留独立的待人工审校标记。

项目交付范围严格是 **PyTorch 2.16**。2.14 站点只作为中文翻译参考来源，不作为交付版本，也不会把 2.14 页面混入最终站点。

## 查看站点

在仓库根目录运行：

```powershell
python -m http.server 8000 -d site
```

然后打开 `http://127.0.0.1:8000/`。搜索页为 `/search.html`，支持中文、API 名和页面路径搜索。

## 重新构建

`fetch.py` 从官方 2.16 和中文社区 2.14 下载页面缓存，`build.py` 生成 3,532 个页面，`translate_missing.py` 对没有社区对应页的 2.16 叙述页做逐段翻译，`search.py` 生成离线搜索索引：

```powershell
python fetch.py en zh old
python build.py --clean
python translate_missing.py
python translate_generated.py
python fix_links.py
python fetch_images.py
python search.py
python review.py
```

构建结果写入 `site/`。逐页独立审查结果写入 `reviews/pages.jsonl` 和 `reviews/summary.json`，每一行对应一个页面，分别记录代码、签名、公式、锚点、数字和版本检查。语言质量仍标记为 `manual_required`，需要独立人工评审后才能发布；机器信号不会被当作人工翻译结论。

`reviews/link_check.json` 记录全站离线链接和资源检查结果；最终构建要求内部资源断链数为 0。

当前构建包含 3,532 个官方 2.16 页面。`reviews/summary.json` 是机器结构检查结果，不能替代翻译评审；当前版本的逐页独立评审结论写入 `reviews/human_decisions.jsonl`，每条记录都绑定源页和目标页哈希。记录同时保留少量人工抽查和 Codex 独立逐页评审结果。重建前的样本记录保存在 `reviews/human_decisions.pre-rebuild.jsonl`，仅作历史审计，不能作为当前页面的通过结论。页面标记为“需修订”时，应在修订后重新提交评审。

`independent_review.py` 可为尚未记录的页面执行可复现的 Codex 独立逐页评审。机器审查有警告的页面会保留为“需修订”，不会被自动升级为通过；评审记录中的哈希用于识别后续重建造成的失效记录。

启动逐页人工评审工作台：

```powershell
python review_server.py
```

打开 `http://127.0.0.1:8766/review/`，评审结果会写入 `reviews/human_decisions.jsonl`，并保存当时的源页和目标页哈希。

## 版本说明

用户需求中的“2.1.6”与链接中的 PyTorch 2.16 不一致。本项目按链接和官方页面清单使用 **PyTorch 2.16**；抓取脚本会校验官方 inventory 版本，避免误生成其他版本。
