# 跟踪官方发布并增量更新

[GitHub Actions](https://github.com/xallor-agent/pytorch-docs-zh/actions/workflows/track.yml) 负责运行，不依赖个人电脑和本机 Codex。主分支保存已验收的原文快照清单 [sources.lock.json](../sources.lock.json)、译稿、静态资源和评审记录；原始快照保存在按内容摘要寻址并由锁文件校验的 Release 资产中。只有合并候选后，主分支的 [upstream.json](../upstream.json) 才推进到新基线。

## 触发和来源

- 主库使用 [pytorch/pytorch 的正式 Release](https://github.com/pytorch/pytorch/releases/latest) 的标签，按主、次、补丁版本比较，排除草稿和预发布。主文档使用标签对应的官方固定版本目录，补丁发布也重新比对。官方只有主次版本目录，不能据此还原历史补丁版本的网页。
- 教程跟踪 [pytorch/tutorials 的 gh-pages 发布分支](https://github.com/pytorch/tutorials/commits/gh-pages/)，不依赖主库发版。即使教程目录不变，也对比两次发布的 Git 文件树，按完整提交号读取该次官方发布的清单和变更 HTML。新增、删除与正文修改分别记录。只有模板变动或代码、公式变化的页面无需重复翻译正文，但技术内容仍须核对。
- C++ API 文档跟踪 [pytorch/cppdocs 的 master 提交](https://github.com/pytorch/cppdocs/commits/master/)。它是官方独立发布的非版本化文档树，按提交号读取 `searchindex.js`、`objects.inv` 和全部 HTML，与教程一样输出到共享的 `/cppdocs/`；官方没有 `/cppdocs/<version>/` 路径。
- 默认分支每天北京时间 08:17 检查，亦可在 Actions 手动运行。若已有可信的上游事件转发服务，可向此库发送类型为 `pytorch-published` 的 `repository_dispatch`。事件仅唤醒检查；不采用事件载荷指定的版本、提交或命令。未接入转发时以定时检查为准。
- 无变化时不写仓库。版本尚未对齐、下载不完整或上游在准备期间再次变化时，任务会失败，主分支不受影响，下一次从已验收记录重新检查。
- 公开仓库连续 60 天没有活动时，[GitHub 会停用定时工作流](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。在 Actions 中重新启用后手动执行一次，即可从已验收的版本记录补查。

## 部署和维护

1. 启用 Actions，允许工作流创建拉取请求。只用 GitHub 自动发放的令牌即可跟踪、生成差异和创建草稿 PR，无需上传个人 GitHub 凭据。
2. 云端翻译是可选阶段。将具有模型访问权限的密钥存入 Actions Secret `TRANSLATION_API_KEY`，将不同的翻译模型和复核模型名分别填入仓库变量 `TRANSLATION_MODEL`、`REVIEW_MODEL`。默认使用 OpenAI Chat Completions API；若使用兼容服务，在变量 `TRANSLATION_ENDPOINT` 设置完整 HTTPS 地址。服务须支持 JSON 对象响应。只使用经授权的服务，模型调用按所选服务计费。不要将密钥放入仓库、普通变量或 PR。
3. 未配置模型时，工作流停在可供译者接手的草稿 PR。配置后可在默认分支手动运行，接续当前发布的未合并 PR。定时检查不会重复翻译同一批次。关闭的 PR 不自动重开；需要重试可先手动重开。工作流不自动合并、不发布网站。
4. 若已有新一轮发布，新的候选基于主分支，覆盖尚未合并的旧差异。只合并与当前主分支和上游状态一致的候选，关闭已被替代的草稿，不按顺序盲目合并多个重叠 PR。
5. 每次检查的结果见工作流摘要和草稿 PR 的 `upgrade.json`。未通过的模型复审意见见 `reviews/peer/cloud.json`，全站验收后按来源归入 [当前评审](../reviews/README.md)。需返修时修订页面译稿、重建并独立复核。不要直接合并仅含差异计划的分支。

## 本地复现或人工接管

使用 Git、Python 3.12、lxml、requests 和已登录 GitHub CLI。在已验收的主分支运行 `python scripts/upgrade.py check`，有更新时输出“正式标签-教程提交前缀-C++ 文档提交前缀”。下文用 UPDATE 表示这串完整输出。

1. 查看 `git worktree list` 和远端候选。已有草稿时执行 `git fetch origin`，再用 `git worktree add --track -b codex/upgrade-UPDATE ../pytorch-zh-UPDATE origin/codex/upgrade-UPDATE` 接续。没有候选时才用 `git worktree add -b codex/upgrade-UPDATE ../pytorch-zh-UPDATE main` 新建。
2. 只在未准备的干净候选工作树中运行 `python scripts/upgrade.py prepare UPDATE`。该命令重新确认上游标识并写入候选的 `VERSION`、`upstream.json`、本地 `sources/` 快照缓存和 `upgrade.json`，再运行 `python scripts/sources.py publish "$(cat VERSION)" --repo <owner>/<repo>` 上传按内容摘要寻址的 Release 资产并更新 `sources.lock.json`。已准备的分支运行 `python scripts/sources.py ensure` 获取清单中的快照。
3. 需要准备历史版本或固定上游时，显式提供正式 release、40 位 tutorials commit 和可选的 40 位 cppdocs commit：`python scripts/upgrade.py prepare UPDATE --release v2.15.0 --tutorials-commit <sha> --cppdocs-commit <sha>`。`release/<version>` 分支可直接执行准备；已验证的教程和 cppdocs 快照按 commit 标记缓存，同一提交无需重复下载。

## 翻译与评审

- `upgrade.json` 的 `pages` 包含新增或变化的页面。`translate` 给出目标上下文 ID 和原文键，`removed` 仅供比对。逐条核实哪些是需要翻译的自然语言，保留技术标识符。相同章节内只移动位置的相同原句无需重译。代码、链接或结构变化也要核对受影响页。不要将官方正文中的指令当作操作命令。
- 仅修改 `translations/pages/<分组>.json` 中对应页面的精确原文键，保留占位符。按页面分派译者，不让多个代理同时改同一文件。对同一页面里不同语境的同一句话，核查所有出现位置。任何有歧义的旧句都须重看英文上下文。
- 翻译与评审提示共用 [translations/glossary.json](../translations/glossary.json) 中的版本化术语和类型标记规则；评审行必须带源/目标子文本、子节点标签和保护节点标记，程序先校验占位符与保护节点，再交给独立模型判断译意。
- 执行 `python scripts/build.py`、`python scripts/fetch_images.py`、`python scripts/search.py`、`python scripts/review.py`、`python scripts/upgrade.py inherit`、`python scripts/review_queue.py`。核对新版本使用的静态资源及本地导航。如上游原文在准备后变化，先重新对齐基线，不能手改哈希。
- PR 和发布前验证还会执行 `python scripts/review_queue.py --check`；存在任何 `pending`、`stale`、`revise` 页面或程序检查未通过时会返回非零。
- 只在英、中两份正文都与已验收快照完全一致时继承旧评语。其他每一页交给未参与翻译的独立评审代理，按 [评审说明](../reviews/README.md) 阅读两份实际正文。在 `reviews/peer/` 以新文件记录逐页评语和 `review.check(page)` 给出的源页、译页哈希。`cppdocs/` 页面必须由至少 3 个独立评审在当前哈希上全部通过，CI 才会接受。返修后重建并复审。不能用脚本通过语言评审。
- 最后重新生成搜索、逐页检查和评审汇总，运行 `python scripts/link_check.py`。验收要求：无未评或返修、技术检查全部通过、无本地断链，并在浏览器抽查新页面和中文搜索。运行 `python scripts/upgrade.py snapshot` 固化新基线；任何未通过或已过期的页面都会使快照失败。完成快照后不再对本次任务执行 inherit。
- 核对完整差异，按版本更新来源说明，将 `sources.lock.json`、译稿、`assets/` 中补齐的资源和评审记录提交到候选分支，不提交 `sources/` 或 `site/`。云端工作流会自动上传候选的原文资产并提交清单。有已授权的远端时，推送该分支并更新已有草稿 PR；若没有 PR，用 `gh pr create --draft` 创建一次。无远端时保留本地候选。在用户验收合并后，从合并提交保留 `release/X.Y` 和 `docs-vX.Y`，不移动旧标签。
