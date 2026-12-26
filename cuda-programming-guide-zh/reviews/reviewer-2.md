# 独立翻译评审报告：评审人 2

## 范围
- 任务范围：独立评审 `tmp/cuda_pdf/jobs/orig/` 与 `tmp/cuda_pdf/jobs/zh/` 中编号 016–028 的译文，只检查翻译准确性、漏译、未翻译自然语言、中文表达和术语处理；不评价技术内容是否正确，不修改译文。
- 已审任务：016、017、018、019、020、021、022、023、024、025、026、027、028
- 结论：需修订（10 项）

## 发现
### CUDA-R2-001 [major]
- 任务：019
- 原文：`GPUs inherently hide memory latency through parallelism. That is, the SM switches to execute another warp while memory operations complete.`
- 译文：`GPU 天然通过并行性隐藏内存延迟。也就是说，当内存操作完成时，SM 切换到执行另一个 warp。`
- 问题：`while memory operations complete` 表示“内存操作进行期间 concurrently”，译文变成“内存操作完成之后才切换”，时序关系相反，改变了延迟隐藏机制的含义。
- 建议：改为“也就是说，在内存操作进行期间，SM 会切换去执行另一个 warp。”

### CUDA-R2-002 [major]
- 任务：017
- 原文：`Blocks as Clusters`；`Batched Memory Transfers`；链接文字 `Kernel Configuration`
- 译文：`Blocks as Clusters`；`Batched Memory Transfers`；`Kernel Configuration`
- 问题：这些是普通章节标题或链接说明，并非不需要翻译的产品名、特性名或代码标识符；中文段落中出现整段未翻译的标题，违反“翻译普通标题和可读链接文字”的要求。
- 建议：分别译为“以 Cluster 为单位的 Block”（或“Block 作为 Cluster”）、“批量内存传输”和“kernel 配置”；链接目标保持不变。

### CUDA-R2-003 [minor]
- 任务：017
- 原文：`A similar synchronization effect can also be achieved with CUDA events ([CUDA Events](...)).`
- 译文：`使用 CUDA Events（[CUDA Events](...)）也可以实现类似的同步效果`
- 问题：同句连续重复 `CUDA Events`，且这里的复数普通名词不需要保留为英文；括号中的链接文字也与前面的英文重复，中文读起来生硬。
- 建议：改为“使用 CUDA 事件（参见 [CUDA 事件](...)）也可以实现类似的同步效果”；链接目标保持不变。

### CUDA-R2-004 [minor]
- 任务：018
- 原文：`Wsize is the warp size, which is equal to 32`
- 译文：`Wsize 是 warp size，等于 32`
- 问题：`warp` 按术语政策保留是合适的，但 `size` 是普通说明词，中文句中保留 `warp size` 属于不必要的未翻译混用。
- 建议：改为“`Wsize` 是 warp 大小，等于 32”。

### CUDA-R2-005 [minor]
- 任务：020
- 原文：链接文字 `CUDA Runtime API and CUDA Driver API`、`Virtual Memory Management`、`Primary Context Management`
- 译文：上述链接文字均保留英文
- 问题：这些是可读的章节名或链接说明，不是 API 标识符，也没有被翻译指南列为必须保留英文的专有名词；保留英文导致正文中文与链接文字夹杂。
- 建议：分别译为“CUDA Runtime API 与 CUDA Driver API”“虚拟内存管理”“主上下文管理”；URL 保持不变。

### CUDA-R2-006 [minor]
- 任务：021
- 原文：`CUDA unified virtual addressing permits communication...`；链接文字 `Unified Virtual Address Space`、`Virtual Memory Management`；标题中的 `PCI Access Control Services`
- 译文：`CUDA unified virtual addressing 允许...`；上述链接和标题文字保留英文
- 问题：`unified virtual addressing`、`Unified Virtual Address Space` 和 `Virtual Memory Management` 都是有成熟中文表达的通用技术概念；译文后文已经使用“虚拟内存管理”，前后不一致。PCI 访问控制服务也是可翻译的标准技术名称。
- 建议：分别使用“CUDA 统一虚拟寻址”“统一虚拟地址空间”“虚拟内存管理”和“PCI 访问控制服务”；保留 VMM、PCI、ACS 等缩写和链接目标。

### CUDA-R2-007 [minor]
- 任务：023
- 原文：`devices with compute capability 7.5 or higher and a CUDA driver version 535+ installed with Open Kernel Modules`
- 译文：`设备具有 Compute Capability 7.5 或更高版本，并且安装了驱动程序版本为 535+ 且带有 Open Kernel Modules 的 CUDA 驱动程序`
- 问题：“具有 Compute Capability 7.5 或更高版本”把计算能力等级写成了类似软件版本属性，搭配不自然；同一文件中其他位置使用的是“计算能力”。
- 建议：改为“计算能力为 7.5 或更高的设备，并安装版本为 535+ 且带有 Open Kernel Modules 的 CUDA 驱动程序”。

### CUDA-R2-008 [minor]
- 任务：024
- 原文：`the direction specified as cudaMemcpyKind is a performance hint, which can have a higher performance impact if any of the arguments is a unified memory pointer.`
- 译文：`通过 cudaMemcpyKind 指定的方向是一种性能提示；如果任一参数是 Unified Memory 指针，该提示可能产生更大的性能影响。`
- 问题：“提示可能产生更大的性能影响”容易被理解为提示本身带来额外性能损耗；原文意思是这种情况下该方向提示对性能的影响可能更大、更值得准确给出。
- 建议：改为“如果任一参数是 Unified Memory 指针，该方向提示对性能的影响可能更大。”

### CUDA-R2-009 [minor]
- 任务：025
- 原文：`Marking an address range as ‘discard’ will inform the Unified Memory driver...`
- 译文：`将地址范围标记为‘discard’会通知 Unified Memory 驱动程序...`
- 问题：引号内这里是普通动作名称，不是 API 标识符或必须保留英文的术语；保留 `discard` 与全段中文表述不协调。
- 建议：改为“将地址范围标记为‘丢弃’会通知 Unified Memory 驱动程序……”。

### CUDA-R2-010 [minor]
- 任务：028
- 原文：`Table 9 Device-only Graph Launch Streams`
- 译文：`表 9 仅设备端的 Graph Launch Streams`
- 问题：表题是普通说明文字，其中 `Graph Launch Streams` 没有作为代码或产品名受保护；保留英文形成不必要的中英混合标题，也与正文中的“设备启动”“启动到命名 stream”表述不一致。
- 建议：改为“表 9 仅设备端的图启动 stream”；表中各 `cudaStreamGraph...` 标识符及启动模式专名可继续保留英文。

## 术语与过度翻译专项
- 总体处理良好：`CUDA Graphs`、`Unified Memory`、`warp`、`thread block`、`cluster`、`kernel`、`stream`、`tile`、`TMA`、`NVLink`、`Compute Fabric Transport` 等 CUDA 术语和产品名均按指南保留英文，没有出现把 `warp`、`kernel`、`grid`、`tile` 等强行译成中文的不当做法。
- `landscape`、`bank`、`warp scheduler`、`async proxy`、`generic proxy`、`fire-and-forget/tail/sibling launch` 等处于“术语或通用描述”边界时，译文大多选择保留英文，符合避免过度翻译的总体方向；但 017、020、021、028 中少数普通标题、链接文字和表题也保留英文，已在上面的发现中单独列出。
- 未发现系统性漏译、脚注遗漏或整段未翻译；各任务的结构、表格、代码和受保护标记与原文保持一致。
