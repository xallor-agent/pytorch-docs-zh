# R2 逐页翻译质量评审发现

## 范围与口径

- 评审人：R2。
- 分配表：`tmp/cuda_pdf/page_review/assignments/reviewer-2.csv`，共 425 页；逐页给出且仅给出一个结论。
- 核查材料：`tmp/cuda_pdf/page_review/pages/page-PPP.txt`、分配页对应的 `tmp/cuda_pdf/jobs/orig/` 原文及 `natural_english/job-NNN.txt`。对文本提取中出现断行、上标、粗体标记或其他歧义的关键页面，另核对 `tmp/cuda_pdf/page_review/images/page-PPP.png`。前置页 1–18 按最终页文本和图像核查。
- 仅评审翻译质量：漏译、误译、生硬或不自然的汉语、自然语言未译，以及 CUDA/产品专名被过度翻译。不评价 CUDA 技术内容是否正确；受保护的代码、注释、标识符、公式、链接目标及原文本已有的笔误不作为翻译缺陷。
- 未读取其他评审人的 page-review 输出，未修改译文、Markdown 或 PDF。

覆盖的任务 ID：001、002、003、004、005、006、007、010、011、012、013、014、015、016、017、018、019、020、021、022、023、024、025、026、027、028、034、035、036、037、038、039、040、041、042、043、044、045、046、047、048、049、053、054、055、056、057、058、059、060、065、066、067、068、069、070、071、072、073、074、075、076、077、078、079、080，另有分配给 R2 的 12 个前置页。

## 结论概览

- PASS：400 页。
- FAIL：25 页：9、36、52、127、135、136、137、142、167、173、282、290、365、399、413、418、430、433、443、509、525、526、528、537、611。
- 共 20 个发现 ID，均为 minor。主要问题是个别重复词、未译的普通标题或链接文字、少量翻译腔，以及未统一的本土化表达。未发现大段漏译或改变核心技术含义的错译。

## 发现

### PR2-001 [minor] 重复的 API

- 页面：52
- 类别：冗余／生硬汉语
- 原文：`...perform hardware-supported synchronization using the cooperative groups API cluster.sync().`
- 译文：`...使用 Cooperative Groups API API cluster.sync() 执行硬件支持的同步。`
- 说明：链接文字和后面的普通名词都译成了 `API`，形成明显的 `API API` 重复，中文句子读起来不自然。
- 建议：改为 `使用 Cooperative Groups 的 API cluster.sync()` 或 `使用 Cooperative Groups API 中的 cluster.sync()`。

### PR2-002 [minor] 普通章节链接文字未译

- 页面：36
- 类别：未译自然语言／链接文字
- 原文：`...the use for which is described in PTX Compatibility.`
- 译文：`...其用途在 PTX Compatibility 中描述。`
- 说明：`PTX` 是应保留的缩写，但 `Compatibility` 是普通章节名的一部分；同一章节的标题及目录均已译为“PTX 兼容性”。正文链接仍保留整段英文，翻译不一致。
- 建议：链接文字译为 `PTX 兼容性`。

### PR2-003 [minor] 普通小节标题未译

- 页面：9、290
- 类别：未译自然语言／标题
- 原文：`4.8.5.2.2. Graph Construction`
- 译文：目录页和正文页均作 `4.8.5.2.2. Graph Construction`。
- 说明：`Graph` 可因产品术语保留，但这里是描述“图的构建”的普通小节标题，不是产品名或 API 名；它与同节已译的“图创建”“图执行”“图更新”等标题也不一致。
- 建议：译为 `图构建`，即 `4.8.5.2.2. 图构建`。

### PR2-004 [minor] “kernel 的 kernel 配置”重复

- 页面：135
- 类别：生硬汉语／重复
- 原文：`...the Kernel Configuration of a kernel had only four programmable parameters...`
- 译文：`kernel 的 kernel 配置 只有四个可编程参数`
- 说明：句首已经用 `kernel 的` 限定，随后又将该修饰语译成 `kernel 配置`，形成“kernel 的 kernel 配置”的重复表达。`kernel` 应保留，但无须在同一短语中出现两次。
- 建议：改为 `kernel 的配置只有四个可编程参数`，或直接作 `kernel 配置只有四个可编程参数`。

### PR2-005 [minor] 普通词语 launch 未随中文句子翻译

- 页面：135、136、137
- 类别：中英混杂／未译自然语言
- 原文示例：`provided with a kernel launch`、`other parameters for the kernel launch`、`configured on a per-launch basis`、`the triple chevron launch`、`during kernel launch`。
- 译文示例：`kernel launch 提供的额外属性`、`kernel launch 的其他参数`、`按每次 launch 配置`、`三尖括号 launch`、`在 kernel launch 期间`。
- 说明：`kernel` 按术语规范保留英文，但 `launch` 在上述位置都是普通的“启动”动作，不是产品名、API 名或指令名；同页及全书多数位置已自然使用“kernel 启动”，这里混用显得未完成本地化。
- 建议：统一改为 `kernel 启动`、`每次启动`、`三尖括号启动`、`在 kernel 启动期间`。`Programmatic Dependent Launch and Synchronization` 等正式功能名仍应保持原文。

### PR2-006 [minor] “CUDA 事件（CUDA 事件）”同词重复

- 页面：137
- 类别：生硬汉语／重复
- 原文：`A similar synchronization effect can also be achieved with CUDA events (CUDA Events)...`
- 译文：`使用 CUDA 事件（CUDA 事件）也可以实现类似的同步效果...`
- 说明：英文以大小写和链接样式区分普通复数与章节名；中文不加区分地直译后，括号内外成为完全相同的词，读者无法获得额外信息。
- 建议：直接写 `使用 CUDA 事件也可以实现类似的同步效果`，或把引用明确为 `（参见“CUDA 事件”一节）`。

### PR2-007 [minor] 否定层次绕口，语义指向不清

- 页面：127
- 类别：生硬汉语／表达准确性
- 原文：`Prior to all CUDA applications using a unified virtual address space, additional APIs were needed...`
- 译文：`在并非所有 CUDA 应用程序都使用 Unified Virtual Address Space 之前，需要额外的 API 才能启用内存映射...`
- 说明：“在并非所有……都使用之前”叠加了“并非”“所有”“之前”三层限定，读者需反复解析其时间与否定范围；这不是自然的中文表达。
- 建议：改为 `在所有 CUDA 应用程序都使用统一虚拟地址空间之前，需要额外的 API 才能启用内存映射`，或 `在 CUDA 应用程序尚未普遍使用统一虚拟地址空间之前……`。

### PR2-008 [minor] 普通术语 zero-copy 过度保留英文

- 页面：127
- 类别：专名保留过度／术语一致性
- 原文：`Mapped memory has also been referred to as zero-copy memory...`
- 译文：`映射内存也被称为 zero-copy 内存。`
- 说明：`zero-copy` 不是需要保留英文的 CUDA 产品名或 API 名称，已有成熟且本书他处已采用的译法“零拷贝”（如第 354 页“零拷贝传输”）。此处单独夹用英文破坏术语一致性。
- 建议：译为 `零拷贝内存`。

### PR2-009 [minor] “设备支持计算能力 7.5 或更高”搭配生硬

- 页面：173
- 类别：生硬汉语
- 原文：`...a device supporting compute capability 7.5 or higher...`
- 译文：`...设备支持计算能力 7.5 或更高，且已安装版本为 535+...`
- 说明：“设备支持计算能力 7.5 或更高”把数值范围直接接在“支持”后，中文搭配不自然。前文“Linux HMM 要求……”的主语也很长，更需理清定语。
- 建议：改为 `...以及计算能力为 7.5 或更高的设备，并已安装版本为 535+...`。

### PR2-010 [minor] 参数偏移条件的定语层层套叠

- 页面：399
- 类别：生硬汉语
- 原文：`...each parameter must be placed at the nth byte in the parameter buffer, where n is the smallest multiple of the parameter size that is greater than the offset of the last byte taken by the preceding parameter.`
- 译文：`...每个参数必须放在参数缓冲区中的第 nth 个字节处，其中 n 是大于前一参数所占最后一个字节偏移量的参数大小最小倍数。`
- 说明：“大于……偏移量的参数大小最小倍数”把“最小倍数”的修饰关系堆在一起，初次阅读很难确定“大于”究竟修饰什么；序数也保留为英文 `th` 上标，而非中文表达“第 n 个字节”。这是直接按英文词序搬运造成的晦涩句子。
- 建议：改为 `每个参数必须放在参数缓冲区中的第 n 个字节处，其中 n 是参数大小的最小倍数，且大于前一参数所占最后一个字节的偏移量。`

### PR2-011 [minor] 普通操作名词 signal、wait 未译

- 页面：413、418
- 类别：未译自然语言／中英混杂
- 原文示例：`The corresponding wait that waits on this signal must be issued...`；`the signal must be issued before this wait can be issued.`
- 译文示例：`等待此信号的相应 wait 必须在 Vulkan 中发出`；`signal 必须在该 wait 发出之前发出`。
- 说明：这两页把作为普通同步操作的 `signal`、`wait` 名词多次原样夹入汉语句子。前文已把动词自然译为“发信号”“等待”，这里却突然不译，造成同一句内术语层级混乱。
- 建议：分别改为 `对应的等待操作`、`信号操作`，或直接写成“必须先发出信号，之后才能发出等待操作”。

### PR2-012 [minor] “约束约束”重复

- 页面：509、525、526、528
- 类别：重复词／病句
- 原文：`The functions are subject to the Warp __sync Intrinsic Constraints.`
- 译文：`这些函数受 Warp __sync 内建函数约束约束。`
- 说明：章节标题已译为“Warp __sync 内建函数约束”，再套入“受……约束”后末尾出现连续两个“约束”。第 526 页同一页出现两次。这是明确的文字重复错误。
- 建议：改为 `这些函数须遵守 Warp __sync 内建函数的约束。` 或 `这些函数受 Warp __sync 内建函数相关限制约束。`

### PR2-013 [minor] 表格中的同名括注重复

- 页面：430、433
- 类别：生硬汉语／冗余重复
- 原文示例：`Warp reduce functions (Warp Reduce Functions)`；`Thread Block Cluster (Thread Block Clusters)`。
- 译文：`Warp 归约函数（Warp 归约函数）`；`Thread Block Cluster（Thread Block Cluster）`。
- 说明：英文靠大小写和链接样式区分“功能描述”与“指向小节的链接标题”；全部译成中文后括号内外字面完全相同，显得机械重复。
- 建议：保留链接但明确引用关系，例如 `Warp 归约函数（参见“Warp 归约函数”一节）`、`Thread Block Cluster（参见同名章节）`；或在不破坏链接的前提下用“请参阅”连接。

### PR2-014 [minor] 已存在中文标题的链接仍保留英文

- 页面：365
- 类别：未译自然语言／链接文字
- 原文：`See the Virtual Aliasing Support section...`
- 译文：`请参见 Virtual Aliasing Support 一节。`
- 说明：`Virtual Aliasing Support` 是普通功能说明性标题，且目录已将其译为“虚拟别名支持”。正文保留整段英文，与目录和行文语言不一致。
- 建议：链接文字译为 `虚拟别名支持`，即 `请参见“虚拟别名支持”一节`。

### PR2-015 [minor] “子 kernels 已何时完成”语法不通

- 页面：611
- 类别：生硬汉语／误译
- 原文：`...when the application needs to know that stream-launched child kernels have completed.`
- 译文：`...当应用程序需要知道启动到 stream 中的子 kernels 已何时完成时...`
- 说明：“知道……已何时完成”把 `that` 的完成事实误写成带 `when` 的时间疑问，且“已何时”不符合汉语语序；整句读起来不成立。
- 建议：改为 `当应用程序需要确认启动到该 stream 中的子 kernel 已经完成时`，或简洁地写 `需要知道子 kernel 何时完成时`。

### PR2-016 [minor] “重定向通过”介词搭配不当

- 页面：167
- 类别：生硬汉语
- 原文：`The PCI ACS feature redirects all PCI point-to-point traffic through the CPU root complex...`
- 译文：`PCI ACS 功能会将所有 PCI 点对点流量重定向通过 CPU root complex...`
- 说明：中文“重定向通过某处”缺少“经由”或“到”，是逐词照搬 `redirects ... through ...`。
- 建议：改为 `将所有 PCI 点对点流量经由 CPU root complex 重定向`。

### PR2-017 [minor] “从……函数中的调用受支持”语序不当

- 页面：537
- 类别：生硬汉语／翻译腔
- 原文：`Calling __trap() from __tile__ functions is supported since CUDA 13.5.`
- 译文：`从 CUDA 13.5 开始，__trap() 从 __tile__ 函数中的调用受支持。`
- 说明：前半句 `__trap() 从 __tile__ 函数中的调用` 的主谓结构断裂，“受支持”被动句也较生硬。应让“支持”直接支配“调用”。
- 建议：改为 `从 CUDA 13.5 开始，支持从 __tile__ 函数中调用 __trap()。`

### PR2-018 [minor] “这同一个”翻译腔

- 页面：142
- 类别：生硬汉语
- 原文：`This is the same cudaMemLocation structure that can be used to give prefetching hints...`
- 译文：`这同一个 cudaMemLocation 结构也可用于在使用 cudaMemPrefetchAsync() 时向运行时提供预取提示。`
- 说明：“这同一个”是英文 `this same` 的生硬对应，常用中文会以“这个……结构同样可……”或“同一个……结构也……”表达。
- 建议：改为 `这个 cudaMemLocation 结构同样可用于...`。

### PR2-019 [minor] “视觉化位掩码”搭配生硬

- 页面：282
- 类别：生硬汉语
- 原文：`The former provides a visual bitmask of provisioned resources.`
- 译文：`前者以视觉化位掩码展示已配置的资源。`
- 说明：“视觉化”用在此处不如“可视化”自然，且“以视觉化位掩码展示”堆叠了名词和介词；原文只是说以前者提供已配置资源的可视化位掩码。
- 建议：改为 `前者以可视化的位掩码形式展示已配置的资源`，或 `前者提供已配置资源的可视化位掩码`。

### PR2-020 [minor] “恢复 eager 的整模块最终化”搭配生硬

- 页面：443
- 类别：生硬汉语／中英混杂
- 原文：`...disables Lazy Function Finalization (LFF) and restores eager, whole-module finalization.`
- 译文：`该环境变量禁用 Lazy Function Finalization（LFF），并恢复 eager 的整模块最终化。`
- 说明：`eager` 可作为专门术语保留英文，但“恢复 eager 的整模块最终化”中加“的”后语意关系别扭，像把英文形容词硬插入中文。下一条又写“Eager 最终化”，也不一致。
- 建议：保留术语并显式说明模式，如 `恢复 eager 模式下的整模块最终化`；同一节内统一写法。

