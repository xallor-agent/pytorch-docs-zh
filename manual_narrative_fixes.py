"""Hand-correct high-risk 2.16 narrative fragments found by audit."""
from pathlib import Path
from lxml import html

ROOT=Path(__file__).resolve().parent
FIXES={
 'autograd.html': {
  'Deprecated since version 2.15':'with_modules 自 PyTorch 2.15 起已弃用，未来版本将移除。无论传入何值（包括 False）都会发出警告。它只收集 TorchScript 模型的数据，而 TorchScript 本身也已弃用；在 eager 模式下不起作用。对于 eager 模型，请使用 with_stack=True 记录 nn.Module 事件。',
 },
 'cuda.html': {
  'cuda-bindings':'这些 API 需要 cuda-bindings 包以及支持 cudaGraphNodeGetToolsId 的 CUDA 驱动（CUDA 13.1 或更高版本，或等效的 cuda-compat 包）。否则记录会静默降级为空操作，并且 ROCm 不支持此功能。请使用 is_available() 检查是否支持。',
 },
 'profiler.html': {
  'Changed in version 2.16':'2.16 版本变更：图事件节点跨度使用 enable_cuda_sync_events；独立的 enable_event_node_ids 选项已移除。',
 },
 'distributed/elastic/agent.html': {
  '本节描述了高级类和概念':'本节描述与理解 torchelastic 中 agent 角色相关的高级类和概念。',
  '返回  WorkerGroup  for the given  role .':'返回给定 role 对应的 WorkerGroup。',
 },
 'notes/amp_examples.html': {
  '通常，“自动混合精度训练”是指同时使用  torch.autocast  和  torch.amp.GradScaler  together.':'通常，“自动混合精度训练”是指同时使用 torch.autocast 和 torch.amp.GradScaler。',
  'torch.amp.GradScaler  help perform the steps of':'torch.amp.GradScaler 可帮助便捷地完成',
  'torch.autocast  和  torch.amp.GradScaler  are modular.':'torch.autocast 和 torch.amp.GradScaler 可以模块化使用。',
 },
 'user_guide/torch_compiler/torch.compiler_faq.html': {
  'torch.compile  support training?':'torch.compile 是否支持训练？',
  'torch.compile  supports training, using AOTAutograd to capture backwards:':'torch.compile 支持训练，并使用 AOTAutograd 捕获反向传播：',
  'torch.compile  supports  DistributedDataParallel  (DDP).':'torch.compile 支持 DistributedDataParallel（DDP）。',
  'I still need to export the whole graph?':'我还需要导出完整图吗？',
  'For the vast majority of models, you probably do not':'对于绝大多数模型，通常不需要。',
 },
}
for page, mapping in FIXES.items():
 path=ROOT/'site'/page;root=html.fromstring(path.read_text(encoding='utf8'))
 for needle, replacement in mapping.items():
  for node in root.xpath('//article//p|//article//li|//article//dd'):
   if needle in ' '.join(node.itertext()):
    node.clear();node.text=replacement;break
 path.write_bytes(html.tostring(root,encoding='utf8',doctype='<!DOCTYPE html>'))
print('fixed',len(FIXES),'pages')
