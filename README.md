<h1 align="center"><img src="assets/favicon.ico" width="32" height="32" alt=""> PyTorch 中文教程与文档</h1>

<p align="center">
  原文来自 PyTorch 官方英文教程与文档，中文译本由社区维护。
</p>

<p align="center">
  <a href="https://pytorch.xallor.com/"><strong>pytorch.xallor.com</strong></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/nlp-dark.png">
  <img src="docs/images/nlp-light.png" alt="中文教程实景：从零开始学习自然语言处理，依次练习姓名分类、姓名生成和机器翻译">
</picture>

## 从你想做的事开始

打开中文站，按 <kbd>Ctrl</kbd> + <kbd>K</kbd>（Mac 上用 <kbd>⌘</kbd> + <kbd>K</kbd>），输入中文关键词或 API 名称。

| 我想…… | 开始阅读 | 你会学到 |
| --- | --- | --- |
| 训练第一个模型 | [学习基础知识](https://pytorch.xallor.com/tutorials/beginner/basics/intro.html) | 加载 FashionMNIST 数据，搭建神经网络，训练并保存模型 |
| 动手做图像分类 | [训练分类器](https://pytorch.xallor.com/tutorials/beginner/blitz/cifar10_tutorial.html) | 用 CIFAR10 训练分类器，比较模型在不同类别上的准确率 |
| 理解循环神经网络 | [从零开始学习自然语言处理](https://pytorch.xallor.com/tutorials/intermediate/nlp_from_scratch_index.html) | 从姓名分类和生成入手，再用注意力机制把法语翻译成英语 |
| 排查矩阵乘法的形状问题 | [torch.matmul](https://pytorch.xallor.com/docs/2.16/generated/torch.matmul.html) | 对照输入维度，判断何时做点积、矩阵乘法或批量矩阵乘法 |
| 试用混合精度训练 | [自动混合精度](https://pytorch.xallor.com/tutorials/recipes/recipes/amp_recipe.html) | 结合示例了解 `autocast` 和 `GradScaler` 的用法 |
| 使用 PyTorch 的 C++ 接口 | [PyTorch C++ API](https://pytorch.xallor.com/cppdocs/) | 阅读安装、C++ 前端、ATen、Autograd 和 API 参考 |

## 看一个 API 示例

用 `torch.matmul` 将两个一维张量相乘，结果还是向量吗？在 API 参考里，函数签名下方就有中文说明：

```text
torch.matmul(input, other, *, out=None) → Tensor
```

> 如果两个张量都是 1 维的，则返回点积（标量）。

继续往下读，还能看到矩阵乘法和批量广播的规则。函数名、参数名、默认值、公式和示例代码保留原文，方便对照程序。

## PyTorch 中文社区

| 交流与学习群 | 微信公众号 |
| :---: | :---: |
| <img src="assets/community/wechat-group.jpg" width="132" alt="扫码加入 PyTorch 中文社区交流与学习群"> | <img src="assets/community/wechat.jpg" width="132" alt="扫码关注微信公众号"> |

**知乎主页** · [阅读文章 ↗](https://www.zhihu.com/people/qgknbg)

---

[维护指南](docs/README.md) · [翻译与评审](reviews/README.md) · [版本更新](docs/UPGRADE.md) · [来源与许可](SOURCES.md)
