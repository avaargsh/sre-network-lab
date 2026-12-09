---
theme: default
title: "AI Infra Studio · GPU 与并行计算"
colorSchema: light
aspectRatio: 16/9
canvasWidth: 980
---

# AI Infra Studio

第一阶段：GPU 计算、资源预算与并行基础

8 讲 · 原理、手算、CPU 实验和证据

---

# 课程地图

- <Link to="lesson-01">01 GPU 架构与 SIMT</Link>
- <Link to="lesson-02">02 CUDA Kernel 与 Grid-stride Loop</Link>
- <Link to="lesson-03">03 HBM、Cache、Shared Memory 与访存合并</Link>
- <Link to="lesson-04">04 GEMM、算子融合与 Roofline</Link>
- <Link to="lesson-05">05 FP32、FP16、BF16、FP8 与量化边界</Link>
- <Link to="lesson-06">06 训练显存账本与 OOM 预算</Link>
- <Link to="lesson-07">07 DDP 数据并行与梯度归一化</Link>
- <Link to="lesson-08">08 TP 张量并行：行切分与列切分</Link>

---
routeAlias: lesson-01
---

# 01｜GPU 架构与 SIMT

> 为什么 64 个线程并不等于 64 个独立 GPU 核心？

- SM、线程块、warp、lane 分层
- 分支分歧与 lane-slot 浪费
- occupancy 不等于计算利用率

<!-- CPU 强调低延迟和复杂控制，GPU 强调大量并行工作与吞吐。以 NVIDIA CUDA 的 32-lane warp 为教学例子；其他设备的执行宽度须查硬件。分支分歧会使同组不同路径的 lane 不能同时参与同一条路径。下面用等长分支的抽象 lane-slot 计数，不是 cycle、实际 occupancy 或硬件利用率。occupancy 是驻留活跃 warp 与理论上限的比值，还受寄存器、shared memory、block 等约束。 -->

---

# 01｜实验与复述

Notebook：`notebooks/01-gpu-simt.ipynb`

改变分支分组与寄存器数量，解释 lane-slot 变化和驻留块上限为何不是实测性能。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：将相同分支集中在同一 warp 可减少抽象浪费；寄存器约束可能减少驻留块，但硬件调度、实际分配粒度和指令混合决定真实性能。 -->

---
routeAlias: lesson-02
---

# 02｜CUDA Kernel 与 Grid-stride Loop

> 怎样保证任意长度数组都恰好被处理一次？

- grid / block / thread 的索引
- 边界判断与 grid-stride loop
- host/device、异步 launch、同步

<!-- host 启动 kernel，grid 由 block 构成，block 内线程拥有 threadIdx；一维全局索引是 blockIdx.x * blockDim.x + threadIdx.x。grid-stride loop 使用 gridDim.x * blockDim.x 步长，在独立元素计算中无需跨线程同步。CPU 枚举索引仅验证覆盖和结果，不测 GPU 性能；CUDA launch 的异步语义和错误检查需另做设备实验。 -->

---

# 02｜实验与复述

Notebook：`notebooks/02-cuda-kernel-indexing.ipynb`

如果 stride 写成 blockDim.x 会怎样？用 visits 找出重复访问。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：多个 block 可能覆盖相同索引，导致重复写；边界检查只防越界，不保证独占覆盖。 -->

---
routeAlias: lesson-03
---

# 03｜HBM、Cache、Shared Memory 与访存合并

> 为什么相同 FLOPs 的访问模式会产生不同的内存流量？

- 内存层级和数据复用
- 相邻访问与跨步访问
- shared memory 与 bank conflict

<!-- 寄存器属于线程，shared memory 由 block 内线程协作使用，L1/L2 是缓存，global memory 通常位于设备显存。用 32-byte 对齐段模拟访问地址集合：每 lane 读 4 B，计算触及段数量。这里不是实际 GPU 事务计数；缓存命中、sector、写合并、bank conflict 和架构差异均需 profiler 测量。 -->

---

# 03｜实验与复述

Notebook：`notebooks/03-memory-hierarchy.ipynb`

改变 stride、起始偏移与元素大小；解释为什么连续访问未必只产生四段。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：起始地址不对齐会跨越额外段；实际硬件的访存事务与 cache 统计不能直接由这个抽象模型推断。 -->

---
routeAlias: lesson-04
---

# 04｜GEMM、算子融合与 Roofline

> 怎样判断一个算子理论上受带宽还是计算吞吐限制？

- 算术强度 FLOPs/byte
- 峰值算力与带宽上界
- 融合可减少中间结果读写

<!-- 用 FMA=2 FLOPs 计数，矩阵乘法 M×K 与 K×N 的工作量为 2MKN，假设 A/B 读一次、C 写一次（beta=0）时理论最小流量为 (MK+KN+MN)*bytes。Roofline 上界为 min(P_peak, BW*AI)，交点 AI=P_peak/BW。假设无复用损失，仅比较理论边界；实际 tile、缓存、布局、精度和 kernel overhead 会改变结果。 -->

---

# 04｜实验与复述

Notebook：`notebooks/04-gemm-roofline.ipynb`

固定 K，改变 M/N；比较 GEMV 和 GEMM，解释真实融合为什么不一定提升吞吐。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：较大的矩阵复用可提高算术强度；融合还可能增加寄存器压力、改变调度或降低可用并行度。 -->

---
routeAlias: lesson-05
---

# 05｜FP32、FP16、BF16、FP8 与量化边界

> 为什么 BF16 和 FP16 都是 16 位，却有不同的溢出与舍入表现？

- 指数范围和有效精度
- round-to-nearest-even
- 存储精度、累加精度、scale

<!-- FP32 是 8 位指数、23 位显式 fraction；FP16 是 5/10，BF16 是 8/7。FP8 存在不同格式（如 E4M3、E5M2），不能统一断言最大值、特殊值或舍入规则。下面使用 struct 实测 IEEE binary16 编解码，以及有限 FP32 值的 BF16 round-to-nearest-even 位级教学转换；不实现 FP8 算子或量化 kernel。 -->

---

# 05｜实验与复述

Notebook：`notebooks/05-numeric-formats.ipynb`

比较 1 附近和 1e4 附近的可表示间隔；说明 BF16 何时仍需 FP32 累加。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：间隔随指数变化；低位 fraction 的误差可能在长累加中积累，实际累加精度取决于算子及设备。 -->

---
routeAlias: lesson-06
---

# 06｜训练显存账本与 OOM 预算

> 为什么 BF16 权重只有 14 GB，训练 7B 模型却可能需要超过 100 GB？

- 权重、梯度、优化器状态分别计量
- 激活、通信和 allocator 余量
- OOM 需要实际峰值和阶段证据

<!-- 明确一个假设配置：2 B 权重 + 2 B 梯度 + 4 B FP32 master weight + 两份各 4 B Adam 状态，共 16 B/parameter。具体优化器和实现可能没有独立 master、梯度精度不同。激活、通信 buffer、allocator 和临时 workspace 另计；不能将参数账本误报为实测 peak。GB=10^9 B，GiB=2^30 B。 -->

---

# 06｜实验与复述

Notebook：`notebooks/06-training-memory.ipynb`

将梯度改为 FP32、移除 master weight 或增加序列长度预算，重新计算。为什么 TP=4 不能保证所有内存都除以四？

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：不同张量的复制、分片、激活与临时缓冲策略不同；需按 rank 分项计算并实际观察 peak。 -->

---
routeAlias: lesson-07
---

# 07｜DDP 数据并行与梯度归一化

> 当两个 rank 的有效样本数不同，直接平均 local mean gradient 对吗？

- 副本、数据分片、梯度同步
- local mean 与 global token/sample mean
- 真实 CPU Gloo 验证与 GPU 边界

<!-- 每个 rank 持有模型副本，DDP 同步梯度。以平方损失均值为例，正确全局均值梯度是各 rank 梯度和的总和 / 总样本数。等样本数时 local mean 再平均等价；不等时要修正 loss 缩放（假设标准 DDP 对梯度除以 world size）。Notebook 仅验证数学；配套 labs/ddp_cpu.py 使用两个真实 CPU Gloo 进程核验，不能据此推断 NCCL 或 GPU 性能。 -->

---

# 07｜实验与复述

Notebook：`notebooks/07-data-parallel.ipynb`

把 loss 除数改成有效 token 总数；梯度累积时应记录哪些分母？

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：应累计全局有效 token 数并确保所有 rank 使用相同分母；不同 microbatch 的均值不能无条件等权平均。 -->

---
routeAlias: lesson-08
---

# 08｜TP 张量并行：行切分与列切分

> 为什么同一个 Linear 可以分到不同设备上，结果仍与完整矩阵一致？

- 列切分、输出拼接
- 行切分、部分和归约
- bias 一次、布局和通信成本

<!-- 固定数学约定 Y=XW，W 为 input×output。沿 output 维切分，结果在输出维 concat；沿 input 维切分 X 和 W，各 rank 产生部分和，再 sum。PyTorch Linear.weight 存储为 output×input，命名需结合具体实现；bias 只加一次。本课 CPU 矩阵验证等价，不执行真实多 GPU collective。 -->

---

# 08｜实验与复述

Notebook：`notebooks/08-tensor-parallel.ipynb`

为什么 bias 不能在每个输入分片都加入？尝试使用非等长分片，并记录 concat/sum 的输出形状。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：对部分和做归约会重复累加 bias；通信模式由布局和后续算子决定，真实系统可能使用 reduce-scatter 或延迟 gather。 -->
