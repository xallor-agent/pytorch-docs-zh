# Page Review R6 Findings

## Scope and Method

- Reviewer: R6
- Assigned rows: 425 unique pages from `tmp/cuda_pdf/page_review/assignments/reviewer-6.csv`.
- Review basis: `tmp/cuda_pdf/page_review/pages/page-PPP.txt`, rendered page images where needed, and the corresponding English source in `tmp/cuda_pdf/jobs/orig/` plus `page_review/natural_english/`.
- Scope: translation accuracy, omissions, untranslated natural prose, awkward Chinese, and unnecessary over-translation of CUDA terms. CUDA technical correctness was not judged.
- Page numbers below and in `reviewer-6.csv` are the PDF page indexes used by the assignment and `page-PPP` files, not the one-behind printed footer.
- Result: 350 PASS, 75 FAIL. Every failed page has at least one finding ID below.

## Findings

### PR6-001 [major] `managed memory` over-translated as “托管内存”

- Pages: 6, 7, 120, 121, 123, 142, 167, 436, 496, 614.
- Source example (page 121): “Unified memory is a CUDA memory feature which allows memory allocations called **managed memory** to be accessed from code running on either the CPU or the GPU.”
- Translation example (page 121): “Unified Memory 是一项 CUDA 内存功能，它允许运行在 CPU 或 GPU 上的代码访问称为**托管内存**的内存分配。”
- Additional examples: page 436 “All devices used in the process that support **managed memory**” → “支持**托管内存**的所有设备”; page 496 “dynamically allocated **managed memory**” → “动态分配的**托管内存**”; page 614 “an object in **managed memory**” → “**托管内存**中的对象”; pages 6–7 carry the same wording into the TOC.
- Problem: `managed memory` is a CUDA-specific memory category and is treated as a protected term in this project. Coining “托管内存” is an unnecessary Chinese renaming, and it is inconsistent with source-facing terminology such as `Unified Memory`.
- Suggestion: Keep `managed memory` in English everywhere, including TOC entries and explanatory prose, for example “访问称为 managed memory 的内存分配” and “支持 managed memory 的所有设备”.

### PR6-002 [major] `Compute Capability` over-translated as “计算能力”

- Pages: 2, 13, 52, 68, 84, 108, 135, 144, 145, 146, 150, 155, 156, 169, 171, 247, 252, 253, 255, 257, 258, 273, 275, 303, 319, 320, 337, 350, 351, 397, 428, 429, 431, 432, 433, 434, 439, 440, 500, 505, 518, 523, 526, 545, 547, 548, 572, 576, 594, 595, 596, 598, 600, 607, 608.
- Source examples: page 52 “From **compute capability** 9.0 onward”; page 144 “Section **Compute Capabilities** provides the specifics for devices of different compute capabilities”; page 428 heading “5.1. **Compute Capability**” and “Retrieving the **Compute Capability** of a GPU”.
- Translation examples: page 52 “从**计算能力** 9.0 起”; page 144 “**计算能力**一节给出了不同**计算能力**设备……”; page 428 “5.1. **计算能力**” and “获取 GPU **计算能力**”.
- Problem: `Compute Capability` is a CUDA hardware-specification term of art. Replacing it with the generic Chinese phrase “计算能力” loses the named-term status and produces inconsistent treatment across headings, table headers, and prose. The same issue was already identified for this term in the prior job-level review.
- Suggestion: Preserve `Compute Capability` consistently, including TOC/section headings, tables, and references, for example “从 Compute Capability 9.0 起” and “获取 GPU 的 Compute Capability”.
- Note: The two other assigned pages containing “计算能力”, pages 119 and 140, are not failed for this term: page 119 translates lowercase generic “compute-capabilities”, and page 140 translates “available compute power”, not the CUDA specification name.

### PR6-003 [major] `Unified Memory` over-translated as “统一内存”

- Pages: 164, 288.
- Source examples: page 164 “**Unified memory** addressing for all processors in the system”; page 288 “Allocations created through other mechanisms, for example `cudaMalloc` or **unified memory**, can not be localized”.
- Translation examples: page 164 “对系统中所有处理器的**统一内存**寻址”; page 288 “通过其他机制（例如 `cudaMalloc` 或**统一内存**）创建的分配无法本地化”.
- Problem: `Unified Memory` is explicitly listed as an exact English CUDA feature name to retain. These two passages inconsistently rename it to “统一内存”, while other pages correctly retain `Unified Memory`.
- Suggestion: Use `Unified Memory` in both passages, for example “系统中所有处理器的 Unified Memory 寻址” and “例如 `cudaMalloc` 或 Unified Memory”.

### PR6-004 [minor] Duplicated API label

- Page: 52.
- Source: “perform hardware-supported synchronization using the [cooperative groups](...) API `cluster.sync()`”.
- Translation: “使用 Cooperative Groups **API API** `cluster.sync()` 执行硬件支持的同步”.
- Problem: The API label is duplicated, visibly breaking the sentence.
- Suggestion: Remove one `API`, for example “使用 Cooperative Groups API `cluster.sync()` 执行硬件支持的同步”.

### PR6-005 [major] Ordinary meaning of `launch` left untranslated in prose

- Pages: 135, 139.
- Source examples: page 135 “additional attributes and hints provided with a **kernel launch**” and “configured on a **per-launch** basis”; page 139 “any other commands within the same stream as the **launch** being checked”.
- Translation examples: page 135 “从 **kernel launch** 提供的额外属性和提示中受益”, “按每次 **launch** 配置”; page 139 “与正在检查的 **launch** 位于同一 stream 中的任何其他命令”.
- Problem: `kernel` and `stream` may remain English, but `launch` here is ordinary action prose and should be translated as “启动”. The same pages already use “启动” elsewhere, so this is also internally inconsistent and leaves English syntax embedded in Chinese.
- Suggestion: Use natural Chinese such as “kernel 启动提供的额外属性和提示”, “按每次启动进行配置”, and “与正在检查的启动位于同一 stream 中的任何其他命令”.

### PR6-006 [minor] Redundant wording caused by duplicated terms

- Pages: 135, 138.
- Page 135 source: “[Kernel Configuration](...) of a kernel had only four programmable parameters”.
- Page 135 translation: “**kernel 的 kernel 配置**只有四个可编程参数”.
- Page 138 source: “A similar synchronization effect can also be achieved with CUDA events ([CUDA Events](...))”.
- Page 138 translation: “使用 **CUDA 事件（CUDA 事件）**也可以实现类似的同步效果”.
- Problem: Repeating the kernel name in “kernel 的 kernel 配置” is redundant, and rendering the source link label immediately after the already translated “CUDA 事件” creates a duplicate parenthetical.
- Suggestion: Rewrite page 135 as “kernel 的配置只有四个可编程参数” or “Kernel Configuration 仅有四个可编程参数”. On page 138, use “使用 CUDA 事件也可以实现类似的同步效果” while preserving the link target, or retain the linked English label as “CUDA Events” without repeating the Chinese term.

### PR6-007 [major] Untranslated plural `launches` and mixed English grammar in CUDA Graph launch descriptions

- Pages: 229, 231, 232, 234.
- Source examples: page 229 “multiple levels of child-environments from **fire and forget launches**”; page 231 “Like **fire-and-forget launches**, a graph can have multiple graphs enqueued for tail launch”; page 232 “**Tail launches** enqueued by a given graph …”; page 234 “Since **sibling launches** are not launched … they will not gate **tail launches** enqueued by the launching graph”.
- Translation examples: page 229 “图环境可以包含来自 **fire and forget launches** 的多层子环境”; page 232 “给定图入队的 **tail launches** 会按入队顺序逐个执行” and “255 个待处理的 **tail launches**”; page 234 “由于 **sibling launches** 不会启动……它们不会阻塞由该图入队的 **tail launches**”.
- Problem: `launch` is not one of the protected nouns whose plural may remain English. Keeping `launches` in these Chinese sentences creates English plural inflection and hybrid syntax; sentences such as “这些新的 tail launches 将按入队顺序执行” remain structurally English rather than Chinese prose.
- Suggestion: Keep the named mode where needed, but translate the plural/action naturally: “fire-and-forget 启动”, “tail launch 启动”, “待处理的 tail launch 启动”, and “sibling launch 不会……也不会阻止该图入队的 tail launch 启动”.

### PR6-008 [minor] Literal and awkward translation of “skew performance measurements”

- Page: 293.
- Source: “Lazy loading may **skew performance measurements** by moving CUDA module initialization into the measured execution window.”
- Translation: “Lazy Loading 可能将 CUDA 模块初始化移入被测执行窗口，从而**扭曲性能测量结果**。”
- Problem: “扭曲测量结果” is a literal collocation that reads unnaturally in technical Chinese; the meaning is that the measurements become biased or distorted.
- Suggestion: Use “导致性能测量结果出现偏差” or “使性能测量结果失真”.

### PR6-009 [minor] Awkward literal “机会式的”

- Page: 524.
- Source: “This function is intended for **opportunistic warp-level programming** and only provides an instantaneous snapshot of the active threads within a warp.”
- Translation: “该函数面向**机会式的 warp 级编程**，只提供调用时 warp 内活动线程的瞬时快照。”
- Problem: “机会式的……编程” is an unnatural coinage in Chinese technical prose and obscures the “best-effort, when available” meaning.
- Suggestion: Rewrite by meaning, for example “该函数面向机会性 warp 级编程：在条件允许时尽力利用当前活动线程，而不作固定保证。”

### PR6-010 [minor] Untranslated English conjunction in a Chinese list

- Page: 595.
- Source: “When compiled with C++11 or later, **`shfl`, `shfl_up`, `shfl_down`, and `shfl_xor`** functions accept any type of object.”
- Translation: “使用 C++11 或更高版本编译时，**`shfl`, `shfl_up`, `shfl_down`, and `shfl_xor`** 函数接受任何类型的对象。”
- Problem: The identifiers should remain unchanged, but the natural-language conjunction `and`, and English list punctuation, should be localized rather than left inside Chinese prose.
- Suggestion: Use Chinese list punctuation: “`shfl`、`shfl_up`、`shfl_down` 和 `shfl_xor` 函数……”.

## Overall Conclusion

The most widespread issue is terminology over-translation: `Compute Capability` is converted systematically to “计算能力”, and `managed memory`/`Unified Memory` are also renamed on several pages. The remaining failures are localized but visible translation defects: duplicated labels, untranslated `launch`/`launches`, awkward literal wording, and one untranslated conjunction. All 425 assigned rows were inspected and recorded in `reviewer-6.csv`.
