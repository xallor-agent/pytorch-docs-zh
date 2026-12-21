"""Hand-correct a small set of machine-translated 2.16 API paragraphs."""
from pathlib import Path
from lxml import html

ROOT=Path(__file__).resolve().parent
FIXES={
 'generated/torch.autograd.profiler.EnforceUnique.html': {
  1:'如果某个键被重复看到，则引发错误。',
  4:'观察一个键；如果该键已被多次看到，则引发错误。',
 },
 'generated/torch.autograd.profiler.load_nvprof.html': {
  1:'打开 nvprof trace 文件并解析 autograd 标注。',
 },
 'generated/torch.Tensor.scatter_.html': {
  1:'将张量 src 的元素写入 self 中由 index 指定的位置。对于 src 中的每个值，其输出索引在 dim 之外的维度取自该值在 src 中的索引，在 dim 维度取自 index 中对应的值。',
  5:'这是 gather() 所述操作的逆操作。还要求对所有维度 d 都满足 index.size(d) <= src.size(d)，并且对所有 d != dim 都满足 index.size(d) <= self.size(d)。对于 NPU，input 和 index 不会相互广播，因此它们必须具有相同维数；其他设备遵循标准广播规则。',
  6:'此外，与 gather() 的要求一样，index 中的值必须处于 0 到 self.size(dim) - 1（含）之间。',
  8:'当索引不唯一时，行为是不确定的（会任意选择 src 中的值），梯度也会不正确，因为它会传播到源中对应同一索引的所有位置。',
 },
 'generated/torch.addmv.html': {
  1:'计算矩阵 mat 与向量 vec 的矩阵-向量乘积，并将向量 input 加到最终结果中。',
  2:'如果 mat 是形状为 (n × m) 的张量、vec 是大小为 m 的一维张量，则 input 必须可广播为大小为 n 的一维张量，out 也将是大小为 n 的一维张量。',
  3:'alpha 和 beta 分别是矩阵-向量乘积 mat @ vec 以及加法张量 input 的缩放因子。',
  4:'如果 beta 为 0，则忽略 input 的内容，其中的 nan 和 inf 不会传播。',
  5:'对于 FloatTensor 或 DoubleTensor 类型的输入，参数 beta 和 alpha 必须是实数；否则它们应为整数。',
  9:'input 的缩放因子（β）。',
 10:'mat @ vec 的乘数（α）。',
 },
 'generated/torch.arange.html': {
  1:'返回一个大小为 ⌈(end − start) / step⌉ 的一维张量，其值取自区间 [start, end)，相邻元素的差为 step，并从 start 开始。',
  2:'注意：使用浮点数据类型（尤其是 bfloat16 等低精度类型）时，结果可能受到浮点舍入行为影响。序列中的某些值可能无法在特定浮点格式中精确表示，从而导致重复值。若需要精确序列，建议使用整数数据类型。',
  3:'请注意，非整数 step 在与 end 比较时可能产生浮点舍入误差；为避免不一致，建议在此情况下从 end 中减去一个较小的 epsilon。',
  8:'返回张量的期望数据类型。默认值：如果为 None，则使用全局默认数据类型（参见 torch.set_default_dtype()）。如果未给出 dtype，则从其他输入参数推断；如果 start、end 或 step 中任一个为浮点数，则推断为默认数据类型，否则推断为 torch.int64。',
 10:'返回张量的目标设备。默认值：如果为 None，则使用默认张量类型的当前设备（参见 torch.set_default_device()）。对于 CPU 张量类型，device 为 CPU；对于 CUDA 张量类型，device 为 CUDA 设备。',
 },
 'generated/torch.Tensor.index_reduce_.html': {
  1:'按照 index 给出的索引顺序，使用 reduce 指定的归约操作，将 source 的元素累积到 self 张量中。例如，当 dim == 0、index[i] == j、reduce == prod 且 include_self == True 时，source 的第 i 行会与 self 的第 j 行相乘。如果 include_self 为 True，则 self 张量中的值会参与归约；否则，被累积到的 self 行会视为填充了归约单位元。',
  2:'source 的第 dim 维大小必须与 index 的长度相同（index 必须是一维向量），其余维度必须与 self 匹配，否则会引发错误。',
  3:'对于三维张量，当 reduce="prod" 且 include_self=True 时，输出计算如下：',
 11:'要累加到 self 的索引张量，dtype 必须为 torch.int64 或 torch.int32。',
 14:'self 张量中的值是否参与归约。',
 }
}
for page, mapping in FIXES.items():
 path=ROOT/'site'/page; root=html.fromstring(path.read_text(encoding='utf8')); ps=root.xpath('//article//p')
 for i,text in mapping.items():
  if i < len(ps):
   ps[i].clear(); ps[i].text=text
 path.write_bytes(html.tostring(root,encoding='utf8',doctype='<!DOCTYPE html>'))
print('fixed',len(FIXES),'pages')
