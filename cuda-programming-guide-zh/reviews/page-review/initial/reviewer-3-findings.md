# R3 Page Review Findings

## PR3-001 [major] — page 381 (job 51)

- 结论：`FAIL`
- 任务：`051-04-special-topics-compute-fabric-transport-02`
- 原文字句：`After the mbarrier wait returns, the put has completed, but fabric-proxy writes are still unordered with respect to generic-proxy loads. The release and acquire fences establish that ordering, so the pointer load observes the value 42.`；下文另有 `The same release/acquire proxy-fence is also required ...`
- 当前译文：`Mbarrier 等待返回后，put 已完成，但 fabric-proxy 写入相对于 generic-proxy 加载仍未排序。release 和 acquire 屏障建立了这种排序，因此指针加载会观察到值 42。`；下文为 `同样需要 release/acquire proxy 屏障。`
- 问题：原文的 `fence` 被译为“屏障”，但本页及相邻页面已经用“屏障”表示 `mbarrier`/`barrier`。`fence` 与 `barrier` 是不同同步概念，混译会让读者误以为这里再次指代内存屏障对象；本轮其他页面使用“栅栏”译 `fence`，术语也不一致。
- 建议：改为 `release 和 acquire 栅栏建立了这种排序`，并将下文的 `release/acquire proxy 屏障` 改为 `release/acquire proxy 栅栏`。

## PR3-002 [major] — page 382 (job 51)

- 结论：`FAIL`
- 任务：`051-04-special-topics-compute-fabric-transport-02`
- 原文字句：`This acquire fence prevents the subsequent pointer load of the data from being ordered before the observed flag update. Together, the sender’s release fence and the receiver’s acquire fence order the sender’s data put before the receiver’s data load.`
- 当前译文：`该 acquire 屏障会防止随后对数据的指针加载被排序到所观察到的标志更新之前。发送方的 release 屏障和接收方的 acquire 屏障共同使发送方的数据 put 排在接收方的数据加载之前。`
- 问题：本页随后立即讨论 `mbarrier` 完成跟踪，并将 `mbarrier` 称为“屏障”；把 `acquire fence` 和 `release fence` 也译为“屏障”，会混淆 fence 与 mbarrier，且与前文正确的“栅栏”译法不一致。
- 建议：统一改为 `该 acquire 栅栏`、`发送方的 release 栅栏` 和 `接收方的 acquire 栅栏`。
