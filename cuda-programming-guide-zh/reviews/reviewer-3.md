# 独立翻译评审报告：评审人 3

## 范围
- 任务范围：独立审查 `tmp/cuda_pdf/jobs/orig/029` 至 `042` 与对应 `tmp/cuda_pdf/jobs/zh/` 译文的翻译质量；不评价 CUDA 技术内容本身，不修改译文。
- 已审任务：`029-04-special-topics-stream-ordered-memory-allocation-01`、`030-04-special-topics-cooperative-groups-01`、`031-04-special-topics-programmatic-dependent-launch-01`、`032-04-special-topics-fine-grained-synchronization-01`、`033-04-special-topics-fine-grained-synchronization-02`、`034-04-special-topics-green-contexts-01`、`035-04-special-topics-green-contexts-02`、`036-04-special-topics-locality-domains-01`、`037-04-special-topics-lazy-loading-01`、`038-04-special-topics-error-log-management-01`、`039-04-special-topics-async-barriers-01`、`040-04-special-topics-pipelines-01`、`041-04-special-topics-async-copies-01`、`042-04-special-topics-async-copies-02`。
- 结论：需修订（8 项）

## 发现
### CUDA-R3-001 [major]
- 任务：`031-04-special-topics-programmatic-dependent-launch-01`
- 原文：`concurrent launch also allows us to hide the launch latency of secondary_kernel behind the execution of primary_kernel.`
- 译文：`并发启动还允许我们将 secondary_kernel 的启动延迟隐藏到 primary_kernel 的执行过程之后。`
- 问题：“隐藏到……执行过程之后”在中文里表示把延迟推迟到主 kernel 执行结束之后，改变了原文“在主 kernel 执行期间掩盖次 kernel 启动延迟”的含义，容易误导读者。
- 建议：改为“并发启动还允许我们将 `secondary_kernel` 的启动延迟隐藏在 `primary_kernel` 的执行期间。”

### CUDA-R3-002 [major]
- 任务：`032-04-special-topics-fine-grained-synchronization-01`
- 原文：`executes a device-scope release fence ...`；后文另有 `executes a proxy fence`。
- 译文：`在设备作用域下执行 release 屏障 ...`；后文对应为 `执行 proxy 屏障`。
- 问题：`fence` 被译作“屏障”，与 `barrier`（屏障）混为同一概念，丢失了原文中两种同步机制的区分；同章 `042` 已将 `proxy fence` 正确译为“代理栅栏”，进一步显示此处术语不一致。
- 建议：统一改为“release 栅栏”和“proxy 栅栏”；涉及“critical path contains the fence”处也应相应改为“该栅栏”。

### CUDA-R3-003 [major]
- 任务：`030-04-special-topics-cooperative-groups-01`
- 原文：`Returns the handle to a group containing all threads in current thread block.`；另有 `create a handle for the implicit group`、`Group handles must be initialized ...` 等多次出现。
- 译文：表格及正文多处写成 `返回一个组的 handle`、`为隐式组创建 handle`、`组 handle 必须在声明时初始化`。
- 问题：这里的通用对象 `handle` 不是受保护 API 标识符，中文已有明确术语“句柄”；当前译法在标题、表格单元格和正文中大面积残留英文，影响可读性并与本批次使用“上下文句柄”的译法不一致。
- 建议：通用用法统一改为“组句柄”或“组的句柄”；例如“返回该组的句柄”“为隐式组创建句柄”“组句柄必须在声明时初始化”。若首次出现的 `Cooperative Group Handle` 被视为正式术语，可保留该首次专名，但后续泛称应使用“句柄”。

### CUDA-R3-004 [minor]
- 任务：`029-04-special-topics-stream-ordered-memory-allocation-01`
- 原文：`retrieving an OS-native handle to the pool with cudaMemPoolExportToShareableHandle()`；后文另有 `the requested handle type`。
- 译文：`使用 cudaMemPoolExportToShareableHandle() 获取该池的 OS 原生 handle`；后文为 `请求 handle 类型`。
- 问题：`handle` 是通用操作系统术语，此处应使用已确立的中文“句柄”；连续保留英文形成不必要的混合表达。
- 建议：分别改为“获取该内存池的 OS 原生句柄”“请求的句柄类型”，并同步修改附近两处 `OS 原生 handle`。

### CUDA-R3-005 [minor]
- 任务：`032-04-special-topics-fine-grained-synchronization-01`
- 原文：`the family-specific sm_107f or the architecture-specific sm_107a compilation target`
- 译文：`family-specific 目标 sm_107f 或 architecture-specific 目标 sm_107a`
- 问题：`family-specific` 和 `architecture-specific` 是普通限定语，并非产品名或代码标识符，留在中文句子中显得生硬，也属于不必要的英文残留。
- 建议：改为“特定于产品家族的 `sm_107f` 编译目标或特定于架构的 `sm_107a` 编译目标”。

### CUDA-R3-006 [minor]
- 任务：`032-04-special-topics-fine-grained-synchronization-01`
- 原文：`Whether the two kernels actually overlap remains opportunistic, as it is for programmatic dependent launch in general.`
- 译文：`两个 kernel 是否实际重叠仍然取决于机会。`
- 问题：“取决于机会”是英文 `opportunistic` 的生硬直译，不能自然表达“取决于运行时调度机会且不作保证”的含义。
- 建议：改为“仍然取决于运行时调度机会，并不保证实际发生”，或“仍然是机会性的，不能保证实际重叠”。

### CUDA-R3-007 [minor]
- 任务：`034-04-special-topics-green-contexts-01`
- 原文：`[Section 4.7.5] how to launch work that targets it`
- 译文：`[第 4.7.5 节]介绍如何启动以它为目标的 work`
- 问题：`work` 是普通叙述词，不属于需保留英文的 CUDA 专名；在句子末尾直接残留英文不符合翻译完整性要求。
- 建议：改为“介绍如何启动以它为目标的 GPU 工作”或“介绍如何启动面向它的工作”。

### CUDA-R3-008 [minor]
- 任务：`034-04-special-topics-green-contexts-01`（同类现象也见 `036-04-special-topics-locality-domains-01`）
- 原文：`currently streaming multiprocessors (SMs) and work queues (WQs)`
- 译文：`目前可划分的资源包括流式多处理器（SMs）和工作队列（WQs）`
- 问题：按照术语策略，具体 CUDA 硬件单元名称应保持英文；`streaming multiprocessor` 是 `SM` 的全称，与本项目其他译文保留该硬件名称的做法不一致，属于不必要的专名中文化。
- 建议：改为 `streaming multiprocessors（SMs）`，或直接使用 `SMs`；`036` 开头的同类表述建议同步处理。

## 术语与过度翻译专项
- 正确的受保护术语保留较多，例如 `Programmatic Dependent Launch`、`CUDA Graphs`、`Cooperative Groups`、`warp`、`thread block`、`grid`、`cluster`、`tile`、`stream`、`kernel`、`TMA`、`LDGSTS`、`mbarrier` 等，整体执行良好。
- 主要术语问题是 `fence` 在 `032` 中被译成“屏障”，而 `barrier` 也译为“屏障”；`042` 则正确使用“栅栏”，应全文统一为“栅栏”。
- 通用词 `handle` 在 `029`、`030` 中大量保留英文，其中 `030` 属系统性术语遗漏；应使用“句柄”。
- `034` 的普通词 `work` 未翻译；同篇及 `036` 将 `streaming multiprocessors` 译为“流式多处理器”，与保留 CUDA 硬件单元英文名称的策略不一致。
- 未发现将 `warp`、`thread block`、`grid`、`cluster`、`tile`、`kernel`、`lane` 或主要 CUDA 功能名错误翻译成中文的案例；也未发现译者擅自加入技术解释或改动原文结构内容。
