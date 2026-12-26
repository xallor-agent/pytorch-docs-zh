# 成品 PDF 页码映射校验报告

- 最终 PDF：624 页。
- 映射方法：在独立审计渲染中为 80 个翻译任务分别插入起止 marker；绝对定位 marker 不改变正文排版；先通过页码偏移得到候选页，再用每个任务的起始/结尾自然文本在审计 PDF 逐页定位修正。
- 封面/目录：成品第 1–18 页无翻译任务，属于主代理制作的封面、目录和前置版式，6 名评审均具备资格。
- `job001`：成品第 19–20 页；`job002`：成品第 21–22 页。
- 每一成品页映射到 1 个或 2 个翻译任务；无空正文页；最大为 2 个任务。
- 80 个任务的起点与终点：79 个任务可直接用起止文本匹配，`job062` 的结尾是标题（后续内容在下一任务开头），结尾 marker 同页且已在成品 PDF 第 475 页人工核对标题 `const 限定变量`。

| Job | Start | End | Start checks | End checks |
| --- | ---: | ---: | --- | --- |
| 001-preface-01 | 19 | 20 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 002-01-introduction-introduction-01 | 21 | 22 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 003-01-introduction-programming-model-01 | 23 | 33 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 004-01-introduction-cuda-platform-01 | 34 | 38 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 005-02-basics-intro-to-cuda-cpp-01 | 39 | 49 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 006-02-basics-intro-to-cuda-cpp-02 | 49 | 53 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 007-02-basics-intro-to-cuda-python-01 | 54 | 60 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 008-02-basics-writing-cuda-kernels-01 | 61 | 71 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 009-02-basics-writing-cuda-kernels-02 | 71 | 84 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 010-02-basics-writing-tile-kernels-01 | 85 | 96 | [48, 36, 24, 16] | [36, 24, 16] |
| 011-02-basics-writing-tile-kernels-02 | 96 | 106 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 012-02-basics-writing-tile-kernels-03 | 106 | 107 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 013-02-basics-asynchronous-execution-01 | 108 | 118 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 014-02-basics-asynchronous-execution-02 | 119 | 119 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 015-02-basics-understanding-memory-01 | 120 | 127 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 016-02-basics-nvcc-01 | 128 | 134 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 017-03-advanced-advanced-host-programming-01 | 135 | 143 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 018-03-advanced-advanced-kernel-programming-01 | 144 | 152 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 019-03-advanced-advanced-kernel-programming-02 | 152 | 157 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 020-03-advanced-driver-api-01 | 158 | 163 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 021-03-advanced-multi-gpu-systems-01 | 164 | 168 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 022-03-advanced-feature-survey-01 | 169 | 172 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 023-04-special-topics-unified-memory-01 | 173 | 182 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 024-04-special-topics-unified-memory-02 | 182 | 193 | [36, 24, 16] | [48, 36, 24, 16] |
| 025-04-special-topics-unified-memory-03 | 193 | 195 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 026-04-special-topics-cuda-graphs-01 | 196 | 206 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 027-04-special-topics-cuda-graphs-02 | 207 | 220 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 028-04-special-topics-cuda-graphs-03 | 220 | 235 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 029-04-special-topics-stream-ordered-memory-allocation-01 | 236 | 245 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 030-04-special-topics-cooperative-groups-01 | 246 | 251 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 031-04-special-topics-programmatic-dependent-launch-01 | 252 | 254 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 032-04-special-topics-fine-grained-synchronization-01 | 255 | 262 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 033-04-special-topics-fine-grained-synchronization-02 | 262 | 265 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 034-04-special-topics-green-contexts-01 | 266 | 275 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 035-04-special-topics-green-contexts-02 | 275 | 284 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 036-04-special-topics-locality-domains-01 | 285 | 290 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 037-04-special-topics-lazy-loading-01 | 291 | 293 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 038-04-special-topics-error-log-management-01 | 294 | 296 | [48, 36, 24, 16] | [16] |
| 039-04-special-topics-async-barriers-01 | 297 | 306 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 040-04-special-topics-pipelines-01 | 307 | 311 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 041-04-special-topics-async-copies-01 | 312 | 320 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 042-04-special-topics-async-copies-02 | 320 | 329 | [48, 36, 24, 16] | [36, 24, 16] |
| 043-04-special-topics-async-copies-03 | 329 | 339 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 044-04-special-topics-cluster-launch-control-01 | 340 | 345 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 045-04-special-topics-l2-cache-control-01 | 346 | 349 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 046-04-special-topics-memory-sync-domains-01 | 350 | 351 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 047-04-special-topics-inter-process-communication-01 | 352 | 353 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 048-04-special-topics-virtual-memory-management-01 | 354 | 365 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 049-04-special-topics-virtual-memory-management-02 | 365 | 368 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 050-04-special-topics-compute-fabric-transport-01 | 369 | 378 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 051-04-special-topics-compute-fabric-transport-02 | 378 | 385 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 052-04-special-topics-extended-gpu-memory-01 | 386 | 390 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 053-04-special-topics-dynamic-parallelism-01 | 391 | 399 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 054-04-special-topics-graphics-interop-01 | 400 | 410 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 055-04-special-topics-graphics-interop-02 | 410 | 420 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 056-04-special-topics-graphics-interop-03 | 421 | 422 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 057-04-special-topics-driver-entry-point-access-01 | 423 | 427 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 058-05-appendices-compute-capabilities-01 | 428 | 434 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 059-05-appendices-environment-variables-01 | 435 | 444 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 060-05-appendices-cpp-language-support-01 | 445 | 451 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 061-05-appendices-cpp-language-support-02 | 451 | 463 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 062-05-appendices-cpp-language-support-03 | 463 | 475 | [48, 36, 24, 16] | manual (verified heading on p475) |
| 063-05-appendices-cpp-language-support-04 | 475 | 486 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 064-05-appendices-cpp-language-support-05 | 486 | 493 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 065-05-appendices-cpp-language-extensions-01 | 494 | 504 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 066-05-appendices-cpp-language-extensions-02 | 504 | 518 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 067-05-appendices-cpp-language-extensions-03 | 518 | 533 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 068-05-appendices-cpp-language-extensions-04 | 533 | 546 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 069-05-appendices-cpp-language-extensions-05 | 546 | 551 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 070-05-appendices-compile-time-01 | 552 | 563 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 071-05-appendices-mathematical-functions-01 | 564 | 574 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 072-05-appendices-mathematical-functions-02 | 574 | 579 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 073-05-appendices-mathematical-functions-03 | 579 | 583 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 074-05-appendices-mathematical-functions-04 | 583 | 588 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 075-05-appendices-device-callable-apis-01 | 589 | 601 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 076-05-appendices-device-callable-apis-02 | 601 | 611 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 077-05-appendices-device-callable-apis-03 | 611 | 613 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 078-05-appendices-cuda-cpp-memory-model-01 | 614 | 617 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 079-05-appendices-cuda-cpp-execution-model-01 | 618 | 622 | [48, 36, 24, 16] | [48, 36, 24, 16] |
| 080-notices-01 | 623 | 624 | [48, 36, 24, 16] | [48, 36, 24, 16] |
