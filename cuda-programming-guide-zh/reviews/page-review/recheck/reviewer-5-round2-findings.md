# Reviewer R5 Round-2 页面级复核发现

## 范围与结论

- 复核范围：仅 `tmp/cuda_pdf/page_review/recheck/assign-reviewer-5-round2.csv` 指定的 126 页，使用更新后的 `page_review/pages/`、`page_review/images/`、`recheck/reviewer-5-round2-assigned-pages.txt` 以及对应英文源 job。
- 结论：**125 页 PASS，1 页 FAIL**。
- 上轮 9 个 FAIL 页面均已修复并通过：255、256、261 的 `Programmatic Dependent Launch` 已恢复英文功能名；399 的参数缓冲区对齐句已重写通顺；469 的“调用调用”已消除；476 的 `Atomic Functions` 已改为“原子函数”；511 的内存栅栏句已改为自然中文语序；525、526 的“约束约束”已改为“须遵守 Warp __sync 内建函数约束”。
- 未编辑译文、Markdown 或 PDF。

## 发现

### RC5-001 [major] 页面 400 将 `CUDA graphics resource` 误译为“CUDA Graph 形资源”

- 页面：400（job 054，4.22.1 图形互操作性）
- 英文源：`The registering with the according CUDA functions, see examples below, returns a CUDA graphics resource of type struct cudaGraphicsResource, which holds a CUDA device pointer or array.`
- 成稿译文：`使用相应的 CUDA 函数进行注册（参见下面的示例）会返回类型为 struct cudaGraphicsResource 的 CUDA Graph 形资源，其中保存 CUDA 设备指针或数组。`
- 问题：`graphics` 在此指“图形”，与本节标题“图形互操作性”和返回类型 `cudaGraphicsResource` 一致；译成 `Graph` 会把它误写成 CUDA Graph（CUDA 图）相关资源，属于概念性错译，并造成中英术语混乱。上轮成稿此处原为“CUDA 图形资源”，本题是修订后引入的回归。
- 建议：改为“使用相应的 CUDA 函数进行注册（参见下面的示例）会返回一个类型为 `struct cudaGraphicsResource` 的 CUDA 图形资源，其中保存 CUDA 设备指针或数组。”其中 `struct cudaGraphicsResource` 保持不变。

## 其余复核结果

除页面 400 外，本轮指定的其余 125 页未发现遗留或新引入的漏译、错译、中文病句、自然语言未译或不必要的专有术语过度翻译，均判 PASS。
