# 624 页逐页四评审联合裁决记录

## 结论

最终成品 PDF 共 **624 页**，**每一页均由 4 名不同且未参与该页翻译的独立评审初评、复评并明确签署 final PASS**。最终联合裁决为 **624/624 页 PASS**，不存在最终 FAIL、缺失签字或自审页面。

## 面板与独立性

- 评审人：R1、R2、R3、R4、R5、R6。六人均以独立子代理身份工作，每一轮各自读取原文和成品页并单独写下 verdict，不读取其他评审的当轮结论。
- 每页面板固定为 4 人，共 624 个页面组合；总签字位 624 × 4 = 2,496。
- 每页面板均排除该页 1–2 个翻译任务的译者；封面、目录与前置版式由主代理制作，任一评审均具备资格。
- 译者排除表与每页面板见 `page-panel-assignments.csv`；矩阵中的 `translators_excluded` 与校验报告共同证明无自审。
- 评审分配工作量：R1 425 页、R2 425 页、R3 401 页、R4 407 页、R5 413 页、R6 425 页；合计 2,496 页签。

## 映射稳定性

- 第 1 版成品 PDF：624 页，页文本快照用于初评。
- 第 2 轮修订版 PDF：仍为 624 页、997 个书签；重新运行审计 marker 映射后，80 个任务的起止页与第 1 版完全一致。逐页文本哈希显示 180 页内容变化、444 页字节文本不变。
- 第 3 轮修订版 PDF：仍为 624 页、997 个书签；重新运行映射后任务起止页仍完全一致。与第 2 轮相比仅 6 页文本变化：108、232、234、400、413、594。
- 444 个未变化页直接采用其第 1 轮 4/4 PASS 签署；180 个变化页全部由原 panel 4 人复评，其中第 2 轮后仍有问题的 6 页再进入第 3 轮复评。

## 初评结果

| 评审人 | 分配页数 | 初评 PASS | 初评 FAIL |
| --- | ---: | ---: | ---: |
| R1 | 425 | 396 | 29 |
| R2 | 425 | 400 | 25 |
| R3 | 401 | 399 | 2 |
| R4 | 407 | 402 | 5 |
| R5 | 413 | 404 | 9 |
| R6 | 425 | 350 | 75 |

- 初评共 2,496 条页面 verdict；501 页 4 人全 PASS，123 页至少 1 人 FAIL。
- 初评形成 72 个 finding ID；逐项页面、最终轮次与关闭状态见 `issue-closure-log.md`。
- 初评发现集中于官方 API/功能名过度中译、普通 `launch/launches` 未译、重复词、局部生硬直译，以及 `fence` 与 `barrier` 混译。

## 术语联合裁决

最终裁决遵循用户强调的“不要过度翻译专有英文名词”：

- 保留官方/专名英文：`CUDA Runtime API`、`CUDA Driver API`、`CUDA Toolkit`、`Driver Entry Point Access`、`Programmatic Dependent Launch`、`Dynamic Parallelism`、`CUDA Graphs`、`Compute Capability`、`Unified Memory`、`managed memory`、`Cooperative Groups`、`CUDA Events` 等恢复英文专名；普通链接标签 `Atomic Functions` 按上下文译为“原子函数”。
- 保留 CUDA 编程术语：`warp`、`thread block`、`grid`、`cluster`、`kernel`、`tile`、`lane`、`stream`、`Streaming Multiprocessor`。
- 普通说明词译成自然中文：`launch/launches` 译为“启动/操作”，通用 `handle` 译为“句柄”，`fence` 统一为“栅栏”，`barrier/mbarrier` 保持“屏障”，`host/device/device code` 等通用词按上下文译为“主机/设备/设备代码”。
- 此页级联合裁决取代先前分片阶段对 `managed memory`、`Compute Capability` 等词的临时中文化决定；上一阶段报告仅保留为历史过程证据。

## 修订与复评闭环

### 第 2 轮

- 修订后重新运行 80 分片保真 validator：80/80 通过。
- 重渲染并重建映射后，180 个页文本变化页由原 panel 4 人复评，共 720 个复评签字位。
- 第 2 轮结果：R1 111 PASS / 2 FAIL；R2 123 PASS / 4 FAIL；R3 121 PASS；R4 119 PASS；R5 125 PASS / 1 FAIL；R6 113 PASS / 1 FAIL。
- 剩余 FAIL 去重后为 6 页：108、232、234、400、413、594。
- 受保护行内代码核对：页面 606 的 `CUDA driver equivalent` 与页面 595 的 `shfl, shfl_up, shfl_down, and shfl_xor` 在英文源中本来就是行内代码，保持逐字节原文；R1/R6 对照源文后在复评中明确改为 PASS。

### 第 3 轮

- 仅修订上述 6 页涉及措辞，80/80 validator 再次通过，重渲染后 PDF 仍 624 页、997 书签，任务映射不变。
- 对 6 页原 panel 4 人逐页复评，共 24 个签字位，结果全部 PASS：
  - page 108：`Compute Capability` 正文与引用一致；
  - page 232、234：tail launch 复数与“启动”重复问题改为自然“tail launch 操作”；
  - page 400：恢复正确“CUDA 图形资源”，无 `CUDA Graph` 混淆；
  - page 413：同步操作名称改为自然中文；
  - page 594：`Notes` 链接/指称改为“‘注意’一节”。

## 最终矩阵

- `page-review-matrix.csv`：一行一页，共 624 行；含 jobs、被排除译者、4 人 panel、每名评审初评 verdict/finding、final verdict/final round、初评联合裁决、最终联合裁决、复评 trace。
- 最终轮次分布：第 1 轮 444 页，第 2 轮 174 页，第 3 轮 6 页。
- `matrix-validation.txt`：程序校验 0 错误，624/624 页 final joint PASS，每页恰有 4 名不同评审，且全部排除该页译者。
- 原始逐页签字 CSV、问题报告和复评 CSV 全部保存在 `initial/` 与 `recheck/`。
