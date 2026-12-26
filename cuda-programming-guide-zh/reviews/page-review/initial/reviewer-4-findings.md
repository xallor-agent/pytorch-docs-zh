# Reviewer R4 页面翻译评审发现

## 汇总
- 分配并检查页面数：407
- 结论：PASS 402 页，FAIL 5 页
- FAIL 页面：23、145、301、352、603
- 评审范围仅限翻译质量：漏译、错译、中文表达、未译的普通叙述或普通术语、专有术语处理。代码和代码注释按要求保留英文，不视为漏译。

## PR4-001｜page 23｜通用术语未翻译且上下文不一致（major）
- 原文：The CPU and the memory directly connected to it are called the *host* and *host memory*, respectively. A GPU and the memory directly connected to it are referred to as the *device* and *device memory*, respectively. ... The code an application executes on the GPU is referred to as *device code* ...
- 译文：CPU 以及直接与其相连的内存分别称为 host 和 host memory。GPU 以及直接与其相连的内存分别称为 device 和 device memory。……应用在 GPU 上执行的代码称为 device code；
- 问题：`host`、`host memory`、`device`、`device memory`、`device code` 是普通的基础概念，既非产品名也非 CUDA 专有标识符。翻译规范明确将 host、device 列为应使用中文的普通术语；本页紧接着又使用“主机代码”“主机内存”“设备内存”，同一页内术语处理不一致。保留 `GPU`、`CPU`、`kernel` 英文没有问题，但这些基础概念不应整组留英文。
- 建议：分别译为“主机”“主机内存”“设备”“设备内存”“设备代码”，例如“CPU 以及直接与其相连的内存分别称为主机和主机内存。GPU 以及直接与其相连的内存分别称为设备和设备内存。”`kernel` 等按规范继续保留英文。

## PR4-002｜page 145｜被动直译造成中文生硬（minor）
- 原文：If threads of a warp diverge via a data-dependent conditional branch, the warp executes each branch path taken, disabling threads that are not on that path.
- 译文：如果一个 warp 中的线程通过依赖数据的分支产生分歧，warp 会执行每个被走到的分支路径，并禁用不在该路径上的线程。
- 问题：“被走到的分支路径”是英文后置过去分词 `branch path taken` 的逐字搬运；“走分支路径”在中文里通常由执行者主动完成，给路径加“被走到”读起来生硬，也不如直接说明 warp 实际走哪些路径清楚。
- 建议：改为“warp 会执行它实际走到的每个分支路径，并禁用不在该路径上的线程”，或“warp 会依次执行每个被采取的分支路径，并禁用不在该路径上的线程”。

## PR4-003｜page 301｜被动结构“被预期到达”不自然（minor）
- 原文：The `bar.arrive_and_drop()` operation arrives on the barrier to fulfill the participating thread’s obligation to arrive in the **current** phase, and then decrements the expected arrival count for the **next** phase so that this thread is no longer expected to arrive on the barrier.
- 译文：`bar.arrive_and_drop()` 操作会到达屏障，以履行参与线程在当前阶段到达的义务，然后将下一个阶段的预期到达计数减一，使该线程不再被预期到达屏障。
- 问题：“使该线程不再被预期到达屏障”把 `is no longer expected to arrive` 硬套成“被预期 + 动词”结构，中文语法关系别扭；“预期”的对象应是人或该线程会到达这一事件，而不是直接“被预期到达”。
- 建议：改为“使下一个阶段不再预期该线程会到达屏障”，或更简洁地译为“使该线程不再计入下一个阶段的应到达次数”。

## PR4-004｜page 352｜未解析的引用标记直接出现在正文（major）
- 原文：See below (single-node CUDA IPC) and ref::virtual-memory-management for the specific APIs used to establish and exchange process-portable and node and operating system instance-portable handles that are used to obtain process-local device pointers for GPU communication.
- 译文：关于用于建立并交换可在进程间以及节点和操作系统实例间移植的句柄（这些句柄用于获取进程本地设备指针以进行 GPU 通信）的具体 API，请参见下文（单节点 CUDA IPC）和 ref::virtual-memory-management。
- 问题：最终页面图像与文本都直接显示 `ref::virtual-memory-management`。这是未解析的交叉引用标记，不是应保留展示的 API、标识符或产品名；中文读者看到的是内部引用键而不是对应章节名称。即使原始抽取文本已有该缺陷，最终中文页面仍应把可见引用文字转换为“第 4.18 节：虚拟内存管理”或“虚拟内存管理”等对应章节名，同时保留实际链接目标。
- 建议：将正文中的可见文字改为“和虚拟内存管理一节”或“和第 4.18 节（虚拟内存管理）”，并让链接指向相应章节；不要显示 `ref::virtual-memory-management`。

## PR4-005｜page 603｜“被弱存储到……指针中”搭配生硬（minor）
- 原文：In case of the pointer store variant, result of the reduction will be weakly stored into the `dst` pointer.
- 译文：对于指针存储变体，归约结果会被弱存储到 `dst` 指针中。
- 问题：“弱存储”可作为弱一致性语境下的技术表达保留，但“被弱存储到 `dst` 指针中”把内存位置（指针所指向的位置）说成文件容器般的“指针中”，并叠用“被……到”被动结构，中文不自然。
- 建议：改为“对于指针存储变体，归约结果会以弱存储方式写入 `dst` 所指向的位置”，或“对于指针存储变体，归约结果会弱写入 `dst` 指向的内存”。
