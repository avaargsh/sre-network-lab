---
theme: default
title: "LLM Studio · 大语言模型原理与工程"
colorSchema: light
transition: fade
aspectRatio: 16/9
canvasWidth: 980
---

# LLM Studio

从 Tokenizer 到手写 GPT、预训练与推理工程

13 讲 · 原理、实验、口述、证据化验收

<!-- 开场：先修 Deep Learning Studio；所有训练都用小型 CPU 模型，不下载预训练权重。 -->

---

# 课程地图

<div class="grid grid-cols-2 gap-6">
<div>

- <Link to="lesson-01">01 Tokenizer：字符、字节与 Token ID</Link>
- <Link to="lesson-02">02 BPE：从字节词表学习子词</Link>
- <Link to="lesson-03">03 语料、去重、切分与序列 Packing</Link>
- <Link to="lesson-04">04 因果语言模型目标与 Perplexity</Link>
- <Link to="lesson-05">05 位置编码：绝对位置与 RoPE</Link>
- <Link to="lesson-06">06 手写 GPT：RMSNorm、RoPE、MHA 与 SwiGLU</Link>
- <Link to="lesson-07">07 综合实战：从零预训练 GPT</Link>

</div>
<div>

- <Link to="lesson-08">08 梯度累积与可恢复训练</Link>
- <Link to="lesson-09">09 解码：Greedy、Temperature、Top-k、Top-p</Link>
- <Link to="lesson-10">10 Prefill、Decode 与 KV Cache 一致性</Link>
- <Link to="lesson-11">11 推理资源账本：参数、KV、GQA 与量化</Link>
- <Link to="lesson-12">12 推理调度：静态批处理与连续批处理</Link>
- <Link to="lesson-13">13 LLM 评估：留出集、质量、拒答与延迟</Link>

</div>
</div>

---
routeAlias: lesson-01
---

# 01｜Tokenizer：字符、字节与 Token ID

> 中文、emoji 和英文的 token 数为什么不能用字符数代替？

- 文本 → UTF-8 字节 → 整数 ID → embedding
- 字节词表覆盖所有 UTF-8 文本；特殊 ID 必须独立
- 字符数、字节数与实际模型 token 数不同
- 检查完整 round-trip；不要静默丢失非法输入

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 01｜动手验证

打开 Notebook：`notebooks/01-tokenizer-bytes.ipynb`

**环境：Python 标准库**

比较 `é` 与 `e\u0301` 的字符/字节长度，检查 NFC 规范化会怎样改变它们。为什么 `<EOS>` 文本不是 EOS ID？

**一分钟复述：** token 是模型接口的离散符号，不是词或字符的同义词；可逆和特殊符号边界是首要契约。

<!-- 参考答案：前者是一个码点、2 字节，后者两个码点、3 字节；NFC 可将后者合成为前者。普通文本通过 UTF-8 编码，特殊 ID 256–258 不属于字节域。 -->

---
routeAlias: lesson-02
---

# 02｜BPE：从字节词表学习子词

> 如何把频繁出现的相邻 token 合并成更短的序列？

- 数相邻 pair，选择最高频 pair（固定平局规则）
- 为合并结果分配新 ID；训练顺序就是 merge rank
- 推理只能复用已训练规则，不能从测试文本重新学习
- 压缩与词表大小、边界策略之间有取舍

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 02｜动手验证

打开 Notebook：`notebooks/02-byte-pair-encoding.ipynb`

**环境：Python 标准库**

把语料改成中文合成短句，再试 unseen 文本。增加 merges 是否一定提升任意未知文档的压缩率？

**一分钟复述：** BPE 学到的是有序合并规则，分词器是训练产物的一部分。

<!-- 参考答案：不一定；合并降低训练语料长度，但未知数据的模式可能不同。UTF-8 字节级基础词表保持覆盖，词表增大也增加 embedding/LM head 参数。 -->

---
routeAlias: lesson-03
---

# 03｜语料、去重、切分与序列 Packing

> 为什么先切 token 再随机分 train/validation 会泄漏？

- 先按文档去重和划分，再 tokenize/packing
- 窗口 x 与 y 错位一个 token；padding 只用于对齐
- 跨文档预测可用 EOS 明示，也可隔离 attention/loss
- 测试集不参与 tokenizer 训练与调参

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 03｜动手验证

打开 Notebook：`notebooks/03-corpus-packing.ipynb`

**环境：Python 标准库**

将长度改成 4/8，比较有效 token 数。若要求文档之间完全独立，还需要修改哪里？

**一分钟复述：** 先确保数据边界，再讨论模型精度；EOS、padding 与 attention/loss mask 作用不同。

<!-- 参考答案：窗口总 padding 数不同，有效监督约为各文档字符字节数。除了 loss mask，attention mask 也必须限制到同一文档；位置编号常随文档重置。 -->

---
routeAlias: lesson-04
---

# 04｜因果语言模型目标与 Perplexity

> 模型为什么训练时同时预测多个位置，却不能看到未来？

- P(x₁…xₜ) = ∏ P(xᵢ | x₍&lt;ᵢ₎)
- 输入 x[:-1]，目标 x[1:]；causal mask 禁止未来信息
- 交叉熵是正确 target 的负 log 概率
- PPL = exp(有效 token 平均 NLL)，不同 tokenizer 不宜直接比

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 04｜动手验证

打开 Notebook：`notebooks/04-language-model-objective.ipynb`

**环境：Python 标准库**

令所有 logits 相同，观察 PPL；将 padding 的 logits 改为极端值，mask 后损失是否改变？

**一分钟复述：** 训练是对下一个 token 的条件概率建模；有效 token 计数决定损失统计口径。

<!-- 参考答案：均匀分布的交叉熵为 ln(V)，PPL=V；padding 未参与有效 token 求和，不改变损失。 -->

---
routeAlias: lesson-05
---

# 05｜位置编码：绝对位置与 RoPE

> 为什么注意力需要位置信息？旋转怎样让相对距离进入点积？

- 绝对位置 embedding 与 token embedding 相加
- RoPE 对 Q/K 的二维分量按位置旋转
- 旋转保范数；同频率 Q/K 点积依赖相对角度
- 位置索引及频率约定必须与训练一致

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 05｜动手验证

打开 Notebook：`notebooks/05-rotary-position.ipynb`

**环境：Python 标准库**

同时将 m 和 n 加 100，为什么点积保持？将位置差反向是否仍相同？

**一分钟复述：** RoPE 是对 Q/K 的位置相关旋转，不是给 V 加位置向量；缓存必须保留正确位置。

<!-- 参考答案：旋转正交且相同角度抵消；位差变号时分数一般不同，观察实验。 -->

---
routeAlias: lesson-06
---

# 06｜手写 GPT：RMSNorm、RoPE、MHA 与 SwiGLU

> 为什么 decoder-only Transformer 可以从 [B,T] token 输出 [B,T,V] logits？

- Embedding → N × pre-norm decoder block → final norm → LM head
- MHA：Q/K/V 分头，因果掩码，softmax 后聚合 V
- SwiGLU：SiLU(Wg·x) ⊙ Wu·x；残差保留信息
- 小方差初始化与权重共享；改写未来 token 验证因果性

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 06｜动手验证

打开 Notebook：`notebooks/06-gpt-from-scratch.ipynb`

**环境：CPU PyTorch**

令 heads=2，推导每头宽度和 KV 的形状。把条件 key_pos > query_pos 暂时改成全 False，因果断言还能通过吗？

**一分钟复述：** GPT 架构可以用张量形状、参数计数和反事实因果测试逐层核验。

<!-- 参考答案：头宽为 16，K/V 为 [2,2,4,16]。去掉因果掩码后早期 query 能读取后缀，改变未来 token 一般会改变早期 logits；恢复掩码后才正确。 -->

---
routeAlias: lesson-07
---

# 07｜综合实战：从零预训练 GPT

> 怎样证明损失下降而非只打印一个看似合理的生成结果？

- 固定合成文档与词表，独立验证窗口
- AdamW、梯度裁剪；统计 train/validation CE
- 逐 token greedy generation；记录基线与学习后结果
- 任务是周期序列，不代表真实语言能力

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 07｜动手验证

打开 Notebook：`notebooks/07-pretrain-tiny-gpt.ipynb`

**环境：CPU PyTorch**

保留 train/val 切分，将训练步数减少到 10 或关闭 RoPE，记录 CE 和生成。为什么不能用训练集成功推断真实语言能力？

**一分钟复述：** 预训练闭环必须同时有数据边界、真实梯度更新、验证损失与可重现生成。

<!-- 参考答案：局部规律极简单，甚至不一定需要位置；步数减少也可能学会规律。比较实际数值，不承诺某个消融必然变差。真实能力评估需独立、无泄漏的任务和样本。 -->

---
routeAlias: lesson-08
---

# 08｜梯度累积与可恢复训练

> 显存不足时，小 micro-batch 如何等效大 batch？中断后怎样继续？

- 累积 sum loss / 全部有效 token 数，而非均分 batch 均值
- optimizer.step 在累积完成后执行；裁剪/调度也按更新步
- checkpoint 保存参数、优化器、更新步、RNG 与数据位置
- 用 dropout + AdamW 验证中断恢复；仅加载自己可信的 checkpoint

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 08｜动手验证

打开 Notebook：`notebooks/08-gradient-accumulation-checkpoint.ipynb`

**环境：CPU PyTorch**

改为按每个 micro-batch 平均后再除以 2，比较梯度。去掉 RNG 恢复，比较带 Dropout 的第二步是否一致。

**一分钟复述：** 训练状态不仅是权重；有效 token 归一化和 checkpoint 恢复都有可验证的行为契约。

<!-- 参考答案：不同有效 token 数使错误权重不等价；恢复 RNG 是复现实验中 dropout mask 的必要条件。CPU 固定实验的逐位一致不等于所有 GPU 环境的保证。 -->

---
routeAlias: lesson-09
---

# 09｜解码：Greedy、Temperature、Top-k、Top-p

> 相同 prompt 为什么在不同解码参数下会生成不同文本？

- 训练输出 logits，推理决定怎样选下一个 ID
- temperature 修改相对概率，不改变排序；T=0 单独 greedy
- Top-k 固定候选数；Top-p 保留累计概率达阈值的最短前缀
- EOS / max_new_tokens 终止；随机种子不保证跨设备一致

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 09｜动手验证

打开 Notebook：`notebooks/09-decoding-strategies.ipynb`

**环境：Python 标准库**

试 p=0.1、k=1、temperature=2。为何 top-p 要包含刚刚越过阈值的 token？

**一分钟复述：** 解码控制从分布选 token 的方式，而不是再次训练权重；EOS 与长度上限必须明确。

<!-- 参考答案：否则保留质量可能不足 p；当最高概率一个 token 已达到 p，就只保留该 token。greedy / k=1 不产生采样多样性。 -->

---
routeAlias: lesson-10
---

# 10｜Prefill、Decode 与 KV Cache 一致性

> 为什么保存过去 K/V 能减少重复计算，却仍需要读完整上下文？

- Prefill 并行计算 prompt；decode 每步追加 token
- 每层存旋转后的 K 与 V；Q 每步重新计算
- query 位置必须使用已有 cache 长度做 offset
- 逐步/chunk decode logits 与完整因果前向必须一致

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 10｜动手验证

打开 Notebook：`notebooks/10-kv-cache.ipynb`

**环境：CPU PyTorch**

把 rope 的 offset 固定为 0；或将矩形因果 mask 改为仅 t×t 三角掩码，比较 chunk decode。为什么存在误差？

**一分钟复述：** 缓存优化首先要证明语义等价，不能只看 tokens/s。

<!-- 参考答案：新 token 的绝对位置不能重置；矩形 mask 对 [当前 query, 历史+当前 keys] 前缀必须对齐。错误会改变 logits 或引发 shape 错误。正确实现仍可能有正常浮点舍入误差。 -->

---
routeAlias: lesson-11
---

# 11｜推理资源账本：参数、KV、GQA 与量化

> 为什么 7B 参数能装下，不一定意味着长上下文批量推理也能装下？

- 权重近似 bytes = P × 每参数字节；不含量化元数据
- KV bytes = 2 × layers × batch × tokens × kv_heads × head_dim × dtype_bytes
- GQA/MQA 减少 KV heads，但 Q heads 可更多
- 量化有舍入、比例因子与算子开销；payload 不是峰值内存

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 11｜动手验证

打开 Notebook：`notebooks/11-inference-memory.ipynb`

**环境：Python 标准库**

将 batch 从 4 改为 16，估算 GQA KV；改为 8K context。8-bit 权重量化是否同时改变 KV 的字节数？

**一分钟复述：** 资源计算要区分权重、缓存和运行时开销；GiB 与 GB 不可混用。

<!-- 参考答案：batch 或上下文分别乘 4 或 2，KV 按比例增长。权重位宽不决定 KV dtype；需要单独配置或量化 KV。峰值内存需实测。 -->

---
routeAlias: lesson-12
---

# 12｜推理调度：静态批处理与连续批处理

> 长请求不结束，短请求只能等待下一批吗？

- TTFT = 首 token 时间 − 到达时间，E2E = 完成 − 到达
- TPOT = (完成 − 首 token)/(生成 token 数−1)
- 静态批：整批结束后接纳新请求；连续批：释放槽位即接纳
- 只做离散事件模型；真实系统要考虑 GPU kernel、带宽与排队

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 12｜动手验证

打开 Notebook：`notebooks/12-serving-scheduler.ipynb`

**环境：Python 标准库**

分别将 slots 改成 1、4，计算平均 TTFT 与 makespan。连续批是否必然使任意生产 workload 更快？

**一分钟复述：** 批处理是排队、执行与资源约束的结合，先定义时延指标，再比较策略。

<!-- 参考答案：1 个槽位时两种策略相同；槽位越多，本模型中排队越小。真实 GPU 并行工作成本不是固定常数，且 prefill/decode 可能互相争夺资源，因此必须用实际 trace 测吞吐和 tail latency。 -->

---
routeAlias: lesson-13
---

# 13｜LLM 评估：留出集、质量、拒答与延迟

> Perplexity 下降，是否意味着任务成功率、可靠性和服务质量都提高？

- 语言模型 PPL 与下游任务准确率是不同口径
- 固定任务样本、模型版本与解码配置；不在测试集调参
- 支持数据不足时的拒答，分开报告 coverage 与 accuracy
- 质量、TTFT、E2E、tokens/s、成本分别统计；样本量透明

<!-- 讲师：先让学习者预测结果并解释量纲，再运行实验。 -->

---

# 13｜动手验证

打开 Notebook：`notebooks/13-evaluation.ipynb`

**环境：Python 标准库**

令 candidate 全部拒答，比较 unsupported_abstain、coverage 和 answerable_accuracy。怎样为真实模型设计验收门槛？

**一分钟复述：** 多维评估区分正确、拒答、覆盖与服务表现；小型合成回归只提供可验证契约。

<!-- 参考答案：拒答率虽达 1，但可答准确率 0、coverage 0。按任务事先定义质量与延迟 gate、样本/版本/解码记录；用未参与调参的独立测试和误差分析，不把六条数据当统计显著性。 -->
