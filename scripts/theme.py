"""Offline Chinese theme adjustments for the PyTorch HTML tree.

``localize`` deliberately operates on the document shell only.  The article
node is excluded so generated API text and examples remain byte-for-byte
untouched.  It is safe to call this function more than once.
"""

from __future__ import annotations

import re
from urllib.parse import quote

from lxml import etree, html
from fetch import VERSION
from site_path import base_path, public_path, public_url_path, site_url_path


SITE_URL = "https://pytorch.xallor.com/"


def canonical_url(page):
    return SITE_URL + quote(public_path(page))


def indexable_url(page, data):
    head = html.document_fromstring(data[:data.index(b"</head>")].decode()).find("head")
    url = canonical_url(page)
    if head.xpath('link[@rel="canonical"]/@href') != [url]:
        raise ValueError(f"Invalid Chinese canonical: {page}")
    if head.xpath('link[@hreflang]'):
        raise ValueError(f"Unexpected hreflang without reciprocal links: {page}")
    if not head.xpath('meta[@name="robots" and contains(@content, "noindex")]'):
        return url


def _description(article, title):
    # Prefer the first sentence of Chinese prose, not dates, navigation or formulas.
    for p in article.iter("p"):
        if p.xpath(".//math | .//*[contains(@class, 'math')]"):
            continue
        text = " ".join(p.text_content().split())
        if "|" in text or text.startswith(("作者", "创建日期", "跳至文末", "在 GitHub", "functools.partial(")):
            continue
        first = re.split(r"(?<=[。！？])", text, maxsplit=1)[0]
        if len(first) < 8 or first.endswith(("：", ":")):
            continue
        label = title.split(" — PyTorch")[0]
        if label.startswith("torch.") and not first.startswith(label):
            first = f"{label}：{first}"
        if re.search("[一-龥]", first[:149]):
            return first if len(first) <= 150 else first[:149] + "…"
    return title


def page_metadata(head, page, article=None):
    """Replace upstream discovery tags, leaving non-language alternates intact."""
    for node in head.xpath('title[position()>1] | link[@hreflang] | meta[@name="description" or @name="robots"]'):
        head.remove(node)
    for meta in head.xpath('meta[@name="llm:sitemap"]'):
        sitemap = "cppdocs/sitemap.xml" if page.startswith("cppdocs/") else base_path().lstrip('/') + "sitemap.xml"
        meta.set("content", SITE_URL + sitemap)

    url = canonical_url(page)
    links = head.xpath('link[@rel="canonical"]')
    link = links[0] if links else etree.SubElement(head, "link", rel="canonical")
    for duplicate in links[1:]:
        head.remove(duplicate)
    link.set("href", url)
    tags = []
    if article is None or page.split("/")[-1] == "404.html" or article.xpath('.//meta[@http-equiv="Refresh"]'):
        tags.append(html.Element("meta", name="robots", content="noindex,follow"))
    if article is None:
        description = "按中文关键词或 API 名称搜索 PyTorch 中文教程与文档。"
    elif page == "tutorials/index.html":
        description = "浏览 PyTorch 中文教程，从张量、自动微分和神经网络入门，到模型训练、优化和部署。"
    else:
        description = _description(article, head.findtext("title"))
    tags.append(html.Element("meta", name="description", content=description))
    for tag in tags:
        tag.tail, link.tail = link.tail, "\n"
        link.addnext(tag)
        link = tag


def _select(root, selector):
    """Small selector adapter; keeps lxml's optional cssselect package out."""
    table = {
        "article": ".//article",
        "head": ".//head",
        "head > title": ".//head/title",
        "head meta": ".//head/meta",
        "head script": ".//head/script",
        "script, iframe": ".//script | .//iframe",
        "head link": ".//head/link",
        "form": ".//form",
        "input": ".//input",
        ".version-switcher__button": ".//*[contains(concat(' ', normalize-space(@class), ' '), ' version-switcher__button ')]",
        "#google-search": ".//*[@id='google-search']",
        ".search-toggle-container": ".//*[contains(concat(' ', normalize-space(@class), ' '), ' search-toggle-container ')]",
    }
    if selector.startswith('link[href="'):
        value = selector[len('link[href="'):-2]
        return root.xpath(".//link[@href=$value]", value=value)
    return root.xpath(table[selector]) if selector in table else []


_TEXT = {
    "Install PyTorch": "安装 PyTorch",
    "User Guide": "用户指南",
    "Reference API": "API 参考",
    "Tutorials": "教程",
    "Community": "社区",
    "Contributing": "参与贡献",
    "PyTorch Main Components": "PyTorch 主要组件",
    "Developer Notes": "开发者笔记",
    "Accelerator Integration": "加速器集成",
    "torch.compiler": "torch.compiler",
    "torch.export": "torch.export",
    "Tensor Attributes": "张量属性",
    "Tensor Views": "张量视图",
    "Complex Numbers": "复数",
    "Quantization": "量化",
    "Modules": "模块",
    "Type Info": "类型信息",
    "torch.compiler API reference": "torch.compiler API 参考",
    "Understanding CUDA Memory Usage": "了解 CUDA 内存使用",
    "Distributed Data Parallel": "分布式数据并行",
    "Frequently Asked Questions": "常见问题",
    "Autograd mechanics": "Autograd 机制",
    "Broadcasting semantics": "广播语义",
    "CUDA semantics": "CUDA 语义",
    "Numerical accuracy": "数值精度",
    "Reproducibility": "可复现性",
    "Serialization semantics": "序列化语义",
    "Extending PyTorch": "扩展 PyTorch",
    "PyTorch Governance | Build + CI": "PyTorch 治理｜构建与 CI",
    "PyTorch Contribution Guide": "PyTorch 贡献指南",
    "PyTorch Design Philosophy": "PyTorch 设计理念",
    "PyTorch Governance | Mechanics": "PyTorch 治理｜机制",
    "PyTorch Governance | Maintainer Guide": "PyTorch 治理｜维护者指南",
    "PyTorch Governance | Maintainers": "PyTorch 治理｜维护者",
    "Search": "搜索",
    "Search the docs ...": "搜索文档……",
    "On this page": "本页目录",
    "Site navigation": "站点导航",
    "Version switcher list": "版本列表",
    "Go to": "前往",
    "Choose version": f"版本：{VERSION} 中文",
    "Version warning": "版本提示",
    "Previous": "上一页",
    "Next": "下一页",
    "Table of Contents": "目录",
    "Edit this page": "编辑此页",
    "Show Source": "查看源代码",
}


def _outside_article(doc):
    article = _select(doc, "article")
    article = article[0] if article else None
    from lxml.etree import iterwalk
    walk = iterwalk(doc, events=("start",))
    for _,node in walk:
        if node is article:
            walk.skip_subtree()
        else:
            yield node


_TUTORIAL_TEXT = {
    **_TEXT, "Section Navigation": "本节导航", "Intro": "入门", "Deep...": "深度学习…",
    "Compilers": "编译器", "Domains": "应用领域", "Distributed": "分布式",
    "Deep Dive": "深入学习", "Extension": "扩展", "Ecosystem": "生态系统", "More": "更多",
    "Getting Started with PyTorch": "PyTorch 入门", "Learning PyTorch": "学习 PyTorch",
    "Deep Learning with PyTorch: A 60 Minute Blitz": "用 PyTorch 学习深度学习：60 分钟快速入门",
    "Learn the Basics": "学习基础知识", "Quickstart": "快速入门", "Tensors": "张量",
    "Datasets & DataLoaders": "数据集与数据加载器", "Transforms": "变换",
    "Build the Neural Network": "构建神经网络",
    "Optimizing Model Parameters": "优化模型参数", "Save and Load the Model": "保存与加载模型",
    "Neural Networks": "神经网络",
    "Training a Classifier": "训练分类器", "Introduction to PyTorch - YouTube Series": "PyTorch 简介：YouTube 系列视频",
    "Learning PyTorch with Examples": "通过示例学习 PyTorch", "Rate this Page": "为本页评分",
    "Run in Google Colab": "在 Google Colab 中运行", "Download Notebook": "下载笔记本",
    "View on GitHub": "在 GitHub 上查看", "Send Feedback": "发送反馈",
    "previous": "上一页", "next": "下一页",

    # Shell controls
    "Index": "索引", "LLM Navigation Guide": "大语言模型导航指南", "Skip to main content": "跳至主要内容",
    "Back to top": "返回顶部", "PyTorch Tutorials - Home": "PyTorch 教程首页",
    "Recipes": "实用示例", "Unstable": "不稳定功能", "Go to PyTorch.org": "前往 PyTorch.org",
    "Icon Links": "图标链接",
    "Breadcrumb": "面包屑导航", "Home": "首页", "ONNX Live Tutorial": "ONNX 现场教程", "Notebook": "笔记本",
    "Create a GitHub Issue": "在 GitHub 上创建议题", "Built with the": "构建主题：", "Docs": "文档",
    "Access comprehensive developer documentation for PyTorch": "查阅全面的 PyTorch 开发者文档",
    "View Docs": "查看文档",
    "Get in-depth tutorials for beginners and advanced developers": "获取面向初学者和高级开发者的深入教程",
    "View Tutorials": "查看教程", "Resources": "资源",
    "Find development resources and get your questions answered": "查找开发资源，获得问题解答",
    "View Resources": "查看资源", "Stay in touch": "保持联系",
    "for updates, event info, and\n"
    "        the latest news": "，获取更新、活动信息和最新消息",
    "By submitting this form, I consent to receive marketing emails from the LF and its\n"
    "        projects regarding their events, training, research, developments, and related announcements. I understand that\n"
    "        I can unsubscribe at any time using the links in the footers of the emails I receive.": "提交此表单即表示我同意接收 LF 及其项目发送的有关活动、培训、研究、进展和相关公告的营销邮件。我了解自己随时可以通过所收邮件底部的链接退订。",
    "Privacy Policy": "隐私政策", "PyTorch on Facebook": "PyTorch 的 Facebook 主页",
    "PyTorch on X": "PyTorch 的 X 主页", "PyTorch on YouTube": "PyTorch 的 YouTube 频道",
    "PyTorch on LinkedIn": "PyTorch 的 LinkedIn 主页", "PyTorch Slack": "PyTorch 的 Slack 频道",
    "PyTorch on WeChat": "PyTorch 的微信账号", "WeChat": "微信",
    "© PyTorch. Copyright © The Linux Foundation®. All rights reserved. The Linux Foundation has registered\n"
    "          trademarks and uses trademarks. For more information, including terms of use, privacy policy, and trademark\n"
    "          usage, please see our": "© PyTorch。版权所有 © The Linux Foundation®。保留所有权利。The Linux Foundation 持有注册商标并使用商标。有关使用条款、隐私政策和商标使用等更多信息，请参阅我们的",
    "Policies": "政策", "page.": "页面。", "Trademark Usage": "商标使用",
    "To analyze traffic and optimize your experience, we serve cookies on this site. By clicking or navigating, you agree to allow our usage of cookies. As the current maintainers of this site, Facebook’s Cookies Policy applies. Learn more, including about available controls:": "为分析流量并优化您的体验，本站使用 Cookie。点击或浏览即表示您同意我们使用 Cookie。本站目前由 Facebook 维护，适用 Facebook 的 Cookie 政策。了解更多信息，包括可用的控制选项：",
    "Cookies Policy": "Cookie 政策", "Close cookie banner": "关闭 Cookie 横幅",
    "© Copyright 2024, PyTorch.": "© 版权所有 2024，PyTorch。", "Created using": "生成工具：",
    "PyTorch Libraries": "PyTorch 库",
    "PyTorch on XLA Devices": "在 XLA 设备上使用 PyTorch",
    "previous page": "上一页", "next page": "下一页",
    "Edit on GitHub": "在 GitHub 上编辑",
    "Welcome to PyTorch Tutorials": "欢迎阅读 PyTorch 教程",

    # Tutorial navigation and previous/next links
    "What is torch.nn really?": "torch.nn 究竟是什么？",
    "Understanding requires_grad, retain_grad, Leaf, and Non-leaf Tensors": "理解 requires_grad、retain_grad、叶张量和非叶张量",
    "NLP from Scratch": "从零开始学习自然语言处理",
    "Visualizing Models, Data, and Training with TensorBoard": "使用 TensorBoard 可视化模型、数据和训练过程",
    "A guide on good usage of non_blocking and pin_memory() in PyTorch": "在 PyTorch 中正确使用 non_blocking 和 pin_memory() 的指南",
    "Data Loading Optimization in PyTorch": "PyTorch 中的数据加载优化",
    "Visualizing Gradients": "梯度可视化", "Introduction to torch.compile": "torch.compile 简介",
    "torch.compile End-to-End Tutorial": "torch.compile 端到端教程",
    "Compiled Autograd: Capturing a larger backward graph for torch.compile": "编译式自动微分：为 torch.compile 捕获更大的反向计算图",
    "Inductor CPU backend debugging and profiling": "Inductor CPU 后端调试与性能分析",
    "Dynamic Compilation Control with torch.compiler.set_stance": "使用 torch.compiler.set_stance 动态控制编译",
    "Demonstration of torch.export flow, common challenges and the solutions to address them": "torch.export 流程演示、常见难题及解决方案",
    "(beta) Compiling the optimizer with torch.compile": "（测试版）使用 torch.compile 编译优化器",
    "(beta) Running the compiled optimizer with an LR Scheduler": "（测试版）结合学习率调度器运行编译后的优化器",
    "Using Variable Length Attention in PyTorch": "在 PyTorch 中使用变长注意力",
    "Using User-Defined Triton Kernels with torch.compile": "在 torch.compile 中使用自定义 Triton 内核",
    "Compile Time Caching in torch.compile": "torch.compile 中的编译期缓存",
    "Reducing torch.compile cold start compilation time with regional compilation": "使用区域编译缩短 torch.compile 冷启动时的编译时间",
    "torch.export Tutorial": "torch.export 教程",
    "torch.export AOTInductor Tutorial for Python runtime (Beta)": "适用于 Python 运行时的 torch.export AOTInductor 教程（测试版）",
    "Introduction to ONNX": "ONNX 简介", "Export a PyTorch model to ONNX": "将 PyTorch 模型导出为 ONNX",
    "Extending the ONNX Exporter Operator Support": "扩展 ONNX 导出器的算子支持",
    "Export a model with control flow to ONNX": "将带有控制流的模型导出为 ONNX",
    "Building a Convolution/Batch Norm fuser with torch.compile": "使用 torch.compile 构建卷积与批量归一化融合器",
    "(beta) Building a Simple CPU Performance Profiler with FX": "（测试版）使用 FX 构建简单的 CPU 性能分析器",
    "TorchVision Object Detection Finetuning Tutorial": "TorchVision 目标检测模型微调教程",
    "Transfer Learning for Computer Vision Tutorial": "计算机视觉迁移学习教程",
    "Adversarial Example Generation": "生成对抗样本", "DCGAN Tutorial": "DCGAN 教程",
    "Spatial Transformer Networks Tutorial": "空间变换网络教程",
    "Reinforcement Learning (DQN) Tutorial": "强化学习（DQN）教程",
    "Reinforcement Learning (PPO) with TorchRL Tutorial": "使用 TorchRL 进行强化学习（PPO）教程",
    "Train a Mario-playing RL Agent": "训练玩马里奥游戏的强化学习智能体",
    "Pendulum: Writing your environment and transforms with TorchRL": "单摆：使用 TorchRL 编写环境和变换",
    "Introduction to TorchRec": "TorchRec 简介", "Exploring TorchRec sharding": "探索 TorchRec 分片",
    "PyTorch Distributed Overview": "PyTorch 分布式概览",
    "Distributed Data Parallel in PyTorch - Video Tutorials": "PyTorch 中的分布式数据并行：视频教程",
    "Getting Started with Distributed Data Parallel": "分布式数据并行入门",
    "Writing Distributed Applications with PyTorch": "使用 PyTorch 编写分布式应用",
    "Getting Started with Fully Sharded Data Parallel (FSDP2)": "全分片数据并行（FSDP2）入门",
    "Introduction to Libuv TCPStore Backend": "Libuv TCPStore 后端简介",
    "Large Scale Transformer model training with Tensor Parallel (TP)": "使用张量并行（TP）训练大规模 Transformer 模型",
    "Introduction to Distributed Pipeline Parallelism": "分布式流水线并行简介",
    "Customize Process Group Backends Using Cpp Extensions": "使用 C++ 扩展自定义进程组后端",
    "Interactive Distributed Applications with Monarch": "使用 Monarch 构建交互式分布式应用",
    "Debugging Hangs with Flight Recorder Using TorchComms and Debug Server": "结合 TorchComms 和调试服务器使用 Flight Recorder 调试挂起问题",
    "Distributed Training with Uneven Inputs Using the Join Context Manager": "使用 Join 上下文管理器对不均衡输入进行分布式训练",
    "Distributed training at scale with PyTorch and Ray Train": "使用 PyTorch 和 Ray Train 进行大规模分布式训练",
    "Profiling your PyTorch Module": "分析 PyTorch 模块的性能",
    "CUDA Graph Kernel Annotations and Profiling": "CUDA 图内核标注与性能分析",
    "Parametrizations Tutorial": "参数化教程", "Pruning Tutorial": "剪枝教程",
    "(Beta) Implementing High-Performance Transformers with Scaled Dot Product Attention (SDPA)": "（测试版）使用缩放点积注意力（SDPA）实现高性能 Transformer",
    "Knowledge Distillation Tutorial": "知识蒸馏教程",
    "Channels Last Memory Format in PyTorch": "PyTorch 中的通道后置内存格式",
    "Forward-mode Automatic Differentiation (Beta)": "前向模式自动微分（测试版）",
    "Jacobians, Hessians, hvp, vhp, and more: composing function transforms": "雅可比矩阵、海森矩阵、hvp、vhp 等：组合函数变换",
    "Model ensembling": "模型集成", "Per-sample-gradients": "逐样本梯度",
    "Using the PyTorch C++ Frontend": "使用 PyTorch C++ 前端",
    "Autograd in C++ Frontend": "C++ 前端中的自动微分",
    "PyTorch Custom Operators": "PyTorch 自定义算子",
    "Double Backward with Custom Functions": "使用自定义函数进行二次反向传播",
    "Fusing Convolution and Batch Norm using Custom Function": "使用自定义函数融合卷积与批量归一化",
    "Registering a Dispatched Operator in C++": "在 C++ 中注册由调度器分派的算子",
    "Extending dispatcher for a new backend in C++": "在 C++ 中为新后端扩展分派器",
    "Facilitating New Backend Integration by PrivateUse1": "借助 PrivateUse1 简化新后端的集成",
    "Hyperparameter tuning using Ray Tune": "使用 Ray Tune 调优超参数",
    "Serve PyTorch models at scale with Ray Serve": "使用 Ray Serve 大规模提供 PyTorch 模型服务",
    "Multi-Objective NAS with Ax": "使用 Ax 进行多目标神经架构搜索（NAS）",
    "Real Time Inference on Raspberry Pi 4 and 5 (40 fps!)": "在树莓派 4 和 5 上进行实时推理（40 fps！）",
    "Mosaic: Memory Profiling for PyTorch": "Mosaic：PyTorch 内存分析",
    "Defining a Neural Network in PyTorch": "在 PyTorch 中定义神经网络",
    "(beta) Using TORCH_LOGS python API with torch.compile": "（测试版）结合 torch.compile 使用 TORCH_LOGS Python API",
    "What is a state_dict in PyTorch": "PyTorch 中的 state_dict 是什么",
    "Warmstarting model using parameters from a different model in PyTorch": "在 PyTorch 中使用另一个模型的参数热启动模型",
    "Zeroing out gradients in PyTorch": "在 PyTorch 中将梯度清零", "PyTorch Profiler": "PyTorch 性能分析器",
    "Model Interpretability using Captum": "使用 Captum 解释模型",
    "How to use TensorBoard with PyTorch": "如何在 PyTorch 中使用 TensorBoard",
    "Automatic Mixed Precision": "自动混合精度", "Performance Tuning Guide": "性能调优指南",
    "Timer quick start": "计时器快速入门",
    "Shard Optimizer States with ZeroRedundancyOptimizer": "使用 ZeroRedundancyOptimizer 对优化器状态进行分片",
    "Getting Started with CommDebugMode": "CommDebugMode 入门",
    "PyTorch Benchmark": "PyTorch 基准测试",
    "Tips for Loading an nn.Module from a Checkpoint": "从检查点加载 nn.Module 的技巧",
    "Reasoning about Shapes in PyTorch": "在 PyTorch 中推断形状",
    "Extension points in nn.Module for load_state_dict and tensor subclasses": "nn.Module 中针对 load_state_dict 和张量子类的扩展点",
    "(beta) Utilizing Torch Function modes with torch.compile": "（测试版）结合 torch.compile 使用 Torch Function 模式",
    "Explicit horizontal fusion with foreach_map and torch.compile": "使用 foreach_map 和 torch.compile 进行显式水平融合",
    "Compile Time Caching Configuration": "编译期缓存配置",
    "Reducing AoT cold start compilation time with regional compilation": "使用区域编译缩短 AoT 冷启动时的编译时间",
    "Ease-of-use quantization for PyTorch with Intel® Neural Compressor": "使用 Intel® Neural Compressor 轻松实现 PyTorch 量化",
    "Getting Started with DeviceMesh": "DeviceMesh 入门",
    "Getting Started with Distributed Checkpoint (DCP)": "分布式检查点（DCP）入门",
    "Asynchronous Saving with Distributed Checkpoint (DCP)": "使用分布式检查点（DCP）进行异步保存",
    "DebugMode: Recording Dispatched Operations and Numerical Debugging": "DebugMode：记录已分派的操作并进行数值调试",
    "Introduction to Context Parallel": "上下文并行简介",
    "Flight Recorder for Debugging Stuck Jobs": "使用 Flight Recorder 调试卡住的作业",
    "TorchInductor C++ Wrapper Tutorial": "TorchInductor C++ 包装器教程",
    "How to use torch.compile on Windows CPU/XPU": "如何在 Windows CPU/XPU 上使用 torch.compile",
    "Getting Started with Nested Tensors": "嵌套张量入门", "MaskedTensor Overview": "MaskedTensor 概览",
    "MaskedTensor Sparsity": "MaskedTensor 稀疏性",
    "MaskedTensor Advanced Semantics": "MaskedTensor 高级语义",
    "Efficiently writing “sparse” semantics for Adagrad with MaskedTensor": "使用 MaskedTensor 为 Adagrad 高效编写“稀疏”语义",
    "Autoloading Out-of-Tree Extension": "自动加载源码树外扩展",
    "Using Max-Autotune Compilation on CPU for Better Performance": "在 CPU 上使用 Max-Autotune 编译提升性能",
    "Frontend APIs": "前端 API",
    "Adding Training and Other Registrations to Python Custom Operators": "为 Python 自定义算子添加训练支持和其他注册项",
    "Custom Python Operators": "自定义 Python 算子",
    "Functional Python Custom Operators": "函数式 Python 自定义算子",
    "Mutable Python Custom Operators": "可变 Python 自定义算子",
    "Custom C++ and CUDA Operators": "自定义 C++ 和 CUDA 算子",
    "Image and Video": "图像与视频", "Reinforcement Learning": "强化学习",
    "Recommendation Systems": "推荐系统", "Other Domains": "其他领域",
    "See Audio tutorials on the audio website": "在音频网站上查看音频教程",
    "See ExecuTorch tutorials on the ExecuTorch website": "在 ExecuTorch 网站上查看 ExecuTorch 教程",
    "Introduction to PyTorch": "PyTorch 简介", "Introduction to PyTorch Tensors": "PyTorch 张量简介",
    "The Fundamentals of Autograd": "Autograd 基础",
    "Building Models with PyTorch": "使用 PyTorch 构建模型",
    "PyTorch TensorBoard Support": "PyTorch 对 TensorBoard 的支持",
    "Training with PyTorch": "使用 PyTorch 训练",
    "Model Understanding with Captum": "使用 Captum 理解模型", "Warm-up: numpy": "热身：numpy",
    "PyTorch: Tensors": "PyTorch：张量", "PyTorch: Tensors and autograd": "PyTorch：张量与 autograd",
    "PyTorch: Defining New autograd Functions": "PyTorch：定义新的 autograd 函数",
    "PyTorch: Custom nn Modules": "PyTorch：自定义 nn 模块",
    "PyTorch: Control Flow + Weight Sharing": "PyTorch：控制流与权重共享", "What is": "",
    "really": "究竟是什么",
    "Automatic Differentiation with torch.autograd": "使用 torch.autograd 进行自动微分",
    "A Gentle Introduction to torch.autograd": "torch.autograd 轻松入门",
    "Code Transforms with FX": "使用 FX 变换代码",
    "PyTorch Recipes": "PyTorch 实用示例",

    # Breadcrumbs, including Sphinx-truncated page names
    "Autograd in...": "Autograd 在…", "Custom C++...": "自定义 C++…", "Custom SYCL...": "自定义 SYCL…",
    "<no title>": "<无标题>", "Using the...": "使用…", "CUDA Graph...": "CUDA 图…",
    "Supporting...": "支持…", "Extending...": "扩展…", "Training...": "训练…",
    "Registering...": "注册…", "Distributed...": "分布式…", "Neural...": "神经…", "Creating...": "创建…",
    "Pendulum:...": "单摆：…", "Facilitating...": "简化…", "Custom...": "自定义…",
    "Functional...": "函数式…", "Mutable...": "可变…", "Adding...": "添加…", "(beta)...": "（测试版）…",
    "Computation times": "计算耗时", "Exploring...": "探索…", "Semi-Supervi...": "半监督…",
    "Audio Data...": "音频数据…", "Audio Datasets": "音频数据集", "Audio...": "音频…",
    "Automatic...": "自动…", "Build the...": "构建…", "Datasets...": "数据集…", "Optimizing...": "优化…", "Save and...": "保存与…",
    "Fast...": "快速…", "A Gentle...": "轻松入门…", "Training a...": "训练…", "Optional:...": "可选：…",
    "Audio Resampling": "音频重采样", "Chatbot Tutorial": "聊天机器人教程", "Running...": "运行…",
    "Writing...": "编写…", "Fault-tolera...": "容错…", "Multi GPU...": "多 GPU…",
    "What is...": "什么是…", "Image...": "图像…", "Adversarial...": "对抗…", "Finetuning...": "微调…",
    "nn Package": "nn 包", "Multi-GPU Examples": "多 GPU 示例", "PyTorch for...": "PyTorch 适用于…",
    "Introduction...": "简介…", "Trace Diff...": "跟踪差异…", "Hyperparamet...": "超参数…",
    "The...": "Autograd 基础…", "Model...": "模型…", "Building...": "构建…", "Knowledge...": "知识…",
    "Advanced:...": "高级：…", "Sequence...": "序列…", "Word...": "词嵌入…", "Export a...": "导出…",
    "Profiling...": "性能分析…", "Learning...": "学习…", "Saving and...": "保存与…", "Serve...": "部署…",
    "Template Tutorial": "模板教程", "Text...": "文本…", "Preprocess...": "预处理…",
    "Transfer...": "迁移…", "Language...": "语言…", "Understandin...": "理解…", "Getting...": "入门…",
    "Advanced...": "高级…", "Large Scale...": "大规模…", "Hooks for...": "钩子…",
    "Multi-Object...": "多目标…", "NLP From...": "从零开始学习 NLP…", "Compiled...": "编译式…",
    "Fusing...": "融合…", "Double...": "二次反向传播…", "Multinode Training": "多节点训练",
    "Debugging...": "调试…", "Recurrent...": "循环…", "Forced...": "强制…",
    "Forward-mode...": "前向模式…", "Data...": "数据…", "Jacobians,...": "雅可比矩阵…",
    "Train a...": "训练…", "Channels...": "通道…", "Single-Machi...": "单机…",
    "Interactive...": "交互式…", "How to save...": "如何节省…", "Parametrizat...": "参数化…",
    "A guide on...": "使用指南…", "Customize...": "自定义…", "Real Time...": "实时…",
    "Reinforcemen...": "强化学习…", "(Beta)...": "（测试版）…", "Spatial...": "空间…", "Speech...": "语音…",
    "Visualizing...": "可视化…", "Text-to-spee...": "文本转语音…", "Building a...": "构建…",
    "Accelerating...": "加速…", "Using...": "使用…", "Making...": "制作…", "Asynchronous...": "异步…",
    "Explicit...": "显式…", "Ease-of-use...": "简易…", "Loading...": "加载…", "Summary of...": "概要…",
    "Changing...": "更改…", "Defining a...": "定义…", "Tips for...": "技巧…", "Reasoning...": "推导…",
    "Save Load...": "保存与加载…", "Saving And...": "保存与…", "Saving...": "保存…",
    "Extension...": "扩展…", "How to use...": "如何使用…", "Performance...": "性能…",
    "Warmstarting...": "热启动…", "What is a...": "什么是…", "Zeroing out...": "清零…",
    "Reducing...": "缩短…", "Script and...": "脚本化与…", "Compile...": "编译…", "Dynamic...": "动态…",
    "Demonstratio...": "演示…", "Shard...": "分片…", "Flight...": "Flight Recorder…",
    "(prototype)...": "（原型）…", "TorchInducto...": "TorchInductor…", "(Prototype)...": "（原型）…",
    "Efficiently...": "高效…", "Autoloading...": "自动加载…",
}


_CPPDOCS_TEXT = {
    **_TUTORIAL_TEXT,
    "Installing C++ Distributions of PyTorch": "安装 PyTorch C++ 发行版",
    "The C++ Frontend": "C++ 前端",
    "C++ API Reference": "C++ API 参考",
    "ATen: Tensor Library": "ATen：张量库",
    "C10: Core Utilities": "C10：核心工具",
    "Autograd: Automatic Differentiation": "Autograd：自动微分",
    "CUDA Support": "CUDA 支持",
    "XPU Support": "XPU 支持",
    "Neural Network Modules (torch::nn)": "神经网络模块（torch::nn）",
    "Optimizers (torch::optim)": "优化器（torch::optim）",
    "Data Loading (torch::data)": "数据加载（torch::data）",
    "Serialization (torch::serialize)": "序列化（torch::serialize）",
    "Torch Library API": "Torch 库 API",
    "Torch Stable API": "Torch 稳定 API",
    "FAQ": "常见问题",
    "C++ Extensions": "C++ 扩展",
    "System Requirements": "系统要求",
    "Visual Studio Extension": "Visual Studio 扩展",
    "Support": "支持",
    "Minimal Example": "最小示例",
    "Description": "说明",
    "End-to-end example": "端到端示例",
    "Philosophy": "设计理念",
    "Installation": "安装",
    "Contents": "目录",
    "Indices and tables": "索引和表格",
    "Index": "索引",
    "Module Index": "模块索引",
    "Search Page": "搜索页",
    "Acknowledgements": "致谢",
    "Symbols": "符号",
    "Neural Network Modules": "神经网络模块",
    "Data Loading": "数据加载",
    "Serialization": "序列化",
    "Build and Compilation": "构建与编译",
    "© Copyright PyTorch Contributors.": "© PyTorch 贡献者版权所有。",
}


def _replace_text(node, labels):
    # Only short shell labels are translated.  Replacing whole text nodes
    # prevents accidental changes to prose containing one of these phrases.
    for attr in ("title", "aria-label", "placeholder", "data-bs-title", "alt"):
        value = node.get(attr)
        if value in labels:
            node.set(attr, labels[value])
    if node.text and node.text.strip() in labels:
        lead = node.text[: len(node.text) - len(node.text.lstrip())]
        tail = node.text[len(node.text.rstrip()) :]
        node.text = lead + labels[node.text.strip()] + tail
    if node.tail and node.tail.strip() in labels:
        lead = node.tail[: len(node.tail) - len(node.tail.lstrip())]
        tail = node.tail[len(node.tail.rstrip()) :]
        node.tail = lead + labels[node.tail.strip()] + tail


def _is_tracking_script(node):
    src = (node.get("src") or "").lower()
    if src.startswith(("http://", "https://", "//")):
        return True
    text = "".join(node.itertext()).lower()
    needles = (
        "googletagmanager", "facebook pixel", "connect.facebook.net",
        "fbq('init'", "minimalanalytics", "cmp.osano", "cse.google.com",
        "google-search-suggestions", "suggestqueries.google", "clients1.google",
        "executegooglesearch", "reinitializegooglesearch", "tracksearchengine",
        "googletagmanager", "datalayer", "pageview", "gtag(", "facebook.com/tr?",
        "runllmconfig", "hbspt.forms", "/cdn-cgi/", "event tracking",
        "location)[p='protocol'][5]",
    )
    return any(x in text for x in needles)


def localize(doc: html.HtmlElement, p: str | None = None) -> html.HtmlElement:
    """Localize and make the shared page shell offline, in place.

    ``p`` is the generated page path (for example ``generated/torch.add.html``)
    and is accepted for callers that process a tree of pages.  Search forms all
    submit to ``search.html?q=...``; the search builder can therefore generate
    one local ``search.html`` independently of this function.
    """
    if doc is None:
        return doc
    root = doc.getroottree().getroot() if hasattr(doc, "getroottree") else doc
    root.set("lang", "zh-hans")

    # Keep the article completely out of the transformation.
    article = _select(root, "article")
    article = article[0] if article else None
    def in_article(n):
        return article is not None and (n is article or article in n.iterancestors())

    title = _select(root, "head > title")
    if title:
        headings = root.xpath("//article//h1")
        heading = headings[0].text_content().rstrip("# ").strip() if headings else ""
        suffix = "PyTorch C++ API 中文文档" if p and p.startswith("cppdocs/") else f"PyTorch {VERSION} 中文文档"
        title[0].text = (heading or (p or "PyTorch").split("/")[-1].removesuffix(".html")) + f" — {suffix}"
    for meta in _select(root, "head meta"):
        if meta.get("name") in {"docsearch:language", "llm:language"}:
            meta.set("content", "zh")
        if meta.get("name") == "llm:description":
            meta.set("content", "PyTorch C++ API 中文文档" if p and p.startswith("cppdocs/") else f"PyTorch {VERSION} 中文文档")
        if meta.get("name") == "llm:version":
            meta.set("content", "main" if p and p.startswith("cppdocs/") else VERSION)

    # Point the stock PyData switcher at the local manifest; keep its English
    # warning banner disabled until that banner is localized.
    for script in _select(root, "head script"):
        if in_article(script):
            continue
        if script.text and "theme_switcher_json_url" in script.text:
            script.text = re.sub(
                r"DOCUMENTATION_OPTIONS\.theme_switcher_json_url\s*=\s*'[^']*';",
                "DOCUMENTATION_OPTIONS.theme_switcher_json_url = '/versions.json';",
                script.text,
            )
            script.text = re.sub(
                r"DOCUMENTATION_OPTIONS\.theme_switcher_version_match\s*=\s*'[^']*';",
                f"DOCUMENTATION_OPTIONS.theme_switcher_version_match = '{VERSION}';",
                script.text,
            )
            if "theme_switcher_version_match" not in script.text:
                script.text += f"\nDOCUMENTATION_OPTIONS.theme_switcher_version_match = '{VERSION}';"
            script.text = script.text.replace(
                "DOCUMENTATION_OPTIONS.show_version_warning_banner = true;",
                "DOCUMENTATION_OPTIONS.show_version_warning_banner = false;",
            )

    # Remove analytics, consent, Google search and other network-loaded code.
    for node in list(_select(root, "script, iframe")):
        if in_article(node):
            continue
        if node.tag == "script" and ("runllm-widget.js" in (node.get("src") or "") or _is_tracking_script(node)):
            node.getparent().remove(node)
        elif node.tag == "iframe" and (node.get("src", "").startswith(("http:", "https:"))):
            node.getparent().remove(node)
    for image in root.xpath(".//img"):
        if in_article(image):
            continue
        if any(host in (image.get("src") or "").lower() for host in ("facebook.com/tr", "googletagmanager", "google-analytics")):
            image.getparent().remove(image)
    for link in list(_select(root, "head link")):
        href = link.get("href", "")
        if "fonts.googleapis" in href or "fonts.gstatic" in href:
            link.getparent().remove(link)
        elif "katex@" in href:
            link.set("href", "_static/katex/katex.min.css")
        elif href.startswith(("http://", "https://")) and link.get("rel") == "stylesheet":
            link.getparent().remove(link)

    # One local stylesheet provides Chinese font fallbacks and small shell
    # corrections; the local script handles the fixed version label.
    head = _select(root, "head")
    if head:
        for href in ("_static/fonts/fonts.css", "_static/css/offline-zh.css"):
            if not _select(root, f'link[href="{href}"]'):
                head[0].append(html.Element("link", rel="stylesheet", href=href))
    labels = (_TUTORIAL_TEXT if p and p.startswith("tutorials/") else
              _CPPDOCS_TEXT if p and p.startswith("cppdocs/") else _TEXT)
    for node in _outside_article(root):
        # The sidebar and previous/next links wrap API names in <code>, while
        # the dropdown uses plain text. Share the title without moving markup.
        if labels is _TUTORIAL_TEXT and node.tag in ("a", "p") and len(node) and all(c.tag == "code" for c in node):
            title = labels.get(node.text_content().strip())
            if title:
                parts = []
                for child in node:
                    before, name, title = title.partition(child.text_content())
                    if not name:
                        break
                    parts.append(before)
                else:
                    node.text = parts[0]
                    for child, tail in zip(node, parts[1:] + [title]):
                        child.tail = tail
        _replace_text(node, labels)
        if node.tag == "a" and "pst-navbar-icon" in node.classes and node.get("title") == "GitHub":
            node.set("href", "https://github.com/xallor-agent/pytorch-docs-zh")
        if node.tag == "form" and ("search" in (node.get("class") or "") or node.get("id") == "google-search-form"):
            action = public_url_path("cppdocs/search.html") if p and p.startswith("cppdocs/") else site_url_path("search.html")
            node.set("action", action)
            node.set("method", "get")
        if node.tag == "input" and node.get("name") == "q":
            node.set("placeholder", "搜索文档……")
            node.set("aria-label", "搜索文档……")

    # The online Google-search alternate is intentionally absent offline.
    for node in list(_select(root, "#google-search")) + list(_select(root, ".search-toggle-container")):
        if not in_article(node) and node.getparent() is not None:
            node.getparent().remove(node)
    for button in _select(root, ".version-switcher__button"):
        if not in_article(button):
            button.text = f"版本：{VERSION} 中文"
            button.set("aria-label", f"当前版本：{VERSION} 中文")
    for node in _outside_article(root):
        if node.tag == "script" and node.text and "Choose version" in node.text:
            node.text = node.text.replace("Choose version", f"版本：{VERSION} 中文")
    return doc


__all__ = ["localize"]
