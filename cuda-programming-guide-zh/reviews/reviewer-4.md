# 独立翻译评审报告：评审人 4

## 范围
- 任务范围：仅评审 `043` 至 `055` 共 13 个任务的翻译准确性、漏译、未译自然语言、中文可读性、术语一致性及专有术语过度翻译；不评价技术内容是否正确，不修改译文。
- 已审任务：043-04-special-topics-async-copies-03、044-04-special-topics-cluster-launch-control-01、045-04-special-topics-l2-cache-control-01、046-04-special-topics-memory-sync-domains-01、047-04-special-topics-inter-process-communication-01、048-04-special-topics-virtual-memory-management-01、049-04-special-topics-virtual-memory-management-02、050-04-special-topics-compute-fabric-transport-01、051-04-special-topics-compute-fabric-transport-02、052-04-special-topics-extended-gpu-memory-01、053-04-special-topics-dynamic-parallelism-01、054-04-special-topics-graphics-interop-01、055-04-special-topics-graphics-interop-02。
- 结论：需修订（9 项）

## 发现
### CUDA-R4-001 [major]
- 任务：043-04-special-topics-async-copies-03
- 原文：To find how many times the shared memory buffer relative to the swizzle pattern is shifted by that, apply the corresponding offset formula.
- 译文：要确定共享内存缓冲区相对于 swizzle pattern 偏移了多少次，请应用相应的偏移公式。
- 问题：“偏移了多少次”容易读成发生了多少次偏移动作，而这里要确定的是错位跨越了多少个 swizzle pattern 重复周期；该关键定量表述在中文中含义不清。
- 建议：要确定共享内存缓冲区相对于 swizzle pattern 因此产生了多少个重复周期的偏移，请套用相应的偏移公式。

### CUDA-R4-002 [minor]
- 任务：046-04-special-topics-memory-sync-domains-01
- 原文：Some CUDA applications may see degraded performance due to memory fence/flush operations waiting on more transactions than those necessitated by the CUDA memory consistency model.
- 译文：某些 CUDA 应用可能会因为内存 fence/flush 操作等待的事务多于 CUDA 内存一致性模型所要求的事务，而出现性能下降。
- 问题：本任务的标题已将 generic 的 “Memory Fence Interference” 译为“内存栅栏干扰”，下文也把 flush 译为“刷新”，但正文反复保留 `fence/flush`、`fence` 的英文，属于同一普通概念译法不一致，且并非必须保留的特定 CUDA 指令名。
- 建议：统一为“内存栅栏/刷新操作”，下文 generic 的 `fence` 可统一译为“栅栏”，`flush` 译为“刷新”；实际出现的指令或标识符仍保持原样。

### CUDA-R4-003 [major]
- 任务：048-04-special-topics-virtual-memory-management-01
- 原文：Unicast memory access in the context of VMM API refers to the controlled, direct mapping and access of physical memory to a unique virtual address range by a specific device or process.
- 译文：在 VMM API 的语境中，单播内存访问指由特定设备或进程对物理内存进行受控的直接映射，并将其访问到一个唯一的虚拟地址范围。
- 问题：“将其访问到一个……范围”把“访问”误作可带“到”的位移动词，搭配不成立，读者无法顺畅理解“映射到地址范围并进行访问”的关系。
- 建议：在 VMM API 的语境中，单播内存访问指由特定设备或进程将物理内存受控地直接映射到唯一的虚拟地址范围并进行访问。

### CUDA-R4-004 [major]
- 任务：049-04-special-topics-virtual-memory-management-02
- 原文：writes to one proxy of the allocation are considered inconsistent and incoherent with any other proxy of the same memory
- 译文：对该分配某个代理的写入会被视为与同一内存的任何其他代理不一致且不具一致性。
- 问题：“不一致且不具一致性”是用两个高度重复的否定表达翻译两个并列术语，语义辨析被抹平；紧接着的“被视为拥有不一致且不具一致性的代理”也生硬难读。
- 建议：将两者区分为“不一致且不连贯”，例如“对该分配某个代理的写入，相对于同一内存的任何其他代理，都会被视为不一致且不连贯”；后句相应改为“也被视为具有不一致且不连贯的代理”。

### CUDA-R4-005 [minor]
- 任务：050-04-special-topics-compute-fabric-transport-01
- 原文：so they must be queried for the specific configuration being created rather than assumed.
- 译文：因此必须针对所创建的特定配置进行查询，而不是主观假定。
- 问题：原文只说不能靠假定，译文加入“主观”这一评价性限定，增加了原文没有的语气和贬义色彩。
- 建议：因此必须针对所创建的特定配置进行查询，而不能靠假定。

### CUDA-R4-006 [major]
- 任务：051-04-special-topics-compute-fabric-transport-02
- 原文：`cuLogicalEndpointBindMem` binds by allocation handle, using the `CUmemGenericAllocationHandle` returned by `cuMemCreate`.
- 译文：`cuLogicalEndpointBindMem` 通过分配 handle `CUmemGenericAllocationHandle` 绑定，该 handle 由 `cuMemCreate` 返回。
- 问题：普通技术名词 `handle` 在本任务正文和表格中反复原样保留为英文，而相邻的 048、049 任务对同一概念稳定使用“句柄”。这造成连续章节内明显的术语不一致，也属于本可自然翻译的普通词语未翻译；应保留的是 `CUmemGenericAllocationHandle` 等标识符，而不是普通名词 `handle`。
- 建议：本任务中 generic 的 `handle` 统一译为“句柄”，例如“通过分配句柄 `CUmemGenericAllocationHandle` 绑定，该句柄由 `cuMemCreate` 返回”；表格中的 “compute fabric transport handle” 相应译为“compute fabric transport 句柄”，标识符保持原样。

### CUDA-R4-007 [major]
- 任务：051-04-special-topics-compute-fabric-transport-02
- 原文：increments the transaction count by the byte count divided by 16
- 译文：并将事务计数增加字节数除以 16
- 问题：“增加字节数除以 16”缺少连接“增加的数值”的结构，字面上会被拆成“增加字节数”与“除以 16”两个未连接的动作，无法清楚表达事务计数的增量是字节数除以 16 的结果。
- 建议：并将事务计数增加该字节数除以 16 所得的商

### CUDA-R4-008 [minor]
- 任务：051-04-special-topics-compute-fabric-transport-02
- 原文：A completion object that tracks fabric operations must be waited on before that object is deallocated.
- 译文：跟踪 fabric 操作的完成对象必须在该对象释放之前被等待。
- 问题：“被等待”是生硬的英文被动语态移植，不符合中文技术写作习惯，动作主体和等待动作也不如主动表达清楚。
- 建议：在释放跟踪 fabric 操作的完成对象之前，必须先等待该对象完成。

### CUDA-R4-009 [minor]
- 任务：052-04-special-topics-extended-gpu-memory-01
- 原文：NUMA (Non-Uniform Memory Access)
- 译文：NUMA（Non-Uniform Memory Access，非一致性内存访问）
- 问题：原文已经以英文完整名称引入缩写，按翻译规范应保留该给定形式，无须再加中文全称译名。译文额外加入的原括号释义既非原文所有，也属于对可由中文读者按通用缩写理解的术语作重复中文化。
- 建议：NUMA（Non-Uniform Memory Access）

## 术语与过度翻译专项
- 总体检查：专有名称和 CUDA 术语的处理总体合理。例如 043 保留 TMA、swizzle pattern；044 保留 Cluster Launch Control、cluster、kernel；045 保留 L2 Cache；048 保留 VMM API、fabric memory；050 保留 compute fabric、endpoint；053 对 grid、kernel 等均未生造中文名；054、055 保留 Vulkan、CUDA、NvSciBuf、NvSciSync 等产品与 API 名称。普通叙述中的 thread、memory、synchronization、driver 等也大多正常译为“线程、内存、同步、驱动程序”。
- 需修订的术语问题：046 在同一任务内混用“内存栅栏”与未翻译的 generic `fence/flush`；051 连续使用英文 `handle`，与 048、049 的“句柄”不一致；052 在源文已给出英文全称后额外添加“非一致性内存访问”中文释义。未发现把 `warp`、`thread block`、`grid`、`cluster`、`kernel`、`tile`、`lane` 等 CUDA 编程术语生硬译成中文的情况。
- 未单列问题说明：044、045、047、053、054、055 未发现达到报告门槛的漏译、错译、明显病句或不当术语中文化；053 中 `*n*<sup>th</sup>` 的中英混排属于受保护原文标记的保留，未据此判为翻译错误。
