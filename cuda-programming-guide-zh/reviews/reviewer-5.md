# 独立翻译评审报告：评审人 5

## 范围
- 任务范围：CUDA Programming Guide 13.5 中文翻译任务 056–067
- 已审任务：056、057、058、059、060、061、062、063、064、065、066、067（共 12 个任务）
- 结论：需修订（14 项，其中 major 4 项、minor 10 项）

## 发现
### CUDA-R5-001 [major]
- 任务：056-04-special-topics-graphics-interop-03
- 原文：Additionally, the wait that waits on this signal must be issued after this signal has been issued. / Additionally, the signal must be issued before the wait can be issued.
- 译文：此外，等待此信号的 wait 必须在该信号发出之后才能发出。 / 此外，signal 必须在该 wait 发出之前发出。
- 问题：核心同步动作的普通名称 `wait`、`signal` 被直接留在中文句子中，且“等待此信号的 wait”“该 wait”读起来明显中英混杂；同段又把 signal 译为“信号”或“signal 操作”，用词不一致。
- 建议：分别改为“此外，等待该信号的等待操作必须在该信号发出之后发出”和“此外，必须先发出信号，才能发出等待”。后文的 `signal 操作` 也宜统一为“信号操作”。

### CUDA-R5-002 [minor]
- 任务：057-04-special-topics-driver-entry-point-access-01
- 原文：Since the ABI and function signatures of the `_v2` and `_v3` symbols might differ, calling the `_v3` function using the `_v10010` typedef intended for the `_v2` symbol would exhibit undefined behavior.
- 译文：由于 `_v2` 和 `_v3` 符号的 ABI 与函数签名可能不同，使用 `_v3` 函数并搭配 `_v10010` typedef 时，后者本用于 `_v2` 符号，因此会导致未定义行为。
- 问题：句子把“调用 `_v3` 函数”写成“使用 `_v3` 函数”，并通过“后者本用于”补入括号式说明，逻辑关系不够直接，读起来像逐词拼接。
- 建议：改为“由于 `_v2` 和 `_v3` 符号的 ABI 与函数签名可能不同，使用本用于 `_v2` 符号的 `_v10010` typedef 调用 `_v3` 函数会导致未定义行为。”

### CUDA-R5-003 [major]
- 任务：059-05-appendices-environment-variables-01
- 原文：The environment variable controls the CUDA graph’s execution priority relative to the stream priority it inherits from the stream in which it is launched.
- 译文：该环境变量控制 CUDA Graph 的执行优先级，相对于它从启动所在 stream 继承的 stream 优先级。
- 问题：译文在“相对于……”处变成悬空成分，没有完整表达“控制 A 相对于 B 的优先级”这一关系，属于明显的病句。
- 建议：改为“该环境变量控制 CUDA Graph 相对于其从启动所在 stream 继承的 stream 优先级而言的执行优先级。”

### CUDA-R5-004 [minor]
- 任务：059-05-appendices-environment-variables-01
- 原文：preventing the driver from opening a connection to the `nvidia-nsight-perf` daemon / if the daemon is present
- 译文：防止驱动程序在初始化期间打开与 `nvidia-nsight-perf` daemon 的连接 / 如果该 daemon 存在
- 问题：`daemon` 是普通技术名词而非产品名或受保护标识符，同一节中连续多次未翻译；中文技术文本通常使用“守护进程”。`nvidia-nsight-perf` 本身保留英文即可。
- 建议：将各处 `daemon` 改为“守护进程”，例如“与 `nvidia-nsight-perf` 守护进程建立连接”。

### CUDA-R5-005 [minor]
- 任务：059-05-appendices-environment-variables-01；065-05-appendices-cpp-language-extensions-01
- 原文：All devices used in the process that support managed memory must be peer-to-peer compatible. / dynamically allocated managed memory
- 译文：进程中使用的、支持 managed memory 的所有设备必须彼此兼容点对点访问。 / 动态分配的 managed 内存
- 问题：`managed memory` 在前一处完全未翻译，在后一处形成“managed 内存”的半翻译混用表达；审查范围内其他相关内容通常使用“托管内存”，术语不统一。
- 建议：统一改为“托管内存”，分别为“进程中使用的、支持托管内存的所有设备……”和“动态分配的托管内存”。

### CUDA-R5-006 [minor]
- 任务：060-05-appendices-cpp-language-support-01
- 原文：Familiar template syntax for generic lambdas
- 译文：泛型 lambda 的熟悉模板语法
- 问题：这是 C++20 特性表条目；当前译法把“familiar”直接前置成定语，读起来像“熟悉的模板语法属于泛型 lambda”，没有自然表达该特性允许使用熟悉的模板语法。
- 建议：改为“泛型 lambda 可使用熟悉的模板语法”。

### CUDA-R5-007 [minor]
- 任务：060-05-appendices-cpp-language-support-01
- 原文：Efficient sized delete for variable sized classes
- 译文：可变大小类的高效带大小删除
- 问题：“带大小删除”是为 `sized delete` 生造的逐字表达，搭配“高效”后语序生硬，读者不易识别这是 C++ 的 sized deallocation 特性。
- 建议：保留成熟术语 `sized delete`，改为“适用于可变大小类的高效 sized delete”；若需中文说明，可写“带大小释放”。

### CUDA-R5-008 [minor]
- 任务：061-05-appendices-cpp-language-support-02
- 原文：Make `()` more optional for lambdas (Down with `()`!)
- 译文：使 `()` 对 lambda 更可选（Down with `()`！）
- 问题：括号中的自然语言口号完整保留为英文，且“使 `()` 对 lambda 更可选”不是自然地道的汉语表达；这是表格中的说明性文字，不是 API 或论文标识符。
- 建议：改为“使 lambda 的 `()` 更加可选（告别 `()`！）”。

### CUDA-R5-009 [minor]
- 任务：061-05-appendices-cpp-language-support-02
- 原文：Such features include mathematical functions, memory operations, synchronization primitives, container extensions, high-level abstractions of CUDA intrinsics, C++ PTX wrappers, and more.
- 译文：这些功能包括数学函数、内存操作、同步原语、容器扩展、CUDA intrinsics 的高级抽象、C++ PTX 包装器等等。
- 问题：`intrinsics` 是普通技术术语，同一任务后面已将 `intrinsic functions` 译为“内建函数”，此处保留英文造成术语不一致。
- 建议：改为“CUDA 内建函数的高级抽象”。

### CUDA-R5-010 [minor]
- 任务：061-05-appendices-cpp-language-support-02
- 原文：The function sets `size` bytes of memory block pointed by `ptr` to `value`, interpreted as an `unsigned char`.
- 译文：该函数将 `size` 个字节（由 `ptr` 指向的内存块）设置为 `value`，并按 `unsigned char` 解释。
- 问题：原句中“interpreted as an `unsigned char`”修饰的是 `value`；译文省略了被解释对象，容易让读者误以为是把 `size` 个字节整体按 `unsigned char` 解释。
- 建议：改为“该函数将 `ptr` 所指向内存块中的 `size` 个字节设置为 `value`（按 `unsigned char` 解释）。”

### CUDA-R5-011 [minor]
- 任务：064-05-appendices-cpp-language-support-05
- 原文：If the body of `F` attempts to ODR-use a namespace scope device or `__tile__` variable or a non-host non-`constexpr` function
- 译文：如果 `F` 的函数体尝试对命名空间作用域的 device 变量、`__tile__` 变量或非主机非 `constexpr` 函数进行 ODR 使用
- 问题：这里原文的 `device` 是普通描述词，并非受保护的 `__device__` 标识符；中文句中单独保留 `device` 属于不必要的未翻译英文。
- 建议：改为“命名空间作用域的设备变量”。

### CUDA-R5-012 [major]
- 任务：065-05-appendices-cpp-language-extensions-01；066-05-appendices-cpp-language-extensions-02
- 原文：Device (streaming multiprocessor) / at least one thread block can run on a streaming multiprocessor
- 译文：设备（流式多处理器） / 至少有一个 thread block 可以在流式多处理器上运行
- 问题：`Streaming Multiprocessor` 是 NVIDIA 的具体硬件单元名称，且任务 058 已多次保留英文 `Streaming Multiprocessor（SM）`；这里改写成“流式多处理器”属于对具体硬件名称的过度翻译，并与同批译文不一致。
- 建议：保留英文名称，分别改为“设备（Streaming Multiprocessor）”和“至少有一个 thread block 可以在 Streaming Multiprocessor 上运行”，必要时沿用前文的 SM 缩写。

### CUDA-R5-013 [minor]
- 任务：066-05-appendices-cpp-language-extensions-02
- 原文：Memory fence and synchronization functions enforce a sequentially consistent ordering of memory accesses.
- 译文：内存栅栏和同步函数强制执行内存访问的顺序一致顺序。
- 问题：“顺序一致顺序”语义重复且不合汉语表达习惯，属于逐词组合造成的生硬译文。
- 建议：改为“内存栅栏和同步函数强制内存访问采用顺序一致的排序”，或“强制执行顺序一致的内存访问顺序”。

### CUDA-R5-014 [major]
- 任务：067-05-appendices-cpp-language-extensions-03
- 原文：If `srcLane` is outside the range `[0, width - 1]`, the result corresponds to the value held by the `srcLane % width`, which is within the same subsection.
- 译文：如果 `srcLane` 超出范围 `[0, width - 1]`，则结果对应于 `srcLane % width` 所持有值，该 lane 位于同一子区段内。
- 问题：`srcLane % width` 计算得到的是 lane 编号，本身不能“持有值”；译文省略了“由该编号标识的 lane 所持有”这一关键结构，句子缺成分且语义关系错误。
- 建议：改为“如果 `srcLane` 超出范围 `[0, width - 1]`，则结果对应于 `srcLane % width` 所标识 lane 持有的值，该 lane 位于同一子区段内。”

## 术语与过度翻译专项
- 总体检查：`warp`、`thread block`、`grid`、`cluster`、`kernel`、`tile`、`lane`、`stream` 等规定保留的 CUDA 核心术语在 056–067 中绝大多数处理正确。例如 058、061、065、066、067 中均保留了 `grid`、`thread block`、`warp`、`cluster`、`kernel`、`tile`、`lane` 和 `stream`，没有出现“线程束”“内核”“网格”“簇”“瓦片”等过度翻译。
- 正确保留的专名示例：`Unified Memory`、`CUDA Graphs`、`Streaming Multiprocessor（SM）`、`L2 Cache`、`Tensor Core`、`Green Contexts`、`CUB`、`libcu++`、`Nsight Perf CUDA Provider`、`Lazy Function Finalization（LFF）` 均作为功能名或硬件/产品名保留，处理合理。
- 需要修订的术语问题：`Streaming Multiprocessor` 在 065、066 中被过度翻译为“流式多处理器”（见 CUDA-R5-012）；`managed memory` 在 059、065 中出现“managed memory / managed 内存”的不统一表达（见 CUDA-R5-005）；`intrinsics` 在 061 中一处保留英文、另一处译为“内建函数”（见 CUDA-R5-009）。
- 普通英文残留：056 的 `wait`、`signal`（CUDA-R5-001）、059 的 `daemon`（CUDA-R5-004）、064 的 `device`（CUDA-R5-011）都属于普通技术词而非必须保留的标识符或受保护名称。
