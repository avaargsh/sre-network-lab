---
theme: default
title: "Post-Training Studio · 大模型后训练"
colorSchema: light
transition: fade
aspectRatio: 16/9
canvasWidth: 980
---

# Post-Training Studio

从指令微调到偏好优化、在线强化学习及评估门禁

12 讲 · 原理、手算、真实 CPU 更新、口述

<!-- 讲师：预训练模型提供初始能力；后训练改变策略分布，仍需独立评估。全部算例为合成任务。 -->

---

# 课程地图

<div class="grid grid-cols-2 gap-6">
<div>

- <Link to="lesson-01">01 指令数据：Chat Template 与监督掩码</Link>
- <Link to="lesson-02">02 SFT：助手响应的掩码监督训练</Link>
- <Link to="lesson-03">03 LoRA：低秩更新、冻结与合并</Link>
- <Link to="lesson-04">04 QLoRA：4-bit 基座、反量化与精度边界</Link>
- <Link to="lesson-05">05 偏好数据与 Bradley–Terry 奖励模型</Link>
- <Link to="lesson-06">06 DPO：参考策略与直接偏好优化</Link>

</div>
<div>

- <Link to="lesson-07">07 在线 RL：Rollout、Reward 与 REINFORCE</Link>
- <Link to="lesson-08">08 PPO：优势估计、重要性比率与裁剪</Link>
- <Link to="lesson-09">09 GRPO：同 Prompt 组内优势与 KL</Link>
- <Link to="lesson-10">10 手写 GRPO：在线 Rollout 与真实策略更新</Link>
- <Link to="lesson-11">11 Rollout 工程：策略版本、完整组与可验证奖励</Link>
- <Link to="lesson-12">12 后训练验收：奖励、独立评估、回归与发布门禁</Link>

</div>
</div>

---
routeAlias: lesson-01
---

# 01｜指令数据：Chat Template 与监督掩码

> 为什么聊天模型不能把用户问题和助手回答同样计入监督损失？

- 预训练学 next-token；SFT 在指令/回答格式上学习
- role/template/token ID 必须与模型版本一致
- shift 后仅监督助手回答与结束符；padding 为 ignore
- 按任务族切分，模板版本、来源和脱敏规则可追溯

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 01｜动手验证

打开 Notebook：`notebooks/01-instruction-data.ipynb`

**环境：Python 标准库**

删去 shift 或把 USER 的 body 也监督，检查有效标签序列。为什么截断样本需要明确策略？

**一分钟复述：** SFT 的第一步是正确地构造输入、目标及监督边界，而不是盲目运行训练器。

<!-- 参考答案：mask 与目标应对齐，assistant role 位置预测助手首 token；错误 shift 会学习复制或错位预测。截断可能丢掉 EOS 或全部监督目标。 -->

---
routeAlias: lesson-02
---

# 02｜SFT：助手响应的掩码监督训练

> 怎样证明模型学会了指令响应，而不是记住 padding 或用户 token？

- 监督目标是助手 token 的条件 log likelihood
- 按有效目标数归一化 CE；ignore_index 排除 prompt
- 先验证正确标签，再真实 optimizer.step
- 固定留出模板长度，比较响应准确率和 CE

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 02｜动手验证

打开 Notebook：`notebooks/02-supervised-finetuning.ipynb`

**环境：CPU PyTorch**

把所有非 PAD token 都设为训练目标，比较助手 CE 的统计口径；如何正确比较两种目标？

**一分钟复述：** SFT 真实更新模型参数，但必须用一致的任务和目标掩码评估它。

<!-- 参考答案：训练 loss 的分母/目标集合不同，不能直接比较。用同一个验证集和助手掩码对两模型评估。 -->

---
routeAlias: lesson-03
---

# 03｜LoRA：低秩更新、冻结与合并

> 为何训练少量参数也能改变大矩阵的变换？

- W_eff = W₀ + (α/r)BA；rank 限制更新子空间
- 冻结 W₀，只训练 A/B；B=0 时初始等价
- 参数量 r(din+dout)，而非 din×dout
- 训练后 merge 与 adapter 前向数值一致

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 03｜动手验证

打开 Notebook：`notebooks/03-lora.ipynb`

**环境：CPU PyTorch**

令 r=1，重复拟合秩 2 的目标，为什么可能有不可消除误差？为什么不能训练时每一步都 merge？

**一分钟复述：** LoRA 是低秩可训练增量；冻结和合并一致性都要验证。

<!-- 参考答案：秩 1 更新表达力受限；merge 用于部署或导出，重复合并会重复加更新且破坏冻结基础权重。 -->

---
routeAlias: lesson-04
---

# 04｜QLoRA：4-bit 基座、反量化与精度边界

> 冻结基座权重后，低位保存是否等于低位计算？

- 量化存储与计算 dtype 是两件事
- 分块 scale、4-bit code、反量化；元数据有额外成本
- QLoRA 使用 NF4、双重量化等；本课只模拟均匀 INT4
- 冻结量化基座，训练独立高精度 adapter

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 04｜动手验证

打开 Notebook：`notebooks/04-qlora-concepts.ipynb`

**环境：Python 标准库**

将一项改为异常大值，观察其他数的量化误差。将每组缩小，scale 数和误差会如何变化？

**一分钟复述：** 明确量化方案、计算精度、元数据与实际算子，才能解释 QLoRA 的资源收益。

<!-- 参考答案：离群值可能使同组步长增大；细粒度分组可能改善精度但增加 scale 开销。测量真实精度和显存，而非仅用 4 位乘参数。 -->

---
routeAlias: lesson-05
---

# 05｜偏好数据与 Bradley–Terry 奖励模型

> 为什么偏好样本通常是同一 prompt 下的 chosen/rejected？

- 偏好对必须共享 prompt 和评价标准
- P(chosen＞rejected) = sigmoid(r₊−r₋)
- 训练奖励差值的负 log likelihood；奖励绝对值不唯一
- 模型可能学到捷径，须用对抗样本和独立比较校验

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 05｜动手验证

打开 Notebook：`notebooks/05-reward-model.ipynb`

**环境：CPU PyTorch**

把所有 chosen 都设为更长，训练后再用长度反转的留出集。为什么不能把训练准确率直接当奖励可靠性？

**一分钟复述：** 奖励模型学习的是相对偏好；数据选择、校准和泛化比单个 loss 更重要。

<!-- 参考答案：训练可能把长度当捷径；必须独立验证正确性、长度扰动、拒答等行为。奖励模型不是客观真理。 -->

---
routeAlias: lesson-06
---

# 06｜DPO：参考策略与直接偏好优化

> 不显式训练奖励模型，怎样利用 chosen/rejected 改变策略？

- 策略和冻结参考的 chosen/rejected log-prob 差
- DPO loss = −logσ(β·偏好 log-ratio 差)
- 序列 log-prob 为响应 token 的和；prompt 不计入
- 验证参考不变、偏好概率变化；非真实语言模型

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 06｜动手验证

打开 Notebook：`notebooks/06-dpo.ipynb`

**环境：CPU PyTorch**

交换 chosen/rejected，再训练并预测概率方向。改变 β 后，为什么仍应测量实际 KL 和任务质量？

**一分钟复述：** DPO 直接从偏好对优化相对参考的 log-ratio；仍需要独立评估。

<!-- 参考答案：交换标签会改变梯度方向；β 只改变目标温度和相对参考的尺度，实际 KL 与样本、优化器和训练步数相关。 -->

---
routeAlias: lesson-07
---

# 07｜在线 RL：Rollout、Reward 与 REINFORCE

> 梯度不能穿过离散采样，为什么仍可训练生成策略？

- rollout 从策略采样；reward 来自环境或评分器
- ∇J = E[R∇logπ(a|s)]；不是对奖励求梯度
- 与动作无关的 baseline 不改变理论期望
- 小样本方差、探索、采样策略和目标分布须记录

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 07｜动手验证

打开 Notebook：`notebooks/07-policy-gradient.ipynb`

**环境：Python 标准库**

改变 theta，计算 baseline 对方差的效果。为什么任意 baseline 并不保证降低每个问题的方差？

**一分钟复述：** 策略梯度通过已采样动作的 log-prob 传递奖励信息；baseline 用于方差控制。

<!-- 参考答案：期望不变依赖 baseline 不随采样动作变化；方差取决于 reward、score 和 baseline 的联合分布，需实际测量。 -->

---
routeAlias: lesson-08
---

# 08｜PPO：优势估计、重要性比率与裁剪

> 为什么不能无限提高高奖励动作的概率？

- GAE：δₜ = rₜ+γVₜ₊₁−Vₜ；反向加权求 advantage
- ratio = exp(logπnew−logπold)，old 固定
- PPO 最大化 min(ratio·A,clip(ratio)·A)
- 负 advantage 的裁剪方向不同，clip 非硬 KL 约束

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 08｜动手验证

打开 Notebook：`notebooks/08-ppo-gae.ipynb`

**环境：Python 标准库**

将 ε 改为 0.1；比较正负优势下四个边界。为什么 KL 还要单独监控？

**一分钟复述：** PPO 的关键是旧策略、优势和有符号裁剪共同构成代理目标。

<!-- 参考答案：裁剪的是样本代理目标，不是直接约束整个概率分布或参数距离，尤其多步训练/未采样动作仍可漂移。 -->

---
routeAlias: lesson-09
---

# 09｜GRPO：同 Prompt 组内优势与 KL

> 没有 critic，怎样让同一问题的多个回答互相比较？

- 同一 prompt 采 G 个响应，奖励组内标准化
- Aᵢ=(rᵢ−mean)/(std+ε)；相同奖励组无相对信号
- token ratio 与 PPO 式裁剪；KL 约束参考
- 区分 old rollout policy、current policy、fixed reference

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 09｜动手验证

打开 Notebook：`notebooks/09-grpo-objective.ipynb`

**环境：Python 标准库**

比较 [0,0,0,1] 与 [0,1,1,1]，预测相对优势；若多个组奖励全相同，能否宣称训练已收敛？

**一分钟复述：** GRPO 用组内相对奖赏替代 critic 的估计方式，但仍需参考、采样和归一化契约。

<!-- 参考答案：孤立高/低分样本优势绝对值更大；零优势可能是奖励过稀、缺少探索或尺度问题，不代表总体收敛。 -->

---
routeAlias: lesson-10
---

# 10｜手写 GRPO：在线 Rollout 与真实策略更新

> 如何把 reward、group advantage、ratio 和 KL 组合成一个可训练闭环？

- 两个 prompt、四个动作，按旧策略各生成一组候选
- 可验证 reward；组内标准化且 detach
- 多 epoch 固定旧 log-prob，更新 current；冻结 reference
- 测量成功动作概率与实际 KL；仅单 token bandit

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 10｜动手验证

打开 Notebook：`notebooks/10-grpo-training.ipynb`

**环境：CPU PyTorch**

将 G 改为 2 或 reward 设置为常数，观察零方差组、概率及 KL。为什么固定 reward 可能被策略利用？

**一分钟复述：** 在线 GRPO 要严格区分采样旧策略、参考策略、训练策略与独立评估。

<!-- 参考答案：G 较小更容易同分；全同分时无相对梯度，只余 KL 等项；错误设计的 reward 可被策略钻空子，必须在独立规则/任务上验证。 -->

---
routeAlias: lesson-11
---

# 11｜Rollout 工程：策略版本、完整组与可验证奖励

> 训练 worker 与 rollout worker 不同步，会怎样污染优势估计？

- 记录 prompt/group/sample ID、policy version、old log-prob
- 同组完整、无重复、不混旧策略；缺失组失败关闭
- 奖励函数版本与响应 mask 一起记录
- 失败与重试须幂等；物理 GPU 和分布式框架后续实践

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 11｜动手验证

打开 Notebook：`notebooks/11-rollout-contract.ipynb`

**环境：Python 标准库**

新增 response mask 和 EOS 校验；允许重试时如何避免重复计入样本？

**一分钟复述：** 训练结果的可靠性首先依赖 rollout 元数据和奖励计算一致。

<!-- 参考答案：分别记录 token/log-prob/mask 对齐契约；以 policy/run/group/sample ID 为幂等键，重试重复记录不能增加组样本数。 -->

---
routeAlias: lesson-12
---

# 12｜后训练验收：奖励、独立评估、回归与发布门禁

> 在线奖励越来越高，为什么仍可能不适合发布？

- 训练 reward 与独立任务指标分离
- 记录准确率、拒答、格式遵从、长度、KL、回归
- 先冻结测试集/门槛；按同样配置做成对比较
- 任何关键门禁失败均 HOLD；发布后还需真实服务验证

<!-- 讲师：先画出数据到目标再到更新的路径，先预测实验结果。 -->

---

# 12｜动手验证

打开 Notebook：`notebooks/12-evaluation-gates.ipynb`

**环境：Python 标准库**

构造更高准确率、零退化、格式正确且长度预算通过的候选。给出独立评估失效时的处理方案。

**一分钟复述：** 后训练的最终目标不是最大化一个 reward，而是达到预先明确的独立质量和工程门槛。

<!-- 参考答案：保持固定任务集和门槛，缺数据或评估失败不发布；收集失败样本并在开发集改进，再用未触及的测试集验收。 -->
