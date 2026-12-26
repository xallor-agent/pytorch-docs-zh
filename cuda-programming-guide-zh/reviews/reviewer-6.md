# 独立翻译评审报告：评审人 6

## 范围
- 任务范围：`tmp/cuda_pdf/jobs/orig/` 与 `tmp/cuda_pdf/jobs/zh/` 中的 068–080 号任务；仅审查翻译准确性、漏译、未译自然语言、中文表达、术语一致性及专名过度翻译，不评价技术内容正确性。
- 已审任务：068-05-appendices-cpp-language-extensions-04、069-05-appendices-cpp-language-extensions-05、070-05-appendices-compile-time-01、071-05-appendices-mathematical-functions-01、072-05-appendices-mathematical-functions-02、073-05-appendices-mathematical-functions-03、074-05-appendices-mathematical-functions-04、075-05-appendices-device-callable-apis-01、076-05-appendices-device-callable-apis-02、077-05-appendices-device-callable-apis-03、078-05-appendices-cuda-cpp-memory-model-01、079-05-appendices-cuda-cpp-execution-model-01、080-notices-01。
- 结论：需修订（16 项；其中 7 项 major、9 项 minor，无 critical）。069、074 未发现需要报告的翻译问题。

## 发现
### CUDA-R6-001 [major]
- 任务：068-05-appendices-cpp-language-extensions-04
- 原文：“In separate compilation, the preprocessor macro `__CUDA_ARCH__` must not be used in headers to prevent objects from having different behaviors.”
- 译文：“在独立编译中，不得在头文件中使用预处理器宏 `__CUDA_ARCH__` 来阻止对象具有不同行为。”
- 问题：译文把“来阻止对象具有不同行为”挂在“不得使用”之后，变成禁止把该宏用于防止对象行为不同，逻辑方向和原文相反。原意是不得在头文件中使用该宏，以免不同对象产生不同行为。
- 建议：改为“在独立编译中，不得在头文件中使用预处理器宏 `__CUDA_ARCH__`，以免不同对象表现出不同行为。”

### CUDA-R6-002 [major]
- 任务：070-05-appendices-compile-time-01
- 原文：“In many cases, the boost in compile time might be an acceptable tradeoff for the measured runtime degradation.”
- 译文：“在许多情况下，编译时间的提升可能是对实测运行时退化可接受的取舍。”
- 问题：此处上下文是通过禁用循环展开来缩短编译耗时，`boost in compile time` 指编译速度提升或编译时间缩短；“编译时间的提升”会被理解为编译耗时反而增加，方向相反。同任务后文又将同一收益正确表述为“提升编译速度”，前后不一致。
- 建议：改为“在许多情况下，编译时间的缩短可能足以抵消实测到的运行时性能下降，从而是可接受的取舍。”

### CUDA-R6-003 [minor]
- 任务：070-05-appendices-compile-time-01
- 原文：“run the NVVM optimizer passes on the LTO-IR”
- 译文：“先对 LTO-IR 运行 NVVM 优化器遍”
- 问题：“优化器遍”不是自然的编译器中文表达，读起来像“优化器的遍数”，与 `passes` 的优化阶段含义不符。
- 建议：改为“先对 LTO-IR 运行 NVVM 优化器的各个优化 pass（或优化过程）”。

### CUDA-R6-004 [minor]
- 任务：071-05-appendices-mathematical-functions-01、072-05-appendices-mathematical-functions-02、075-05-appendices-device-callable-apis-01、076-05-appendices-device-callable-apis-02
- 原文：“Compute Capability 8.0 or higher.”（071）；“device compute capability”（072）；“Compute Capability 9.0+”（075）；“compute capability of 6.0 and higher”（076）
- 译文：“计算能力 8.0 或更高”（071）；“设备 compute capability”（072）；“Compute Capability 9.0+”（075）；“只有计算能力为 6.0 及更高的设备才受支持”（076）
- 问题：同一 CUDA 硬件规格术语在相邻任务中被分别写成“计算能力”、小写 `compute capability` 和 `Compute Capability`，形成明显的术语不一致。按规范应优先统一保留 CUDA 专有名称。
- 建议：统一使用 `Compute Capability`，例如“Compute Capability 为 8.0 或更高”“设备 Compute Capability”“只有 Compute Capability 为 6.0 及更高的设备才受支持”。

### CUDA-R6-005 [major]
- 任务：072-05-appendices-mathematical-functions-02、073-05-appendices-mathematical-functions-03
- 原文：“the functions are emulated by converting to a float type and then converting the result back.”
- 译文：“会通过转换为 float 类型再转换回结果来模拟这些函数。”
- 问题：“再转换回结果”把转换对象写成了“结果”，遗漏了应转换回原浮点类型这一关键含义，句子也不通顺。同样的表达在 072、073 的多个表格脚注和正文中重复出现。
- 建议：统一改为“这些函数会先转换为 `float` 类型进行模拟，再将结果转换回原类型。”

### CUDA-R6-006 [minor]
- 任务：073-05-appendices-mathematical-functions-03
- 原文：“Nearest Integer Floating-Point Operations”
- 译文：“最近整数浮点操作”
- 问题：“最近整数”容易被理解为“最新的整数”，不是数学上的“最接近的整数”；该标题、正文及表 59 标题重复使用了这一不自然表达。
- 建议：统一改为“最接近整数的浮点运算”或“就近取整浮点运算”。

### CUDA-R6-007 [major]
- 任务：075-05-appendices-device-callable-apis-01
- 原文：“Rank of the calling thread within \[0, num\_threads)”；“Rank of the calling block within \[0, num\_blocks)”；“Linear rank of the group”
- 译文：“调用线程在 \[0, num\_threads) 范围内的等级”；“调用 thread block 在 \[0, num\_blocks) 范围内的等级”；“该组在……中的线性等级”
- 问题：`rank` 在 Cooperative Groups 中表示组内线程、block 或 group 的位置序号/相对排名，不是层级高低上的“等级”。译成“等级”会引入原文没有的层级含义，并且贯穿多个 API 描述。
- 建议：将 `thread_rank`、`block_rank`、`cluster_rank` 等中的 `rank` 统一译为“秩”或“相对排名/序号”，例如“调用线程在 `[0, num_threads)` 中的相对排名（秩）”；`meta_group_rank` 可译为“线性排名（序号）”。

### CUDA-R6-008 [minor]
- 任务：075-05-appendices-device-callable-apis-01
- 原文：“Constructing the group handle via `coalesced_threads()` is opportunistic.”
- 译文：“通过 `coalesced_threads()` 构造组句柄是机会式的。”
- 问题：“机会式的”是生硬直译，不符合中文技术表达；原意是该构造只基于当时活动线程尽力而为，不保证具体返回哪些线程。
- 建议：改为“通过 `coalesced_threads()` 构造组句柄具有机会性，只基于当时处于活动状态的线程尽力而为。”

### CUDA-R6-009 [minor]
- 任务：075-05-appendices-device-callable-apis-01
- 原文：“partitions the parent group into a one-dimensional, row-major, tiling of subgroups.”
- 译文：“将父组划分为一维、行主序排列的子组 tiling。”
- 问题：“子组 tiling”把普通动名词 `tiling` 直接留在中文句中，既未译出“按 tile 划分”的动作，也使句法不完整。即使保留术语 `tile`，句子仍应完全中文化。
- 建议：改为“将父组按行主序划分为一维的 tile 子组。”

### CUDA-R6-010 [minor]
- 任务：076-05-appendices-device-callable-apis-02
- 原文：“calling group of threads or a larger group containing them need to be synchronized.”
- 译文：“需要同步调用线程组或包含它们的一个更大组。”
- 问题：“同步调用线程组”很容易被读成常见的“同步调用 + 线程组”，从而误解为同步地调用线程组；原文是指应同步“发起该调用的线程组”或包含它们的更大组。
- 建议：改为“需要同步发起调用的线程组，或同步包含这些线程的更大组。”

### CUDA-R6-011 [major]
- 任务：077-05-appendices-device-callable-apis-03
- 原文：“The fire-and-forget named stream (`cudaStreamFireAndForget`) allows...”；“Fire-and-forget launches are immediately scheduled for launch...”；“The tail launch named stream (`cudaStreamTailLaunch`) allows...”
- 译文：“命名 stream fire-and-forget（`cudaStreamFireAndForget`）允许……”；“Fire-and-forget launches 会立即调度启动……”；“命名 stream tail launch（`cudaStreamTailLaunch`）允许……”
- 问题：`fire-and-forget` 和 `tail launch` 作为命名 stream 的术语可以保留英文，但周围普通英文词和语法没有译成自然中文。`named stream fire-and-forget` 语序错误，`launches`、`grids` 等普通复数名词被直接留在中文句中；后文“要并发地 tail launch 多个 grids”也有同样的英汉硬拼接问题。整节多处重复，影响阅读。
- 建议：统一改写为“名为 fire-and-forget 的 stream”“fire-and-forget 启动会立即被调度执行”“名为 tail launch 的 stream”“要通过 tail launch 并发启动多个 grid”等自然中文句式。

### CUDA-R6-012 [major]
- 任务：078-05-appendices-cuda-cpp-memory-model-01
- 原文：“it affects an object in [managed memory](...) and [concurrentManagedAccess](...) is `1`”；“For more information on ... [managed memory](...)”
- 译文：“它影响[托管内存](...)中的对象，且 [concurrentManagedAccess](...) 为 `1`”；“有关……[托管内存](...)……的更多信息”
- 问题：`managed memory` 是 CUDA 特有的内存类别/功能名称。翻译规范要求此类专有术语保留英文，本项目其他相关任务也通常使用 `managed memory`；此处译成“托管内存”属于不必要的专名中文化。
- 建议：链接文字统一保留为 `managed memory`，例如“它影响 managed memory 中的对象”“有关 managed memory 的更多信息”。

### CUDA-R6-013 [minor]
- 任务：079-05-appendices-cuda-cpp-execution-model-01
- 原文：“parallel forward progress”；“concurrent forward progress guarantees”；“parallel forward progress guarantees”
- 译文：“并行前进保证”；“并发前进保证”；“并行前进保证”
- 问题：在 C++ 并发语义中，`forward progress` 通常译为“前向进展”或“向前推进”；“前进保证”过于字面，且“并行前进保证”“并发前进保证”在中文里不够自然、容易失去标准术语感。
- 建议：统一改为“前向进展保证”，并按原文区分“并发前向进展保证”和“并行前向进展保证”。

### CUDA-R6-014 [minor]
- 任务：079-05-appendices-cuda-cpp-execution-model-01
- 原文：“The forward progress provided by threads of execution created by the host implementation ... is implementation-defined behavior of the host implementation.”
- 译文：“由主机实现创建以执行 `main`、`std::thread` 和 `std::jthread` 的执行线程所提供的前进保证，是主机实现的由实现定义的行为。”
- 问题：“是主机实现的由实现定义的行为”出现“主机实现”重复，且定语链过长，句子生硬。
- 建议：改为“由主机实现创建、用于执行 `main`、`std::thread` 和 `std::jthread` 的执行线程所提供的前向进展保证，由主机实现定义。”

### CUDA-R6-015 [major]
- 任务：080-notices-01
- 原文：“No license, either expressed or implied, is granted under any NVIDIA patent right, copyright, or other NVIDIA intellectual property right under this document.”
- 译文：“本文档不授予 NVIDIA 任何专利权、著作权或其他 NVIDIA 知识产权下的任何明示或暗示许可。”
- 问题：译文语序会让读者理解为“本文档不授予 NVIDIA 任何专利权/著作权”，把 `NVIDIA patent right...` 错误地当成授予对象。原文含义是：对于任何 NVIDIA 专利权、著作权或其他 NVIDIA 知识产权，本文档均不授予明示或暗示许可。该歧义出现在法律许可条款中，影响较大。
- 建议：改为“本文档不授予任何位于 NVIDIA 专利权、著作权或其他 NVIDIA 知识产权之下的明示或暗示许可。”

### CUDA-R6-016 [minor]
- 任务：080-notices-01
- 原文：“It is customer’s sole responsibility to evaluate and determine the applicability of any information contained in this document...”
- 译文：“客户有全部责任评估并确定本文档所含任何信息的适用性……”
- 问题：“客户有全部责任评估”不符合自然法律中文表达，容易被读成“客户拥有全部责任”而非责任归属。
- 建议：改为“客户应自行负责评估并确定……”或“评估并确定……由客户全权负责。”

## 术语与过度翻译专项
- 已检查 `warp`、`thread block`、`grid`、`cluster`、`kernel`、`tile`、`lane`、`stream`、`Cooperative Groups`、`Unified Memory`、`Tensor Cores`、`Compute Capability` 等术语：075–077 对绝大多数结构化 CUDA 术语保留正确，未发现将 `warp`、`thread block`、`grid`、`cluster`、`tile` 译成既定禁用中文名的情况。
- 需要修订的专名/术语问题集中在：078 将 `managed memory` 过度译为“托管内存”（CUDA-R6-012）；071、072、075、076 对 `Compute Capability` 处理不一致（CUDA-R6-004）；075 将 Cooperative Groups 中表示位置序号的 `rank` 误译为“等级”（CUDA-R6-007）。
- 077 将 `Fire-and-Forget Stream`、`Tail Launch Stream` 作为命名 stream 标题保留英文本身可以接受，但正文必须把周围的普通英文词译成自然中文，相关混排问题见 CUDA-R6-011。
- 未发现整段、列表项、提示框、表格可见单元格或标题被系统性漏译；发现的问题主要是局部语义方向、术语一致性、专名过度翻译和中英硬拼接。
