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
 'generated/torch.Tensor.scatter_add_.html': {
  1:'以与 scatter_() 类似的方式，将 src 的元素在 index 指定的位置加到 self 中。对于 src 中的每个值，其目标索引在 dim 之外的维度取自 src 中的索引，在 dim 维度取自 index 中对应的值。',
  3:'self、index 和 src 必须具有相同维数。对所有维度 d 都必须满足 index.size(d) <= src.size(d)，并且对所有 d != dim 都满足 index.size(d) <= self.size(d)。注意：index 和 src 不会广播。index 为空时，始终直接返回原张量，不再进行其他检查。',
  9:'要分散并相加的元素索引，可以为空，也可以与 src 具有相同形状。为空时操作返回未改变的 self。',
 },
 'generated/torch.Tensor.scatter_reduce_.html': {
  1:'按照 reduce 参数指定的归约操作，将 src 张量的元素归约到 self 张量中 index 指定的位置。对于 src 中的每个值，其目标索引在 dim 之外的维度取自 src 中的索引，在 dim 维度取自 index 中对应的值。如果 include_self=True，则 self 中的值也参与归约。',
  2:'self、index 和 src 必须具有相同维数。对所有维度 d 都必须满足 index.size(d) <= src.size(d)，并且对所有 d != dim 都满足 index.size(d) <= self.size(d)。注意：index 和 src 不会广播。',
 14:'是否将 self 张量中的值包含在归约中。',
 },
 'generated/torch.index_select.html': {
  1:'返回一个新张量：沿 input 的 dim 维度，使用 index 中的条目进行索引。',
  2:'返回张量不与原始张量 input 共享存储。dim 维度的大小等于 index 的长度，其他维度与原始张量相同。',
  4:'返回张量不与原始张量共享存储。如果 out 的形状与预期不同，则会静默调整为正确形状，并在必要时重新分配底层存储。',
 },
 'generated/torch.gather.html': {
  1:'input 和 index 必须具有相同维数。对所有 d != dim 都必须满足 index.size(d) <= input.size(d)。out 的形状与 index 相同。注意：input 和 index 不会相互广播。index 为空时，始终返回形状相同的空输出，不再进行其他检查。',
  6:'如果为 True，则相对于 input 的梯度将是稀疏张量。',
 },
 'generated/torch.nonzero.html': {
  2:'torch.nonzero(..., as_tuple=True) 返回一维索引张量的元组，允许进行高级索引，因此 x[x.nonzero(as_tuple=True)] 会给出张量 x 的所有非零值。返回元组中的每个索引张量对应一个维度。',
  5:'当 input 位于 CUDA 上时，torch.nonzero() 会导致主机与设备同步。',
  7:'返回一个包含 input 中非零元素索引的张量。结果按字典序排列，最后一个索引变化最快（C 风格）。',
  8:'如果 input 有 n 个维度，结果索引张量 out 的大小为 (z × n)，其中 z 是 input 中非零元素的数量。',
  10:'返回一个由一维张量组成的元组，每个张量包含 input 在相应维度上所有非零元素的索引。',
  11:'如果 input 有 n 个维度，结果元组包含 n 个大小为 z 的张量，其中 z 是 input 中非零元素的数量。',
  16:'如果 as_tuple 为 False，则返回包含索引的输出张量；如果 as_tuple 为 True，则每个维度返回一个一维张量，其中包含该维度上非零元素的索引。',
 },
 'generated/torch.take.html': {
  1:'返回一个新张量，其中的元素取自输入张量 input 在给定索引处的值。输入张量会被视为一维张量，结果的形状与 index 相同。',
 },
 'generated/torch.matmul.html': {
  9:'例如，如果 input 是形状为 (j × 1 × n × m) 的张量，而 other 是形状为 (k × m × p) 的张量，则批次维度分别为 (j × 1) 和 (k)，矩阵维度分别为 (n × m) 和 (m × p)，输出 out 的形状为 (j × k × n × p)。',
 16:'此函数的一维点积版本不支持 out 参数。',
 },
 'generated/torch.einsum.html': {
  1:'使用基于爱因斯坦求和约定的符号，对输入 operands 在指定维度上进行求和。',
  2:'Einsum 允许通过 equation 描述输入 operands 的每个维度，并指定哪些下标属于输出。未出现在输出中的下标对应的维度会被求和。例如，矩阵乘法可以写成 torch.einsum("ij,jk->ik", A, B)，其中 j 是求和下标，i 和 k 是输出下标。',
  4:'equation 字符串为 operands 的每个维度指定下标；下标顺序与各维度一致，不同操作数的下标之间用逗号分隔，例如 “ij,jk”。具有相同下标的维度必须可广播，大小相同或其中一个为 1。输出下标默认按字母顺序排列，输出通过逐元素相乘后对未输出的维度求和得到。',
  6:'省略号（...）可以代替下标，用于广播其覆盖的维度。每个输入操作数最多包含一个省略号，它覆盖未被其他下标覆盖的维度；不同操作数的省略号形状必须能够相互广播。',
  9:'torch.einsum 对省略号的处理与 NumPy 不同：省略号覆盖的维度可以参与求和，不要求一定出现在输出中。',
 14:'要指定 opt_einsum 计算收缩路径时使用的策略，可设置 torch.backends.opt_einsum.strategy。默认策略为 auto，也支持 greedy 和 optimal。注意，optimal 策略的运行时间随输入数量呈阶乘增长。',
 },
 'generated/torch.cdist.html': {
  8:'当 p ∈ (0, ∞) 时，此函数等价于 scipy.spatial.distance.cdist(input, "minkowski", p=p)。当 p = 0 时，它等价于 scipy.spatial.distance.cdist(input, "hamming") * M。当 p = ∞ 时，最接近的 scipy 函数是 scipy.spatial.distance.cdist(xn, lambda x, y: np.abs(x - y).max())。',
 },
 'generated/torch.linalg.cross.html': {
  2:'支持 float、double、cfloat 和 cdouble 数据类型的输入。也支持向量批次，此时沿 dim 维度计算叉积，并在批次维度上进行广播。',
 },
 'generated/torch.linalg.solve.html': {
  2:'令 K 为 R 或 C。此函数计算与 X ∈ K^{n×k} 相关的线性方程组解，其中 A ∈ K^{n×n}、B ∈ K^{n×k}，方程组定义为 AX = B。',
  7:'如果 A 的形状为 (*, n, n)，B 的形状为 (*, n)（向量批次）或 (*, n, k)（矩阵批次/多个右端项），则分别返回形状为 (*, n) 或 (*, n, k) 的 X。',
  8:'否则，如果 A 的形状为 (*, n, n)，而 B 的形状为 (n,) 或 (n, k)，则 B 会广播为 (*, n) 或 (*, n, k)，然后返回对应批量线性方程组的解。',
 10:'此函数以比单独执行 X = A.inverse() @ B 更快且数值更稳定的方式计算 X。',
 12:'也可以传入转置后的 A 和 B，并对本函数返回的结果进行转置，以求解转置后的方程组。',
 14:'允许 A 为非批量的 torch.sparse_csr_tensor，但仅在 left=True 时有效。',
 23:'如果矩阵 A 或批量 A 中的任一矩阵不可逆，则引发 RuntimeError。',
 },
 'generated/torch.linalg.lu_solve.html': {
  2:'令 K 为 R 或 C。此函数根据给定的 LU 分解，计算与 X ∈ K^{n×k} 相关的线性方程组解，其中 A ∈ K^{n×n}、B ∈ K^{n×k}，方程组为 AX = B。',
  4:'如果 left=False，则返回满足 XA = B 的矩阵 X。',
  5:'如果 adjoint=True 且 left=True，则根据 A 的 LU 分解求解 AᴴX = B；left=False 时情况类似。',
  6:'当 A 为复数矩阵时，Aᴴ 表示共轭转置；当 A 为实数矩阵时，表示转置。',
  7:'支持 float、double、cfloat 和 cdouble 输入，也支持矩阵批次；如果输入是矩阵批次，输出具有相同的批次维度。',
  8:'LU 张量的形状为 (*, n, n)（left=False 时为 (*, k, k)），其中 * 表示零个或多个批次维度，LU 来自 lu_factor()。',
  9:'pivots 张量的形状为 (*, n)（left=False 时为 (*, k)），其中 * 表示零个或多个批次维度，pivots 来自 lu_factor()。',
 },
 'generated/torch.linalg.lu.html': {
  4:'如果 pivot=False 且 A 位于 GPU 上，则计算不带选主元的 LU 分解：',
  5:'当 pivot=False 时，返回的矩阵 P 为空。如果不带选主元的 LU 分解中任意顺序主子式是奇异的，则 A 为奇异矩阵；此时输出矩阵可能包含 inf 或 NaN。',
  6:'支持 float、double、cfloat 和 cdouble 数据类型。也支持矩阵批次；如果 A 是矩阵批次，输出具有相同的批次维度。',
 },
 'generated/torch.linalg.qr.html': {
  6:'支持 float、double、cfloat 和 cdouble 数据类型。也支持矩阵批次；如果 A 是矩阵批次，输出具有相同的批次维度。',
  7:'参数 mode 用于选择完整或简化 QR 分解。如果 A 的形状为 (*, m, n)，令 k = min(m, n)。',
 17:'仅当 A 中每个矩阵的前 k 列线性无关时才支持梯度计算。如果不满足此条件，不会抛出错误，但生成的 QR 分解可能不正确，自动微分也可能失败或产生错误结果。',
 20:'包含两个张量的输出元组。如果为 None 则忽略。默认值为 None。',
 },
 'generated/torch.linalg.matrix_norm.html': {
  2:'如果 A 为复数张量，则计算 A.abs() 的范数。',
  3:'支持 float、double、cfloat 和 cdouble 输入。也支持批量矩阵：dim 指定的两个维度用于计算矩阵范数，其余维度视为批次维度；输出保留相同的批次维度。',
  4:'ord 定义要计算的矩阵范数，支持以下范数：',
 24:'A：具有两个或更多维度的张量。默认情况下，形状解释为 (*, m, n)，其中 * 表示零个或多个批次维度；也可以通过 dim 指定矩阵维度。',
 27:'如果设置为 True，则缩减的维度会保留在结果中，大小为 1。默认值为 False。',
 29:'如果指定 dtype，则在累加前将 x 转换为该数据类型。默认值为 None。',
 30:'返回实值张量，即使 A 是复数张量。',
 },
 'generated/torch.linalg.matrix_power.html': {
  1:'计算方阵的整数 n 次幂。',
  2:'支持 float、double、cfloat 和 cdouble 数据类型。也支持矩阵批次；如果 A 是矩阵批次，输出具有相同的批次维度。',
  3:'如果 n = 0，则返回与 A 形状相同的单位矩阵。如果 n 为负数，则返回每个矩阵的逆矩阵（如果可逆）并提升到 abs(n) 次幂。',
  5:'对于负指数，建议使用 torch.linalg.solve()。',
  8:'torch.linalg.solve() 使用数值稳定的算法计算 A^{-1} @ B。',
 12:'如果 n < 0 且矩阵 A 或批量矩阵中的任一矩阵不可逆，则引发 RuntimeError。',
 },
 'generated/torch.linalg.lstsq.html': {
  5:'driver 选择使用的后端函数。对于 CPU 输入，有效值为 gels、gelsy、gelsd 和 gelss。选择 CPU 驱动程序时可参考以下因素：',
  6:'如果 A 条件良好（条件数不大），或者可以接受一定的精度损失，可使用默认驱动程序。',
  8:'如果 A 满秩，可使用 gels（QR 分解）。',
  9:'如果 A 条件不佳，可使用 gelsd（三对角化约简和 SVD 分解）；遇到内存问题时可使用 gelss（完整 SVD 分解）。',
 12:'对于 CUDA 输入，唯一有效的驱动程序是 gels，它假设 A 满秩。',
 21:'此函数比单独计算 X = A.pinverse() @ B 更快且数值更稳定。',
 23:'rcond 可能在未来的 PyTorch 版本中改变。建议使用固定值，以避免破坏性变化。',
 26:'用于确定 A 的有效秩。如果 rcond=None，则将 rcond 设置为 A 的数据类型机器精度乘以 max(m, n)。默认值：None。',
 },
 'generated/torch.linalg.svd.html': {
  6:'支持 float、double、cfloat 和 cdouble 数据类型。也支持矩阵批次；如果 A 是矩阵批次，输出具有相同的批次维度。',
  9:'参数 full_matrices 用于选择完整 SVD（默认）或缩减 SVD。',
 10:'在使用 cuSOLVER 后端的 CUDA 上，可以通过 driver 参数选择计算 SVD 的算法；不同算法需要在精度和速度之间权衡。',
 11:'如果 A 条件良好（条件数不大），或者可以接受一定的精度损失，可使用 gesvdj。',
 13:'如果 A 很高或很宽（m >> n 或 m << n），可使用 gesvda 近似方法。',
 14:'如果 A 条件不佳或需要高精度，可使用 gesvd（基于 QR 分解）。',
 16:'None 以外的 driver 名称会发出一次性警告，但不会改变默认算法或禁用回退；无效名称（包括空输入时）会引发错误。',
 20:'返回的 full_matrices 结果并不唯一，也不是连续的。由于这种非唯一性，不同硬件和软件可能计算出不同的奇异向量；Vh[..., min(m, n):, :] 会被忽略，因为这些向量可以是相应子空间的任意基。',
 22:'仅当奇异值没有重复时，使用 U 或 Vh 的梯度才是稳定的。由于奇异向量不唯一，不同硬件和软件可能计算出不同结果。',
 23:'在实数情况下将 u_k、v_k 乘以 -1，或在复数情况下乘以 e^{iφ}（φ ∈ R），都会产生矩阵的另一组有效奇异向量。',
 33:'要使用的 cuSOLVER 方法名称。仅对 CUDA 输入有效，可选值为 None、gesvd、gesvdj 和 gesvda。默认值为 None；非 None 值需要 cuSOLVER/hipSOLVER 后端。',
 37:'即使 A 为复数，奇异值也会按降序排列。',
 38:'U 的列和 Vh 的行分别给出 A 的左奇异向量和右奇异向量。',
 },
 'generated/torch.linalg.svdvals.html': {
  2:'支持 float、double、cfloat 和 cdouble 数据类型。也支持矩阵批次；如果 A 是矩阵批次，输出具有相同的批次维度。',
 11:'要使用的 cuSOLVER 方法名称，仅对 CUDA 输入有效。可选值为 None、gesvd、gesvdj 和 gesvda。详情请参阅官方说明；None 以外的值需要 cuSOLVER/hipSOLVER 后端。',
 13:'返回实值张量，即使 A 是复数张量。',
 },
 'generated/torch.searchsorted.html': {
  1:'返回每个 values 元素应插入 sorted_sequence 的索引，使插入后序列仍保持有序。返回张量的大小与 values 相同。',
 17:'sorted_sequence：在最内层维度上包含单调递增序列的张量；如果提供 sorter，则该序列无需排序。未提供 sorter 时 PyTorch 不会验证排序条件，序列未排序时行为未定义。',
 20:'right：为 False 时返回第一个合适位置；为 True 时返回最后一个合适位置。side 参数具有相同作用且更推荐使用。',
 21:'side：与 right 作用相同但更推荐使用。“left”对应 right=False，“right”对应 right=True；如果 right=True 时设置为“left”，将引发错误。默认值为 None。',
 22:'out：输出张量（如果提供）。',
 },
 'generated/torch.hamming_window.html': {
  3:'输入 window_length 是控制返回窗口大小的正整数。periodic 标志决定是否从对称窗口中去掉最后一个重复值，使其可用于 torch.stft() 等周期窗口函数。periodic=True 时，实际的 N 为 window_length + 1，并且 torch.hamming_window(L, periodic=True) 等价于 torch.hamming_window(L + 1, periodic=False)[:-1]。',
 },
 'generated/torch.blackman_window.html': {
  3:'输入 window_length 是控制返回窗口大小的正整数。periodic 标志决定是否从对称窗口中去掉最后一个重复值，使其可用于 torch.stft() 等周期窗口函数。periodic=True 时，实际的 N 为 window_length + 1，并且 torch.blackman_window(L, periodic=True) 等价于 torch.blackman_window(L + 1, periodic=False)[:-1]。',
 },
 'generated/torch.hann_window.html': {
  3:'输入 window_length 是控制返回窗口大小的正整数。periodic 标志决定是否从对称窗口中去掉最后一个重复值，使其可用于 torch.stft() 等周期窗口函数。periodic=True 时，实际的 N 为 window_length + 1，并且 torch.hann_window(L, periodic=True) 等价于 torch.hann_window(L + 1, periodic=False)[:-1]。',
 },
 'generated/torch.sparse.sampled_addmm.html': {
  1:'在 input 的稀疏模式指定的位置计算 mat1 和 mat2 的矩阵乘积，并将稀疏矩阵 input 加到最终结果中。',
  3:'其中 spy(input) 在 input 的非零位置取值，在其他位置为 0；alpha 和 beta 是缩放因子。',
  5:'input 必须是稀疏 CSR 张量，mat1 和 mat2 必须是稠密张量。',
  9:'input 的缩放因子（β）。',
 },
 'generated/torch.nn.functional.scaled_grouped_mm.html': {
  3:'scale_recipe_a 和 scale_recipe_b 都是单一的 TensorWise 配方。每个 float32 缩放张量可以包含所有组共享的单个值，也可以在连续的一维张量中为每组提供一个值。两个输入必须是 float8_e4m3fn 或 float8_e5m2，且至少有一个输入为 float8_e4m3fn。最多支持 1024 个组。TensorWise 缩放要求 CUDA 13.4 或更高版本，并支持 bfloat16、float16 和 float32 输出。',
 4:'对于 float8_e4m3fn 输入，每个组单独存储缩放值；缩放布局和对齐要求必须满足官方定义。',
 5:'分组输出必须满足指定的维度与内存对齐要求，否则会触发设备断言。该配方需要对应版本的 cuBLASLt，并支持 bfloat16、float16 和 float32 输出。',
 17:'启用或禁用 Tensor Core 快速累加（仅限 Hopper 架构 GPU）。BlockWise1x128 和 BlockWise128x128 要求为 False；MSLK 配方和 ROCm 会忽略此标志。',
 },
 'generated/torch.atleast_2d.html': {
  1:'输入为零维张量时返回其二维视图；具有两个或更多维度的输入张量按原样返回。',
  2:'要转换为至少二维的张量或张量序列。',
 },
 'generated/torch.bartlett_window.html': {
  1:'window_length 是控制返回窗口大小的正整数。periodic 标志决定是否从对称窗口中去掉最后一个重复值，使其可作为 torch.stft() 等函数的周期窗口使用。因此，当 periodic=True 时，公式中的 N 实际为 window_length + 1。',
 },
 'generated/torch.bincount.html': {
  1:'分箱数量为 max(input) + 1（除非 input 为空，此时结果大小为 0）。如果指定 minlength，分箱数量至少为 minlength；当 input 为空时，返回大小为 minlength、元素全为 0 的张量。若 n 是位置 i 处的值，则 weights 已指定时 out[n] += weights[i]，否则 out[n] += 1。',
  4:'如果 input 非空，返回大小为 max(input) + 1 的张量；否则返回大小为 0 的张量。',
 },
 'generated/torch.bucketize.html': {
  1:'返回 input 所属的分箱索引，分箱边界由 boundaries 给出。返回张量与 input 形状相同。当 right=False（默认）时，左边界开区间；该行为与 numpy.digitize 相反。',
  7:'决定 boundaries 的比较方式，详见上表。',
  8:'如果提供 out，其大小必须与 input 相同。',
 },
 'generated/torch.eye.html': {
  6:'返回张量的期望数据类型。默认值：如果为 None，则使用全局默认数据类型（参见 torch.set_default_dtype()）。',
  8:'返回张量的目标设备。默认值：如果为 None，则使用默认张量类型的当前设备（参见 torch.set_default_device()）。对于 CPU 张量类型，device 为 CPU；对于 CUDA 张量类型，device 为 CUDA 设备。',
 },
 'generated/torch.Tensor.index_add_.html': {
  1:'按照 index 给出的顺序，将 alpha * source 累加到 self 的对应位置。例如，当 dim == 0、index[i] == j 且 alpha=-1 时，source 的第 i 行会从 self 的第 j 行中减去。',
  2:'source 的第 dim 维大小必须与 index 的长度相同（index 必须是一维向量），其余维度必须与 self 匹配，否则会引发错误。',
  9:'用于从中选择要累加到的 self 的索引张量，dtype 必须为 torch.int64 或 torch.int32。',
  },
 'generated/torch.Tensor.index_copy_.html': {
  1:'按照 index 给出的顺序，将 tensor 中的值复制到 self。比如当 dim == 0 且 index[i] == j 时，tensor 的第 i 行会复制到 self 的第 j 行。',
  2:'tensor 的第 dim 维大小必须与 index 的长度相同（index 必须是一维向量），其余维度必须与 self 匹配，否则会引发错误。',
  4:'如果 index 含有重复项，tensor 中的多个元素会被复制到 self。由于最后发生的复制操作决定结果，因此结果具有非确定性。',
  },
 'generated/torch.Tensor.index_fill_.html': {
  1:'按照 index 给出的顺序，将 self 中对应位置的元素填充为 value。',
  3:'要填充的 self 的索引张量。',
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
# Preserve the official 2.16 deprecation notes that the machine translation
# omitted from these two short API pages.
for page, needle in {
 'generated/torch.autograd.profiler.EnforceUnique.html':'如果某个键被重复看到',
 'generated/torch.autograd.profiler.load_nvprof.html':'打开 nvprof trace 文件',
}.items():
 path=ROOT/'site'/page; root=html.fromstring(path.read_text(encoding='utf8')); article=root.xpath('//article')[0]
 if not any('PyTorch 2.17' in ' '.join(n.itertext()) for n in article.xpath('.//p')):
  for n in article.xpath('.//p'):
   if needle in ' '.join(n.itertext()):
    import lxml.html
    note=lxml.html.Element('p'); note.text='自 PyTorch 2.17 起弃用。'; n.addnext(note); break
 path.write_bytes(html.tostring(root,encoding='utf8',doctype='<!DOCTYPE html>'))
print('fixed',len(FIXES),'pages')
