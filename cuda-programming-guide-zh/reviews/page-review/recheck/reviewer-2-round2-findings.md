# R2 第二轮逐页复审发现

## 范围与口径

- 评审人：R2（`reviewer_id=R2`）。
- 分配表：`tmp/cuda_pdf/page_review/recheck/assign-reviewer-2-round2.csv`，共 127 页；逐页独立给出一个结论。
- 核查材料：修订后的 `tmp/cuda_pdf/page_review/pages/page-PPP.txt`、`tmp/cuda_pdf/page_review/images/page-PPP.png`、`tmp/cuda_pdf/page_review/recheck/reviewer-2-round2-assigned-pages.txt`，以及各页对应的 `tmp/cuda_pdf/jobs/orig/` 英文源任务。对关键问题页均核对了最终候选 PDF 的渲染图。
- 仅判断翻译质量，不评价 CUDA 技术是否正确。受保护的代码、注释、标识符、公式和链接目标不作为翻译缺陷；英文源文自身已有的重复或笔误也不计为译者错误。
- `Compute Capability`、`managed memory` 等 CUDA 专门术语在修订稿中保留英文，属于允许的术语处理，不据此判错；重点是普通措辞是否自然、普通词语是否误译或继续夹用英文，以及是否引入重复表达。
- 未读取其他评审人的 recheck 输出，未修改任何译文、Markdown 或 PDF 交付物。

## 结论概览

- PASS：123 页。
- FAIL：4 页：232、234、400、413。
- 共 3 个发现 ID：1 个 major（实际专名误译），2 个 minor（冗余中英混用、遗留普通英文词）。

## 发现

### RC2-001 [major] 将 CUDA 图形资源误译为“CUDA Graph 形资源”

- 页面：400
- 类别：误译／专名混淆
- 英文源文：`Using the appropriate CUDA functions for registration (see examples below) returns a CUDA graphics resource of type struct cudaGraphicsResource, which holds a CUDA device pointer or array.`
- 最终译文：`使用相应的 CUDA 函数进行注册（参见下面的示例）会返回类型为 struct cudaGraphicsResource 的 CUDA Graph 形资源，其中保存 CUDA 设备指针或数组。`
- 说明：`CUDA graphics resource` 是图形互操作性语境中的“CUDA 图形资源”，并不表示某种与 `CUDA Graph`（CUDA 图）相似的资源。`cudaGraphicsResource` 类型保存的是图形资源的设备指针或数组。这里把普通词 `graphics` 错换成专名 `Graph`，又加上“形”字，改变了概念，读者会误以为它和图执行模型 `CUDA Graphs` 有关。最终 PDF 渲染图中该误译清晰可见。
- 建议：改为 `会返回类型为 struct cudaGraphicsResource 的 CUDA 图形资源，其中保存 CUDA 设备指针或数组。`

### RC2-002 [minor] “tail launch 启动”语义重复、术语混叠

- 页面：232、234
- 类别：生硬汉语／术语过度拼接
- 英文源文示例：`Tail launches enqueued by a given graph will execute one at a time...`；`A graph can have up to 255 pending tail launches.`；`...they will not gate tail launches enqueued by the launching graph.`
- 最终译文示例：`给定图入队的 tail launch 启动会按入队顺序逐个执行`；`一张图最多可以有 255 个待处理的 tail launch 启动`；`它们不会阻塞由该图入队的 tail launch 启动`。
- 说明：`tail launch` 已是文档保留的 CUDA Graph 启动模式名称，其 `launch` 本身就有“启动”之义；后面再逐个叠加中文“启动”，形成 `launch 启动` 的同义重复，也把本应是一个模式名称的短语拆成了“英文名 + 中文名词”。第 232 页多处重复，第 234 页也有一处；同节其他句子仍直接使用 `tail launch`，写法不一致。
- 建议：保留正式模式名 `tail launch`，按句法删除多余的“启动”，例如 `由给定图入队的 tail launch 会按顺序逐个执行`、`一张图最多可以有 255 个待处理的 tail launch`、`它们不会阻塞由该图入队的 tail launch`。如果必须说明其类别，可用“tail launch 操作”，但全文应统一。

### RC2-003 [minor] 普通同步操作名 signal 仍残留英文

- 页面：413
- 类别：未译自然语言／中英混杂
- 英文源文：`...for timeline semaphores it sets the counter to the value specified in the signal call.`
- 最终译文：`对于时间线信号量，还会将计数器设置为 signal 操作中指定的值。`
- 说明：该页同段前文已自然写成“向信号量发信号”，后文也统一使用“信号”“等待操作”等中文；这里唯独留下普通操作名 `signal 操作`，属于未清理干净的中英混杂。该处的 `signal call` 是发出信号的操作，并非名为 `signal` 的 API 或代码标识符。
- 建议：改为 `还会将计数器设置为发信号操作中指定的值`，或更顺口地写 `设置为发出信号时指定的值`。

