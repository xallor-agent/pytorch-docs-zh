from pathlib import Path
from lxml import html

ROOT=Path(__file__).resolve().parent
FIXES={
 'distributed/elastic/metrics.html': {
  5:'指标可以看作时间序列数据，并由字符串元组 (metric_group, metric_name) 唯一标识。',
  6:'torchelastic 不对 metric_group 及其与 metric_name 的关系作任何假设。用户可以自由使用这两个字段来唯一标识指标。',
  8:'指标组 torchelastic 由 torchelastic 保留，用于它生成的平台级指标。例如，torchelastic 可以将代理重新 rendezvous 操作的延迟（毫秒）发布为 (torchelastic, agent.rendezvous.duration.ms)。',
 11:'使用 torchelastic 指标 API 类似于使用 Python logging 框架。首先必须配置指标处理程序，然后才能添加指标数据。',
 12:'下面的示例测量 calculate() 函数的延迟。',
 13:'也可以使用 torch.distributed.elastic.metrics.prof() 装饰器，以便简洁地描述函数。除非传入 group，否则指标会发布到 torchelastic 组。',
 14:'@metrics.prof 会发布以下指标。',
 17:'默认情况下，torchelastic 将所有指标发送到 /dev/null。添加以下配置后，torchelastic 和 my_app 指标组会输出到控制台。',
 21:'此时，my_app 组中的所有指标都会输出到 stdout：',
 24:'指标名称默认为函数的限定名称（class_name.def_name）。如果函数不属于类，则使用叶模块名称。',
 },
 'distributed/elastic/control_plane.html': {
  3:'这是一个包装主入口函数的上下文管理器。它结合现有的 errors.record 逻辑，以及通过 TORCH_WORKER_SERVER_SOCKET 指定的 Unix 套接字暴露处理程序的新 _WorkerServer。',
 },
}
for page,mapping in FIXES.items():
 path=ROOT/'site'/page;root=html.fromstring(path.read_text(encoding='utf8'));ps=root.xpath('//article//p')
 for i,text in mapping.items():
  if i<len(ps): ps[i].clear();ps[i].text=text
 path.write_bytes(html.tostring(root,encoding='utf8',doctype='<!DOCTYPE html>'))
print('fixed',len(FIXES),'pages')
