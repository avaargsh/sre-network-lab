---
theme: default
title: "AI Infra Studio · GPU、并行与推理平台"
colorSchema: light
aspectRatio: 16/9
canvasWidth: 980
---

# AI Infra Studio

GPU 计算、分布式训练、推理与平台治理

18 讲 · 原理、手算、CPU 实验和证据

---

# 课程地图（01–08）

- <Link to="lesson-01">01 GPU 架构与 SIMT</Link>
- <Link to="lesson-02">02 CUDA Kernel 与 Grid-stride Loop</Link>
- <Link to="lesson-03">03 HBM、Cache、Shared Memory 与访存合并</Link>
- <Link to="lesson-04">04 GEMM、算子融合与 Roofline</Link>
- <Link to="lesson-05">05 FP32、FP16、BF16、FP8 与量化边界</Link>
- <Link to="lesson-06">06 训练显存账本与 OOM 预算</Link>
- <Link to="lesson-07">07 DDP 数据并行与梯度归一化</Link>
- <Link to="lesson-08">08 TP 张量并行：行切分与列切分</Link>

---

# 课程地图（09–18）

<div class="grid grid-cols-2 gap-4">
<div>

- <Link to="lesson-09">09 PP 流水线并行与气泡</Link>
- <Link to="lesson-10">10 ZeRO 与 FSDP 状态分片</Link>
- <Link to="lesson-11">11 Collective 与 NCCL 通信模型</Link>
- <Link to="lesson-12">12 PCIe、NVLink、RDMA 与 RoCE</Link>
- <Link to="lesson-13">13 vLLM：Paged KV 与请求预算</Link>

</div>
<div>

- <Link to="lesson-14">14 SGLang：前缀复用与 Radix Cache</Link>
- <Link to="lesson-15">15 Kubernetes GPU Operator、Device Plugin 与 DRA</Link>
- <Link to="lesson-16">16 GPU 调度、多租户与容量账本</Link>
- <Link to="lesson-17">17 GPU 遥测、SLO 与性能排查</Link>
- <Link to="lesson-18">18 综合实战：推理平台发布与恢复门禁</Link>

</div>
</div>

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

---
routeAlias: lesson-09
---

# 09｜PP 流水线并行与气泡

> 为什么切成更多 stage 并不一定更快？

- stage 与 microbatch
- 空闲时隙与依赖
- GPipe/1F1B 的激活权衡

<!-- 等时长前向 pipeline 有 P 个 stage 和 M 个 microbatch，理想 makespan=P+M−1 个时隙，利用率 M/(P+M−1)。GPipe 的先前向后反向、1F1B 交替调度会影响激活驻留和通信；这里仅模拟前向依赖，不代表完整训练 schedule。 -->

---

# 09｜实验与复述

Notebook：`notebooks/09-pipeline-parallel.ipynb`

增加 microbatch 到 32，比较气泡，同时解释激活内存和 stage 不均衡。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：更多 microbatch 可摊薄填充/排空，但增加调度和激活管理压力；真实训练还依赖 backward 与通信。 -->

---
routeAlias: lesson-10
---

# 10｜ZeRO 与 FSDP 状态分片

> 为什么分片训练仍然可能发生 OOM？

- 状态分片与生命周期
- all-gather / reduce-scatter
- 持久字节不等于峰值

<!-- 沿用每参数 16 B 假设：权重 2、梯度 2、master 和 Adam 状态共 12。ZeRO-1 只分片优化器状态，ZeRO-2 再分片梯度，ZeRO-3 再分片权重。FSDP FULL_SHARD 概念上分片参数、梯度、优化器状态，但生命周期与实现不同；all-gather 的临时完整层、激活、padding 和 workspace 不计入持久账本。 -->

---

# 10｜实验与复述

Notebook：`notebooks/10-zero-fsdp.ipynb`

把 world 改为 4，并改变最大 layer；为什么只看平均每卡显存会误判？

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：层级 gather 的瞬态、激活与预取可能使某个 rank 峰值高于持久分片预算。 -->

---
routeAlias: lesson-11
---

# 11｜Collective 与 NCCL 通信模型

> AllReduce、AllGather 与 ReduceScatter 的输出有什么区别？

- 三种 collective 输出
- ring 字节预算
- rank 顺序与 shape 契约

<!-- AllReduce 每个 rank 获得归约后的完整向量，AllGather 拼接各 rank 的输入，ReduceScatter 归约后每个 rank 只保留一个分片。理想 ring all-reduce 每 rank 发送 2(P−1)/P × N 字节，接收量相同；忽略协议开销。Notebook 是数学模拟；配套 CPU Gloo lab 实测 broadcast、all_reduce、all_gather，不是 NCCL。 -->

---

# 11｜实验与复述

Notebook：`notebooks/11-collectives.ipynb`

比较 2 与 8 rank 的字节数；说明 why collective 顺序必须一致。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：参与者必须遵循相容的操作、顺序和 shape，否则可能等待或出错；真实带宽还取决于拓扑、算法与实现。 -->

---
routeAlias: lesson-12
---

# 12｜PCIe、NVLink、RDMA 与 RoCE

> 链路额定带宽为什么不等于应用有效带宽？

- 本机与跨机互连
- 串行传输时间模型
- 拥塞、拓扑和测量边界

<!-- PCIe/NVLink 是互连技术，RDMA 是远程内存访问机制，RoCE 是以太网上的 RDMA。用明确假设的单向有效 GB/s 和固定延迟估算串行路径：T=Σ(latency+bytes/BW)。不使用产品规格，不探测网络，也不模拟 PFC/ECN 实际行为。并发路径可能重叠，最慢链路和共享争用需要实测。 -->

---

# 12｜实验与复述

Notebook：`notebooks/12-fabric.ipynb`

改变消息大小；为什么小消息看 latency、大消息看 bandwidth？

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：启动延迟对小消息占比高；大消息受传输项和瓶颈链路影响。真实 RoCE 需要经授权的独立设备测试。 -->

---
routeAlias: lesson-13
---

# 13｜vLLM：Paged KV 与请求预算

> 为什么模型权重能装下却仍无法接纳更多请求？

- Prefill 与 Decode
- KV block 舍入与释放
- 资源不足时排队或拒绝

<!-- vLLM 的核心思路包括分块 KV 管理和迭代级调度。GQA 模型的理想 KV payload/token=2×layers×kv_heads×head_dim×dtype_bytes；按块向上取整。以下是简化单设备、无前缀共享的块账本，非 vLLM 调度器或 GPU 实测；不含额外 metadata、workspace 和实际 allocator。 -->

---

# 13｜实验与复述

Notebook：`notebooks/13-vllm-engine.ipynb`

加入最大生成 token 的预算，为什么不能只算 prompt？

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：Decode 会增长 KV；实际系统需要预留或按块增量申请，处理排队、抢占和取消释放。 -->

---
routeAlias: lesson-14
---

# 14｜SGLang：前缀复用与 Radix Cache

> 哪些请求可安全共享计算过的前缀？

- token 前缀而非文本相似
- 模型和租户命名空间
- 命中 token 数不等于实测 TTFT

<!-- RadixAttention 利用共享 token 前缀复用 KV；此处用逐 token trie 演示最长前缀与命名空间隔离，不实现压缩 radix tree、缓存淘汰或真实 SGLang。实际复用必须考虑模型、adapter、tokenizer、位置编码、租户隔离和缓存生命周期。 -->

---

# 14｜实验与复述

Notebook：`notebooks/14-sglang-engine.ipynb`

构造相同文本但不同 token IDs；说明缓存的引用计数、回收和隔离要求。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：共享必须基于实际 token 序列和完整兼容身份；命中不是输出缓存，也不能自动允许跨租户复用。 -->

---
routeAlias: lesson-15
---

# 15｜Kubernetes GPU Operator、Device Plugin 与 DRA

> 节点有卡、Pod 请求卡，为什么仍可能无法启动？

- 发现、健康、资源分配分层
- 设备身份与 claim 绑定
- 拒绝过期或不健康分配

<!-- Operator 管理驱动/设备插件等组件生命周期；传统 device plugin 宣告扩展资源，DRA 通过 ResourceClaim 等对象描述与分配设备。API 版本、驱动和调度特性随集群变化，必须核对目标版本。此处只校验合成的 inventory/claim/receipt，不创建 Kubernetes 对象、不模拟完整控制器。 -->

---

# 15｜实验与复述

Notebook：`notebooks/15-gpu-operator-dra.ipynb`

设备重启、节点失联时，控制面应怎样处理旧分配证据？

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：将观察状态与分配权威分开，未知状态不当作已释放；通过驱动和调度器重新对账。 -->

---
routeAlias: lesson-16
---

# 16｜GPU 调度、多租户与容量账本

> 多租户额度和物理容量如何同时守住？

- 物理容量与租户 quota
- 幂等申请与释放
- 未知状态保持占用

<!-- 配额是租户可用预算，物理容量是资源池上限；两者不是同一个概念。用内存单线程账本演示唯一 allocation ID、幂等、超额拒绝和释放；不实现真实并发事务、Kueue/DRA 调度或物理 GPU 隔离。未知分配不自动释放。 -->

---

# 16｜实验与复述

Notebook：`notebooks/16-gpu-scheduling.ipynb`

两个请求同时竞争最后一张卡时，为什么这个 Python 算例不能保证生产一致性？

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：需要权威事务、唯一键、锁或 CAS、对账和状态机；额度不代表显存隔离。 -->

---
routeAlias: lesson-17
---

# 17｜GPU 遥测、SLO 与性能排查

> 用户觉得慢，GPU 利用率高就说明模型慢吗？

- TTFT、TPOT、吞吐与错误
- 分位数及统计口径
- GPU 指标与请求关联

<!-- 端到端延迟应拆分 queue、prefill、decode、网络等；TTFT 从请求开始至首 token，TPOT 常按首 token 后的时间除以剩余输出 token 数，具体定义需固定。合成 trace 验证指标与 p95 nearest-rank；不调用真实 GPU exporter。错误、取消、单 token 和缺失数据需独立统计。 -->

---

# 17｜实验与复述

Notebook：`notebooks/17-gpu-observability.ipynb`

构造 queue 变长但 decode 不变的 trace，如何验证瓶颈？

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：看阶段耗时、请求长度、批量、队列、资源和错误的联合证据；单个 GPU utilization 或平均值不足。 -->

---
routeAlias: lesson-18
---

# 18｜综合实战：推理平台发布与恢复门禁

> 怎样证明候选模型服务可以发布，而不只是在测试中启动成功？

- 版本与证据完整性
- 质量、延迟与资源联合门禁
- 恢复需要独立验证

<!-- 将版本、资源、租户、质量和性能门禁串成最小离线验收。基线与候选均使用相同的合成负载和固定阈值，缺失、非有限值、错版本或失败一律 HOLD。此处不发真实流量、不接触生产、不实现部署或回滚控制器；真实实验须记录模型、镜像、驱动、框架、设备和负载身份。 -->

---

# 18｜实验与复述

Notebook：`notebooks/18-serving-capstone.ipynb`

设计真实压测的固定负载与停止条件；说明哪些证据不足以解除 HOLD。

**先预测，后验证；最后说明证据边界。**

<!-- 参考答案：独立环境验证真实流式请求、资源峰值、错误率、版本和恢复；模拟通过不等于可以部署。 -->
