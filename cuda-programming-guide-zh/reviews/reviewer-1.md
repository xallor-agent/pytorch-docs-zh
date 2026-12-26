# 独立翻译评审报告：评审人 1

## 范围
- 任务范围：`tmp/cuda_pdf/jobs/orig/` 与 `tmp/cuda_pdf/jobs/zh/` 中 001–015 号任务；仅审查翻译准确性、漏译、未译自然语言、中文表达、术语一致性及专名过度翻译，不评价技术内容正确性。
- 已审任务：001-preface-01、002-01-introduction-introduction-01、003-01-introduction-programming-model-01、004-01-introduction-cuda-platform-01、005-02-basics-intro-to-cuda-cpp-01、006-02-basics-intro-to-cuda-cpp-02、007-02-basics-intro-to-cuda-python-01、008-02-basics-writing-cuda-kernels-01、009-02-basics-writing-cuda-kernels-02、010-02-basics-writing-tile-kernels-01、011-02-basics-writing-tile-kernels-02、012-02-basics-writing-tile-kernels-03、013-02-basics-asynchronous-execution-01、014-02-basics-asynchronous-execution-02、015-02-basics-understanding-memory-01。
- 结论：需修订（8 项；其中 4 项 major、4 项 minor，无 critical）。002、003、004、007、010、012、014、015 未发现需要报告的翻译问题。

## 发现
### CUDA-R1-001 [major]
- 任务：001-preface-01
- 原文：`CUDA graphs, dynamic parallelism, interoperability with graphics APIs, and unified memory.`
- 译文：`CUDA Graphs、动态并行、与图形 API 的互操作性以及 Unified Memory。`
- 问题：`Dynamic Parallelism` 是翻译规范明确要求保留英文的功能名，此处被改写成中文“动态并行”，违反专名保留规则，也与后文各任务中保留 `Dynamic Parallelism` 的处理不一致。
- 建议：改为 `CUDA Graphs、Dynamic Parallelism、与图形 API 的互操作性以及 Unified Memory。`

### CUDA-R1-002 [major]
- 任务：005-02-basics-intro-to-cuda-cpp-01
- 原文：`This programming guide focuses on the CUDA runtime API. The CUDA runtime API is the most commonly used way of using CUDA in C++ and is built on top of the lower level CUDA driver API.`
- 译文：`本编程指南重点介绍 CUDA 运行时 API。CUDA 运行时 API 是在 C++ 中使用 CUDA 最常见的方式，它构建在更底层的 CUDA 驱动程序 API 之上。`
- 问题：`CUDA Runtime API` 与 `CUDA Driver API` 是官方 API 名称，按规范应保留英文；译文将其译成“CUDA 运行时 API”和“CUDA 驱动程序 API”。同一任务第 11 行的链接标签又保留了 `CUDA Runtime API 与 CUDA Driver API`，形成内部不一致。
- 建议：统一保留 API 原名，例如改为 `本编程指南重点介绍 CUDA Runtime API。CUDA Runtime API 是在 C++ 中使用 CUDA 最常见的方式，它构建在更底层的 CUDA Driver API 之上。`

### CUDA-R1-003 [minor]
- 任务：005-02-basics-intro-to-cuda-cpp-01
- 原文：`the cooperative Groups APIs`
- 译文：`cooperative Groups API`
- 问题：规范要求的正式名称是 `Cooperative Groups`，此处大小写不规范，并与同一译文中其他位置使用的 `Cooperative Groups` 不一致。
- 建议：改为 `Cooperative Groups API`。

### CUDA-R1-004 [minor]
- 任务：006-02-basics-intro-to-cuda-cpp-02
- 原文：`dynamic parallelism`；`cooperative groups`
- 译文：`dynamic parallelism`；`cooperative groups`
- 问题：两个均为规范要求的命名 CUDA 功能，但译文使用全小写形式；同一任务后文已正确使用 `Cooperative Groups`，造成大小写和专名形式不一致。
- 建议：分别统一为 `Dynamic Parallelism` 和 `Cooperative Groups API`。

### CUDA-R1-005 [major]
- 任务：008-02-basics-writing-cuda-kernels-01
- 原文：`if a remote thread block is trying to read a given thread block’s shared memory, the program needs to ensure that the shared memory read by the remote thread block is completed before it can exit.`
- 译文：`如果某个远程 thread block 正在尝试读取给定 thread block 的共享内存，程序就需要确保该远程 thread block 读取的共享内存操作完成之后，该 thread block 才能退出。`
- 问题：译文连续出现两个“该 thread block”，第二个按最近指代容易被理解为远程 thread block，但原文 `it can exit` 指的是其共享内存正被读取的给定 thread block。该指代错误会把“提供共享内存的 block 必须延迟退出”误解成“发起读取的远程 block 等待自身读取完成”，影响同步生命周期的准确理解。
- 建议：改为 `如果某个远程 thread block 正在读取给定 thread block 的共享内存，程序必须确保该远程 thread block 完成这次读取后，给定 thread block 才能退出。`

### CUDA-R1-006 [minor]
- 任务：009-02-basics-writing-cuda-kernels-02
- 原文：`Cooperative groups is a software tool...`；`Cooperative groups provide both of these capabilities...`
- 译文：`Cooperative groups 是 CUDA C++ 中可用的一种软件工具...`；`Cooperative groups 通过软件提供这两项能力。`
- 问题：规范要求的正式功能名为 `Cooperative Groups`，译文在正文中多次使用 `Cooperative groups`，而同任务标题使用正确形式，造成命名不一致。
- 建议：正文统一改为 `Cooperative Groups`。

### CUDA-R1-007 [minor]
- 任务：011-02-basics-writing-tile-kernels-02
- 原文：`the target number of active CTAs per streaming multiprocessor (SM).`
- 译文：`每个流式多处理器（SM）上活跃 CTA 的目标数量。`
- 问题：`streaming multiprocessor` 是具体 CUDA 硬件单元名称，规范要求此类硬件名称保留英文；译文将其过度翻译为“流式多处理器”，与 003、005、006、007 等任务中保留 `streaming multiprocessor（SM）` 的处理不一致。
- 建议：改为 `每个 streaming multiprocessor（SM）上活跃 CTA 的目标数量。`

### CUDA-R1-008 [major]
- 任务：013-02-basics-asynchronous-execution-01
- 原文：`The reason the cudaDeviceSynchronize() call was needed is because the kernel launch is asynchronous and returns immediately.`
- 译文：`之所以需要调用 cudaDeviceSynchronize()，是因为 kernel launch 是异步的并且会立即返回。`
- 问题：规范只要求保留 `kernel` 等术语，`launch` 是普通叙述词，应译为“启动”。本任务正文多处直接保留 `kernel launch`（如第 20、36、48、52、54、79、87、163、425、469、475、500、594 行），而同任务标题和 003、006、008、014 等任务均使用“kernel 启动”，造成明显的中英混杂和术语不统一。
- 建议：将正文中的 `kernel launch` 统一改为 `kernel 启动`；上句可改为 `之所以需要调用 cudaDeviceSynchronize()，是因为 kernel 启动是异步的并且会立即返回。`

## 术语与过度翻译专项
- 已检查 `warp`、`thread block`、`grid`、`cluster`、`kernel`、`tile`、`lane`、`stream` 等高频 CUDA 术语：整体保留正确，未发现系统性地译成“线程束、线程块、网格、簇、内核、瓦片”等问题。
- 已检查 `CUDA Graphs`、`Unified Memory`、`TMA`、`Tensor Core`、`Cooperative Groups`、`Locality Domains` 等命名功能：多数处理正确；需要修正的问题集中在 `Dynamic Parallelism` 被译成“动态并行”（CUDA-R1-001）、`Cooperative Groups` 大小写不统一（CUDA-R1-003、CUDA-R1-004、CUDA-R1-006）以及 `streaming multiprocessor` 被过度译为“流式多处理器”（CUDA-R1-007）。
- 普通自然语言未译方面，最集中的问题是 013 中反复出现的 `kernel launch`（CUDA-R1-008）；其余任务未发现整句英文、列表项或表格可见文本漏译。
