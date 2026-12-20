# 逐页独立审查记录

`pages.jsonl` 固定包含官方 2.16 inventory 中的每一个页面，一行对应一个页面。`program_review` 是可重复的程序检查；`language_review` 保持 `manual_required`，记录英文残留、覆盖率和技术术语信号，并要求人工判断语义、术语和文风。

manual_queue.tsv 是适合分发给独立评审人的扁平队列，包含页面、程序状态、机器信号和翻译来源。

运行 python assign_reviewers.py 可生成固定的四人分工和 reviewer_batches.json。页面通过 SHA-256 稳定分配，重复运行不会改变分工。

`link_check.json` 和 `link_check_details.json` 是全站离线导航与资源检查结果。

重新生成记录：

```powershell
python review.py
python review_queue.py
```

页面来源由 `site/BUILD-MANIFEST.txt` 标记：`community-2.14` 表示复用中文社区页面，`auto-2.16` 表示官方 2.16 页面上的自动化预处理，`official-2.16-machine-review-queue` 表示已按官方 2.16 DOM 重新翻译并等待人工审校。
