<h1 align="center">PyTorch 2.16 中文文档与教程</h1>

<p align="center">
  从训练第一个模型到查阅 API，用中文读教程，用原版代码做实验。
</p>

<p align="center">
  <a href="https://github.com/xallor-agent/pytorch-docs-zh/archive/refs/heads/main.zip"><strong>下载离线版（ZIP）</strong></a>
  · <a href="docs/README.md#本地阅读">如何打开</a>
  · <a href="https://github.com/xallor-agent/pytorch-docs-zh/issues/new">反馈翻译问题</a>
</p>

<p align="center">
  <strong>3,532</strong> 页主文档 · <strong>280</strong> 页教程与专题 · <strong>132</strong> 份 Jupyter 笔记本
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/nlp-dark.png">
  <img src="docs/images/nlp-light.png" alt="中文教程实景：从零开始学习自然语言处理，依次练习姓名分类、姓名生成和机器翻译">
</picture>

下载后，文档、教程、配套示例和全文搜索都可以离线使用。阅读文档无需安装 PyTorch。视频、Colab 和站外资源需要联网。

## 从你想做的事开始

打开中文站，按 <kbd>Ctrl</kbd> + <kbd>K</kbd>（Mac 上用 <kbd>⌘</kbd> + <kbd>K</kbd>），输入中文关键词或 API 名称。

| 我想…… | 搜索 | 你会学到 |
| --- | --- | --- |
| 训练第一个模型 | `学习基础知识` | 加载 FashionMNIST 数据，搭建神经网络，训练并保存模型 |
| 动手做图像分类 | `训练分类器` | 用 CIFAR10 训练分类器，比较模型在不同类别上的准确率 |
| 理解循环神经网络 | `从零开始学习自然语言处理` | 从姓名分类和生成入手，再用注意力机制把法语翻译成英语 |
| 排查矩阵乘法的形状问题 | `torch.matmul` | 对照输入维度，判断何时做点积、矩阵乘法或批量矩阵乘法 |
| 试用混合精度训练 | `自动混合精度` | 结合示例了解 `autocast` 和 `GradScaler` 的用法 |

## 看一个 API 示例

用 `torch.matmul` 将两个一维张量相乘，结果还是向量吗？在 API 参考里，函数签名下方就有中文说明：

```text
torch.matmul(input, other, *, out=None) → Tensor
```

> 如果两个张量都是 1 维的，则返回点积（标量）。

继续往下读，还能看到矩阵乘法和批量广播的规则。函数名、参数名、默认值、公式和示例代码保留原文，方便对照程序。

这是基于 [PyTorch 2.16 英文文档](https://docs.pytorch.org/docs/2.16/index.html) 和 [PyTorch Tutorials](https://docs.pytorch.org/tutorials/) 的社区中文译本。发现错译或漏译时，请在 [Issue](https://github.com/xallor-agent/pytorch-docs-zh/issues/new) 中附上页面路径和相关句子。

---

[本地阅读与维护](docs/README.md) · [翻译与评审](reviews/README.md) · [版本更新](docs/UPGRADE.md) · [来源与许可](SOURCES.md)
