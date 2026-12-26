# Reviewer R1 Page Findings

Scope: all 425 pages assigned to R1 in `tmp/cuda_pdf/page_review/assignments/reviewer-1.csv`. This report records only translation-quality findings. Technical correctness of the CUDA documentation is outside scope.

### PR1-001

- Page: 12
- English source excerpt: `4.23. Driver Entry Point Access`
- Chinese excerpt: `4.23. 驱动程序入口点访问`
- Issue: The official CUDA feature/section name is unnecessarily translated, while the body of job 057 retains `Driver Entry Point Access APIs`. This also makes the table of contents inconsistent with the feature name used in the text.
- Suggested correction: Retain `Driver Entry Point Access` in the TOC entry, for example `4.23. Driver Entry Point Access`.

### PR1-002

- Page: 52
- English source excerpt: `allow thread blocks in the cluster to perform hardware-supported synchronization using the cooperative groups API cluster.sync()`
- Chinese excerpt: `允许 cluster 中的 thread blocks 使用 Cooperative Groups API API cluster.sync() 执行硬件支持的同步。`
- Issue: `API` is duplicated, and the link label has been expanded from `cooperative groups` to `Cooperative Groups API`, colliding with the following `API`. The rendered sentence is visibly malformed and awkward.
- Suggested correction: Keep the canonical name once, for example `使用 Cooperative Groups API 的 cluster.sync() 执行硬件支持的同步`.

### PR1-003

- Page: 83
- English source excerpt: `the feature section covering cooperative groups`
- Chinese excerpt: `介绍 cooperative groups 的功能章节对此进行了详细说明。`
- Issue: The named CUDA programming model extension is left in lowercase here, although the same page and the terminology guide use `Cooperative Groups`. This is a terminology-consistency defect rather than a technical issue.
- Suggested correction: Use `Cooperative Groups`, for example `介绍 Cooperative Groups 的功能章节对此进行了详细说明`.

### PR1-004

- Page: 131
- English source excerpt: `If any compilation unit uses CUDA runtime API functions, the application must be linked with the CUDA runtime library.`
- Chinese excerpt: `如果任何编译单元使用了 CUDA 运行时 API 函数，则应用程序必须与 CUDA 运行时库链接。`
- Issue: The official API name `CUDA Runtime API` has been over-translated into `CUDA 运行时 API`. The generic runtime library may be described in Chinese, but the API proper name should remain exact.
- Suggested correction: `如果任何编译单元使用了 CUDA Runtime API 函数，则应用程序必须与 CUDA 运行时库链接。`

### PR1-005

- Page: 136
- English source excerpt: `the thread block cluster size can be configured on a per-launch basis` and `the triple-chevron launch`
- Chinese excerpt: `它可以针对同一 kernel 的不同 launch 进行更改` and `使用该注解时，三尖括号 launch 中的第一个参数表示 cluster 维度`
- Issue: The ordinary noun `launch` is left untranslated twice in running Chinese prose. The policy keeps `kernel` in English but translates ordinary wording around it as Chinese.
- Suggested correction: Use `不同的启动` in the first sentence and `三尖括号启动语法` (or `尖括号启动写法`) in the second.

### PR1-006

- Page: 137
- English source excerpt: `When specifying a dynamic shared memory size and/or a stream during kernel launch` and `A similar synchronization effect can also be achieved with CUDA events ([CUDA Events](...))`
- Chinese excerpt: `在 kernel launch 期间指定动态共享内存大小和/或 stream 时` and `使用 CUDA 事件（CUDA 事件）也可以实现类似的同步效果`
- Issue: The first sentence leaves the ordinary combination `kernel launch` untranslated. The second renders the linked proper name `CUDA Events` as Chinese and therefore produces the redundant, awkward `CUDA 事件（CUDA 事件）`.
- Suggested correction: Use `在 kernel 启动期间...`; for the second sentence retain the linked name, for example `使用 CUDA 事件（参见 CUDA Events）也可以实现类似的同步效果`.

### PR1-007

- Page: 138
- English source excerpt: `use of non-timing CUDA events is recommended, as described in [CUDA Events](...)`
- Chinese excerpt: `建议使用非计时 CUDA 事件，如 CUDA 事件 所述。`
- Issue: Translating the linked proper section/feature name `CUDA Events` as `CUDA 事件` creates an awkward repetition and breaks terminology consistency with job 013, which retains `CUDA Events`.
- Suggested correction: Use `建议使用非计时 CUDA 事件，如 CUDA Events 所述` or `...（参见 CUDA Events）`.

### PR1-008

- Page: 139
- English source excerpt: `include any other commands within the same stream as the launch being checked`
- Chinese excerpt: `与正在检查的 launch 位于同一 stream 中的任何其他命令`
- Issue: The ordinary noun `launch` is left untranslated in running prose, producing mixed, unpolished Chinese.
- Suggested correction: `与正在检查的启动位于同一 stream 中的任何其他命令`.

### PR1-009

- Page: 251
- English source excerpt: `cudaLaunchCooperativeKernel is a CUDA runtime API function used to launch a single-device kernel that employs cooperative groups`
- Chinese excerpt: `cudaLaunchCooperativeKernel 是一个 CUDA runtime API 函数，用于启动使用 cooperative groups 的单设备 kernel`
- Issue: The named extension is written in lowercase `cooperative groups`, and the API name appears in noncanonical lowercase `CUDA runtime API`. Both are official CUDA names that should preserve their established form.
- Suggested correction: Use `CUDA Runtime API` and `Cooperative Groups`, while translating the surrounding prose: `...是一个 CUDA Runtime API 函数，用于启动使用 Cooperative Groups 的单设备 kernel...`.

### PR1-010

- Page: 256
- English source excerpt: `[Programmatic dependent launch](...) lets the consumer launch early and run its setup work while the producer is still executing.` The following table also labels the mechanism `Programmatic dependent launch`.
- Chinese excerpt: `编程式依赖启动允许消费者提前启动，并在生产者仍在执行时完成其设置工作。` The table uses `编程式依赖启动` again.
- Issue: `Programmable Dependent Launch` is explicitly a retained CUDA feature name in the terminology policy. Coining and repeating `编程式依赖启动` is an unnecessary over-translation.
- Suggested correction: Retain `Programmable Dependent Launch` in the paragraph and table, translating only the grammar around it, for example `Programmable Dependent Launch 允许消费者提前启动...`.

### PR1-011

- Page: 259
- English source excerpt: `The producer writes the sentinel to its own output before it triggers the dependent launch.`
- Chinese excerpt: `生产者先向其自身的输出写入哨兵值，再触发依赖启动。`
- Issue: `依赖启动` is a newly coined Chinese rendering of the dependent-launch feature, rather than the required retained English term. It also reads as a literal calque in this sentence.
- Suggested correction: Refer to the named mechanism directly, for example `...再触发 Programmable Dependent Launch` or `...再触发相应的 Programmable Dependent Launch`.

### PR1-012

- Page: 261
- English source excerpt: `pairs fine-grained synchronization with [programmatic dependent launch](...)`, and twice `in a CUDA graph` / `captured into a CUDA graph`.
- Chinese excerpt: `本章将细粒度同步与编程式依赖启动配合使用`, `或在 CUDA 图中...`, and `当这两个 stream 被捕获到 CUDA 图中时`.
- Issue: `Programmable Dependent Launch` is over-translated as `编程式依赖启动`. The official CUDA Graphs/graph terminology is also turned into the nonstandard `CUDA 图`, whereas other jobs retain `CUDA Graphs` and `CUDA graph` consistently.
- Suggested correction: Retain `Programmable Dependent Launch` and use `CUDA Graph` (or `CUDA 图` only if an established local convention existed, which it does not here), for example `...与 Programmable Dependent Launch 配合使用` and `在 CUDA Graph 中`.

### PR1-013

- Page: 262
- English source excerpt: `Because a separate kernel writes the sentinel (see Section 4.6.4.2), nothing has to precede the trigger, and the producer triggers the dependent launch at its start.`
- Chinese excerpt: `生产者 kernel 可以在启动之初就触发依赖启动。`
- Issue: `依赖启动` again translates the named dependent-launch concept into a nonstandard Chinese noun phrase.
- Suggested correction: Retain the feature name, for example `生产者 kernel 可以在启动之初就触发 Programmable Dependent Launch` or refer to it as `触发该启动过程` without coining a Chinese feature name.

### PR1-014

- Page: 281
- English source excerpt: `one could potentially use the CUDA driver API cuGraphKernelNodeGetParams(graph_node, &node_params)`
- Chinese excerpt: `可以尝试使用 CUDA 驱动程序 API cuGraphKernelNodeGetParams(...)`
- Issue: The official API family name `CUDA Driver API` is over-translated. Translating later generic references to `驱动程序 API` is acceptable, but the canonical name should remain exact.
- Suggested correction: `可以尝试使用 CUDA Driver API cuGraphKernelNodeGetParams(...)`.

### PR1-015

- Page: 292
- English source excerpt: `The cuModuleGetLoadingMode API in the CUDA driver API can be used to determine if lazy loading is enabled.`
- Chinese excerpt: `CUDA 驱动程序 API 中的 cuModuleGetLoadingMode API 可用于判断 Lazy Loading 是否已启用。`
- Issue: `CUDA Driver API` is a proper API name and has been unnecessarily rendered in Chinese.
- Suggested correction: `CUDA Driver API 中的 cuModuleGetLoadingMode API 可用于判断 Lazy Loading 是否已启用。`

### PR1-016

- Page: 317
- English source excerpt: `this is not possible with the cooperative groups API`
- Chinese excerpt: `请注意，cooperative groups API 无法做到这一点`
- Issue: The named extension is left in lowercase rather than using the policy's exact `Cooperative Groups` form. This is inconsistent with the capitalized form used elsewhere.
- Suggested correction: `请注意，Cooperative Groups API 无法做到这一点`.

### PR1-017

- Page: 326
- English source excerpt: `For more information, refer to [Driver Entry Point Access](...)`
- Chinese excerpt: `更多信息请参见驱动程序入口点访问。`
- Issue: The cross-reference target is an official CUDA feature/section name, but the link label is translated into Chinese. This is inconsistent with `Driver Entry Point Access APIs` retained in the section introduction and makes the feature name harder to recognize.
- Suggested correction: Retain the proper name in the link text, for example `更多信息请参见 Driver Entry Point Access。`

### PR1-018

- Page: 329
- English source excerpt: `Previous sections have described how to create a tensor map on the host using the CUDA driver API.` and `processing a batch of tensors of various sizes in a single kernel launch`
- Chinese excerpt: `前面的各节介绍了如何使用 CUDA 驱动程序 API 在主机上创建 tensor map。` and `例如在单次 kernel launch 中处理一批大小各异的 tensor 时`
- Issue: The canonical `CUDA Driver API` name is over-translated, and the ordinary phrase `kernel launch` is left in English in running prose.
- Suggested correction: `...使用 CUDA Driver API 在主机上创建 tensor map。` and `...在单次 kernel 启动中处理一批大小各异的 tensor 时`.

### PR1-019

- Page: 370
- English source excerpt: `**CUDA driver API.** The logical endpoint APIs are part of the low-level [CUDA Driver API](...).`
- Chinese excerpt: `CUDA 驱动程序 API。 Logical endpoint API 属于底层 CUDA Driver API。`
- Issue: The first bullet is rendered as `CUDA 驱动程序 API`, immediately followed by the exact `CUDA Driver API` in the same sentence. The canonical API name is over-translated and internally inconsistent.
- Suggested correction: `CUDA Driver API。Logical endpoint API 属于底层 CUDA Driver API。`

### PR1-020

- Page: 398
- English source excerpt: `...use CUDA Device Runtime to achieve dynamic parallelism. Dynamic parallelism can also be performed from PTX. For ... implementers who ... plan to support *Dynamic Parallelism*...`
- Chinese excerpt: `前面各节讨论了如何使用 CUDA Device Runtime 实现动态并行。也可以从 PTX 实现动态并行。...并计划在其语言中支持 *Dynamic Parallelism* 的编程语言和编译器实现者`
- Issue: `Dynamic Parallelism` is explicitly a retained feature name in the terminology policy. The translation invents `动态并行` twice and then switches back to the English name in the same paragraph.
- Suggested correction: Retain `Dynamic Parallelism` throughout, for example `...使用 CUDA Device Runtime 实现 Dynamic Parallelism。也可以通过 PTX 实现 Dynamic Parallelism。`

### PR1-021

- Page: 423
- English source excerpt: `# 4.23. Driver Entry Point Access`, `## 4.23.2. Driver Function Typedefs`, and repeated `CUDA driver API` / `CUDA Driver API`.
- Chinese excerpt: `4.23. 驱动程序入口点访问`, `4.23.2. 驱动程序函数 Typedef`, and repeated `CUDA 驱动程序 API`; Table 30 is `表 30 CUDA 驱动程序 API 的 Typedef 头文件`.
- Issue: The feature/section name `Driver Entry Point Access` is over-translated, despite `Driver Entry Point Access APIs` being retained in the first paragraph. The canonical `CUDA Driver API` is likewise repeatedly translated into `CUDA 驱动程序 API`, creating inconsistency on the same page.
- Suggested correction: Keep `Driver Entry Point Access` as the section name and retain `CUDA Driver API` wherever it names the API; translate only surrounding descriptions such as `驱动程序函数` when generic.

### PR1-022

- Page: 425
- English source excerpt: `Some CUDA driver APIs can be configured to have default stream or per-thread default stream semantics.` and `installing the latest CUDA Toolkit`
- Chinese excerpt: `某些 CUDA 驱动程序 API 可以配置为具有默认 stream或每线程默认 stream语义。` and `始终建议安装最新的 CUDA 工具包以访问新的 CUDA 驱动程序功能`
- Issue: The canonical `CUDA Driver API` and product name `CUDA Toolkit` are over-translated. The repeated rendered text also lacks normal spacing around `stream` (`stream或`, `stream语义`), adding to the awkwardness.
- Suggested correction: Retain `CUDA Driver API` and `CUDA Toolkit`, translating surrounding wording, and space Latin terms cleanly, for example `某些 CUDA Driver API 可以配置为具有默认 stream 或每线程默认 stream 语义。` and `始终建议安装最新的 CUDA Toolkit...`.

### PR1-023

- Page: 426
- English source excerpt: `Unless specified otherwise, the CUDA runtime API cudaGetDriverEntryPointByVersion will have similar guidelines...`
- Chinese excerpt: `除非另有说明，CUDA 运行时 API cudaGetDriverEntryPointByVersion 将遵循...`
- Issue: `CUDA Runtime API` is an official API name and should not be partially translated into `CUDA 运行时 API`.
- Suggested correction: `除非另有说明，CUDA Runtime API cudaGetDriverEntryPointByVersion 将遵循...`

### PR1-024

- Page: 469
- English source excerpt: `The placeholder type for an extended host-device lambda invokes the original lambda's operator() with an indirect function call.`
- Chinese excerpt: `扩展主机-设备 lambda 的占位符类型通过间接函数调用调用原始 lambda 的 operator()。`
- Issue: The adjacent `调用调用` is an awkward noun/verb collision. The meaning is recoverable, but the sentence is not polished Simplified Chinese.
- Suggested correction: `...的占位符类型通过间接函数调用，调用原始 lambda 的 operator()。` or `...以间接函数调用的方式执行原始 lambda 的 operator()。`

### PR1-025

- Page: 509
- English source excerpt: `The functions are subject to the [Warp __sync Intrinsic Constraints](...).`
- Chinese excerpt: `这些函数受 Warp __sync 内建函数约束约束。`
- Issue: The translated section label ends in `约束` and is immediately followed by the verb-object completion `约束`, producing the duplicated `约束约束`.
- Suggested correction: Rephrase grammatically while retaining the section name, for example `这些函数须遵守 Warp __sync 内建函数的约束。`

### PR1-026

- Page: 525
- English source excerpt: `The functions are subject to the [Warp __sync Intrinsic Constraints](...).`
- Chinese excerpt: `这些函数受 Warp __sync 内建函数约束约束。`
- Issue: The same translated cross-reference creates the malformed repetition `约束约束` on this page.
- Suggested correction: `这些函数须遵守 Warp __sync 内建函数的约束。`

### PR1-027

- Page: 528
- English source excerpt: `The functions are subject to the [Warp __sync Intrinsic Constraints](...).`
- Chinese excerpt: `这些函数受 Warp __sync 内建函数约束约束。`
- Issue: The same malformed `约束约束` repetition appears before the valid warp-shuffle example, lowering readability of the translated prose.
- Suggested correction: `这些函数须遵守 Warp __sync 内建函数的约束。`

### PR1-028

- Page: 606
- English source excerpt: `it is necessary to use, instead of the <<<...>>> execution configuration syntax, the cudaLaunchCooperativeKernel CUDA runtime launch API or the CUDA driver equivalent.`
- Chinese excerpt: `必须使用 cudaLaunchCooperativeKernel CUDA 运行时启动 API 或 CUDA driver equivalent，而不是 <<<...>>> 执行配置语法。`
- Issue: This sentence both over-translates the CUDA Runtime launch API description into an awkward hybrid `CUDA 运行时启动 API` and leaves the ordinary English phrase `CUDA driver equivalent` untranslated. The result is difficult to read and inconsistent with the exact API naming policy.
- Suggested correction: `必须使用 cudaLaunchCooperativeKernel 这一 CUDA Runtime 启动 API，或使用等效的 CUDA Driver API，而不是 <<<...>>> 执行配置语法。`

### PR1-029

- Page: 609
- English source excerpt: `those CUDA runtime APIs which reference symbols (e.g., cudaMemcpyToSymbol() or cudaGetSymbolAddress()) are unnecessary`
- Chinese excerpt: `那些引用符号的 CUDA 运行时 API（例如 cudaMemcpyToSymbol() 或 cudaGetSymbolAddress()）并无必要`
- Issue: The official API family name `CUDA Runtime API` is over-translated to `CUDA 运行时 API`, even though the same page retains `CUDA Runtime API` later.
- Suggested correction: `那些引用符号的 CUDA Runtime API（例如 cudaMemcpyToSymbol() 或 cudaGetSymbolAddress()）并无必要`.
