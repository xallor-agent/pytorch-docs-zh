# CUDA 编程指南（Release 13.5）中文译本

## 交付文件

- `cuda-programming-guide-zh-CN.pdf`：可检索、带书签和可点击目录页码的完整中文 PDF。
- `cuda-programming-guide-zh-CN.md`：对应的完整中文 Markdown 源文档。
- `assets/`：Markdown 引用的正文插图与封面 CUDA 标识。
- `reviews/page-review/`：624 页逐页四评审矩阵、初评/复评原始签字 CSV、finding 报告、联合裁决与问题闭环日志。
- `reviews/reviewer-1.md` 至 `reviewer-6.md` 与 `reviews/resolution-log.md`：分片阶段的历史评审记录。
- `SHA256SUMS.txt`：PDF、Markdown 与本说明文件的 SHA-256 校验值。

## 版本与规模

- 原版：NVIDIA Corporation，*CUDA Programming Guide, Release 13.5*，原文日期 2026-10-31。
- 输入 PDF：770 页，SHA-256 `B18264F6A4B094B1E9374318BD1AFE972E18A6E47B22A8478C08EEE4121EC4E9`。
- 中文 PDF：624 页（含封面与目录），997 个书签。
- 中文 Markdown：约 134 万字符，包含 996 个标题、126 个表格、907 个代码块、69 幅正文插图和 251 个数学公式。

## 翻译与术语

仅翻译自然语言正文、标题、列表、提示、表题与表格说明、脚注和链接文字。代码、代码注释、API/类/函数/宏名、参数、命令、路径、URL、锚点、图片地址、公式、数字和 Markdown/HTML 结构均保留。

`warp`、`thread block`、`grid`、`cluster`、`kernel`、`tile`、`lane`、`stream` 等 CUDA 编程术语保留英文。官方 API、功能名与硬件规格术语按页面联合裁决保留英文，包括 `CUDA Runtime API`、`CUDA Driver API`、`CUDA Toolkit`、`Driver Entry Point Access`、`Programmatic Dependent Launch`、`Dynamic Parallelism`、`CUDA Graphs`、`Compute Capability`、`Unified Memory`、`managed memory`、`Cooperative Groups`、`CUDA Events` 与 `Streaming Multiprocessor`。通用说明词使用自然中文，并统一 `句柄`、`栅栏`、`原子函数` 等普通术语。

## 独立评审与修订

最终验收以成品 PDF 的每一页为单位：**624 页每一页均由 4 名不同且未参与该页翻译的独立评审评审并联合通过**。

- 逐页矩阵：`reviews/page-review/page-review-matrix.csv`，624 行，每行包含该页 jobs、被排除译者、4 人 panel、每名评审的初评 verdict/finding、final verdict、final round、initial joint decision、final joint decision 与复评 trace。
- 初评共 2,496 条页面 verdict：501 页 4 人全部初评 PASS，123 页至少 1 人 FAIL。初评形成 72 个 finding ID，见 `reviews/page-review/issue-closure-log.md`。
- 第 2 轮：按发现修订后重渲染，180 页文本发生变化（含全部 123 个初评 FAIL 页）；原 panel 4 人对 180 页逐页复评，共 720 个签字位。剩余 6 页仍有 FAIL。
- 第 3 轮：再修订并重渲染；仅页面 108、232、234、400、413、594 的文本变化，6 页原 panel 4 人共 24 个签字位全部 PASS。
- 最终矩阵：624/624 页 `final_joint_decision=PASS`；每页恰有 4 个不同 reviewer ID，且无评审审自己翻译的页。最终轮次：第 1 轮 444 页、第 2 轮 174 页、第 3 轮 6 页。
- 程序校验：`reviews/page-review/matrix-validation.txt` 报告 0 项错误；`reviews/page-review/joint-adjudication.md` 为联合裁决汇总；各评审逐页签字索引见 `reviews/page-review/signoffs/`，原始签字 CSV 见 `initial/` 与 `recheck/`。

## 验证结果

- 80/80 个任务通过结构、代码、公式、锚点、链接、图片、表格和译文覆盖检查。
- 907 个代码块与英文源逐字节一致；6,202 个行内代码、2,135 个链接目标、1,924 个锚点、70 个图片引用和 251 个数学表达式均通过源文对账。
- 每次实质修订后均重新运行 80 分片 validator，最终 80/80 通过；PDF 重渲染后页数仍为 624、书签仍为 997，并重新生成审计 marker 映射与逐页文本哈希。
- 最终 PDF 已抽查封面、目录、正文、图片页、公式页、宽表页与末页，中文无缺字方框；内部排版标记和未替换占位符数量均为 0。

## Markdown 使用

Markdown 文件中的插图使用相对路径，移动 Markdown 时请一并保留同级 `assets/` 目录。PDF 已包含全部图片与字体资源，可单独分发。
