# Reviewer R5 页面级翻译评审发现

## 范围与方法

- 评审范围：`tmp/cuda_pdf/page_review/assignments/reviewer-5.csv` 中 R5 的全部 413 页，以及这些页面映射到的 `tmp/cuda_pdf/jobs/orig/` 英文源和 `tmp/cuda_pdf/page_review/pages/` 成稿页面文本；对版式或疑点页面抽查了 `tmp/cuda_pdf/page_review/images/` 成稿图。
- 评审只判断翻译质量：漏译、错译、中文不通顺、自然语言未译、专有术语被不必要地过度翻译等；不判断 CUDA 技术主张是否正确。
- 评审中排除了原文代码块、行内代码、源文件自带的英文误写/重复，以及原文本即要求原样保留的技术标记。未读取其他评审人的页面级输出，也未修改任何译文、Markdown 或 PDF。
- 结论：404 页 PASS，9 页 FAIL；对应以下 6 条发现。

## 发现

### PR5-001 [major] `Programmatic Dependent Launch` 被反复过度翻译为“编程式依赖启动”

- 页面：255、256、261（job 032）
- 英文源：`programmatic dependent launch`（链接文本）；术语规范也明确把 `Programmable Dependent Launch` 列为应保留英文的功能名。
- 成稿译文：`编程式依赖启动`（页面 255 正文；页面 256 正文及表 14；页面 261 正文）。
- 问题：这是 CUDA 功能名，不是应当意译的普通描述；同一文档页面 169、253、395 等均保留英文功能名，当前译法既违反术语政策，也造成全文不一致，并且属于用户重点要求避免的专有名词过度翻译。
- 建议：改回英文功能名 `Programmatic Dependent Launch`（正文中可保留源文小写形式 `programmatic dependent launch`），只翻译其前后的普通语法成分。

### PR5-002 [minor] 参数缓冲区对齐规则的中文修饰关系拗口，且“第 nth 个字节”不自然

- 页面：399（job 053，4.21.6.2 参数缓冲区布局）
- 英文源：`each parameter must be placed at the *n*<sup>th</sup> byte in the parameter buffer, where *n* is the smallest multiple of the parameter size that is greater than the offset of the last byte taken by the preceding parameter.`
- 成稿译文：`每个参数必须放在参数缓冲区中的第 *n*<sup>th</sup> 个字节处，其中 *n* 是大于前一参数所占最后一个字节偏移量的参数大小最小倍数。`
- 问题：后半句把 `smallest multiple of the parameter size` 硬连成“参数大小最小倍数”，多个“的”使修饰关系难以解析；“第 nth 个字节”也残留英文序数后缀，不符合自然中文。
- 建议：改为“每个参数都必须放在参数缓冲区中的第 n 个字节处，其中 n 是参数大小的最小倍数，且大于前一参数最后一个字节的偏移量。”若需保留上标数学排版，也应让可见文字读作“第 n 个字节”。

### PR5-003 [minor] 页面 469 出现“调用调用”重复动词

- 页面：469（job 062，5.3.8.5 主机-设备 lambda 优化说明）
- 英文源：`The placeholder type for an extended host-device lambda invokes the original lambda’s operator() with an indirect function call.`
- 成稿译文：`扩展主机-设备 lambda 的占位符类型通过间接函数调用调用原始 lambda 的 operator()。`
- 问题：连续两个“调用”属于明显的译文重复和中文病句，影响阅读。
- 建议：改为“扩展主机-设备 lambda 的占位符类型通过间接函数调用原始 lambda 的 `operator()`。”或“扩展主机-设备 lambda 的占位符类型会间接调用原始 lambda 的 `operator()`。”

### PR5-004 [minor] `Atomic Functions` 作为普通链接文字和说明标签仍保留英文

- 页面：476（job 063，5.3.10.4.3 volatile 限定变量）
- 英文源：链接文字 `Atomic Functions`，以及粗体说明 `Atomic Functions (atomicAdd and atomicExch)`。
- 成稿译文：`cuda::atomic_ref、cuda::atomic 或 Atomic Functions`；以及 `Atomic Functions（atomicAdd 和 atomicExch）`。
- 问题：`Atomic Functions` 在本指南中指普通功能类别“原子函数”，同页对应章节及页面 430 的同一表格链接均已译为“原子函数”；此处保留英文使正文中英混杂、术语不一致，属于本可翻译的自然语言标签未译。
- 建议：两处分别改为“原子函数”和“原子函数（`atomicAdd` 和 `atomicExch`）”，保留链接目标和 API 标识符不变。

### PR5-005 [minor] 内存栅栏语义被逐字译成“观察为发生在……之前”，中文明显生硬

- 页面：511（job 066，5.4.4.3 内存栅栏函数）
- 英文源：`All writes to all memory made by the calling thread before the call to ... are observed by ... as occurring before all writes ... after the call ...`
- 成稿译文：`……都会把调用线程在调用……之前对所有内存进行的所有写入，观察为发生在调用线程在调用……之后对所有内存进行的所有写入之前。`
- 问题：这是逐字映射英文 `observe ... as occurring before` 的翻译腔，页面 511 的系统级栅栏两段均采用该结构。“把写入观察为发生”不符合中文技术写作习惯；长定语也显著增加阅读负担。
- 建议：按中文语义重组，例如“所有相关线程都会观察到：调用……之前的所有内存写入，都发生在调用……之后的所有内存写入之前。”或保留原主语时改为“……看到的顺序是：调用……之前的写入先于调用……之后的写入。”

### PR5-006 [minor] 页面 525、526 出现“内建函数约束约束”重复词

- 页面：525、526（job 067，5.4.6.2–5.4.6.4）
- 英文源：`The functions are subject to the [Warp __sync Intrinsic Constraints](#...) .`
- 成稿译文：`这些函数受 Warp __sync 内建函数约束约束。`（页面 525 一次；页面 526 两次）
- 问题：链接文字以“约束”结尾，后面又接谓语“约束”，成稿中直接显示为“约束约束”，是明显的重复词和中文病句。
- 建议：调整句式或链接文字，例如“这些函数须遵守 [Warp `__sync` 内建函数约束](...)。”或“这些函数受 [Warp `__sync` 内建函数的约束](...)。”避免同一名词连续出现两次。

## 未计入翻译缺陷的原文保护项

评审过程中还核对了若干表面可疑项，确认它们来自英文源本身或受保护标记，不应归责于译文，例如：源文中的大小写混用 `cuPy`、页面 606 的行内代码 `` `CUDA driver equivalent` ``、页面 611 源文自身重复的两个 `` `cudaStreamTailLaunch` ``、页面 595/597 行内代码整段保留的 `shfl, ... , and ...`，以及页面 598 源文自带的转义反引号。上述内容按规范应原样保留，因此相关页面不判 FAIL。
