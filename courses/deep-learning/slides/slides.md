---
theme: default
title: "Deep Learning Studio · 深度学习基础课"
colorSchema: light
transition: fade
aspectRatio: 16/9
canvasWidth: 980
---

# Deep Learning Studio

从一个神经元到可训练的 Tiny Decoder

16 讲 · 原理、手算、Notebook、复述

<!-- 开场：学会解释输入、计算、输出和验证，而不只是背术语。所有实验使用合成数据。 -->

---

# 课程地图

<div class="grid grid-cols-2 gap-6">
<div>

- <Link to="lesson-01">01 感知机与神经元</Link>
- <Link to="lesson-02">02 激活函数：Sigmoid、ReLU、GELU、SiLU</Link>
- <Link to="lesson-03">03 多层感知机与 XOR</Link>
- <Link to="lesson-04">04 损失函数、Softmax 与交叉熵</Link>
- <Link to="lesson-05">05 计算图与最小自动微分引擎</Link>
- <Link to="lesson-06">06 反向传播与数值梯度校验</Link>
- <Link to="lesson-07">07 SGD、Momentum、Adam 与 AdamW</Link>
- <Link to="lesson-08">08 权重初始化与梯度消失/爆炸</Link>

</div>
<div>

- <Link to="lesson-09">09 BatchNorm、LayerNorm 与 RMSNorm</Link>
- <Link to="lesson-10">10 Dropout、权重衰减与过拟合</Link>
- <Link to="lesson-11">11 卷积神经网络：卷积、池化与特征图</Link>
- <Link to="lesson-12">12 序列模型：RNN、LSTM 与 GRU</Link>
- <Link to="lesson-13">13 注意力机制：Q、K、V 与因果掩码</Link>
- <Link to="lesson-14">14 Transformer Block：多头、残差、FFN</Link>
- <Link to="lesson-15">15 PyTorch 工程：Dataset、DataLoader 与训练验证</Link>
- <Link to="lesson-16">16 综合实战：从零训练 Tiny Decoder Language Model</Link>

</div>
</div>

---
routeAlias: lesson-01
---

# 01｜感知机与神经元

> 两条告警特征能否用一条直线区分故障与正常？

- 神经元：z = w·x+b；阈值产生类别
- 权重决定方向，偏置移动边界
- 错误时更新：w ← w + η(y−ŷ)x
- AND 可分；XOR 需要非线性

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 01｜动手验证

打开 Notebook：`notebooks/01-perceptron.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

把 AND 标签改为 XOR，观察误分类；再画出四点位置，解释单条直线的限制。

**一分钟复述：** 感知机用点积和阈值划分空间，线性可分是关键。

<!-- 参考答案：XOR 的两个类别交错分布，不能用单一线性边界分开，不能将有限轮失败直接当成数学证明；几何上两类别凸包交叉。 -->


---
routeAlias: lesson-02
---

# 02｜激活函数：Sigmoid、ReLU、GELU、SiLU

> 为什么叠加十层没有激活的线性层仍然是线性的？

- 没有非线性，多层仍可合为一个仿射层
- Sigmoid/Tanh：饱和区梯度小
- ReLU：正区线性，负区零梯度
- GELU/SiLU：平滑门控，常用于现代网络

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 02｜动手验证

打开 Notebook：`notebooks/02-activations.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

增加 tanh 输出与导数，比较 x=0、10 时 Sigmoid 的梯度。

**一分钟复述：** 非线性扩展表达能力；激活的梯度形状也影响训练。

<!-- 参考答案：Sigmoid 在 0 的导数 0.25，在 10 接近 0；tanh 在 0 导数 1，极端同样饱和。 -->


---
routeAlias: lesson-03
---

# 03｜多层感知机与 XOR

> 一条直线不能分 XOR，增加隐藏层为什么就能解决？

- 2→4→1：共 17 个参数
- 前向得到隐藏特征和预测概率
- BCE+Sigmoid 的 logit 梯度为 p−y
- XOR 训练：四点正确，不等于泛化

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 03｜动手验证

打开 Notebook：`notebooks/03-mlp.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

将隐藏层改为 1 个单元（同步修改循环维度），多试几种初始化；与 4 单元的结果对比。

**一分钟复述：** 隐藏层通过非线性构造新特征，梯度由输出向输入传播。

<!-- 参考答案：单个 sigmoid 隐藏单元再接单个 sigmoid 输出仍只能形成线性分界，不能表达完整 XOR。固定种子下本实验仅证明训练点拟合。 -->


---
routeAlias: lesson-04
---

# 04｜损失函数、Softmax 与交叉熵

> 模型自信地给出错误答案，为什么交叉熵惩罚更大？

- MSE：回归；BCE/CE：分类
- Softmax 归一化：分母是所有类别 exp 之和
- CE = LogSumExp(z) − z_y
- 先减最大 logit，避免指数溢出

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 04｜动手验证

打开 Notebook：`notebooks/04-losses.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

所有 logits 同时加 1000，预测概率及交叉熵是否变化；将标签换成 2。

**一分钟复述：** 损失定义学习目标，稳定 Softmax 与 logit 形式使梯度更可靠。

<!-- 参考答案：Softmax 与交叉熵对统一平移不变；标签 2 的概率较小，CE 较大。 -->


---
routeAlias: lesson-05
---

# 05｜计算图与最小自动微分引擎

> 框架为什么能在调用 backward 后自动得到所有权重的梯度？

- 计算图保存操作与依赖
- 输出梯度设为 1
- 逆拓扑传播局部导数，累加多路梯度
- 共享节点的梯度用 +=，不能覆盖

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 05｜动手验证

打开 Notebook：`notebooks/05-autodiff.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

把 y 改成 u+u*u，手算 a、b 的梯度，并检查自动微分结果。

**一分钟复述：** 自动微分不是数值差分，它使用计算图、逆拓扑顺序和链式法则。

<!-- 参考答案：u=8，dy/du=17，所以 dy/da=68，dy/db=34；共享节点 u 的梯度由两条分支累加。 -->


---
routeAlias: lesson-06
---

# 06｜反向传播与数值梯度校验

> 手写反传代码出现符号错误，该怎么证明梯度是否正确？

- 输出误差 e = ŷ−y
- 乘局部导数向前层传递
- 中心差分独立检验每个参数
- 梯度正确 ≠ 任意学习率都下降

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 06｜动手验证

打开 Notebook：`notebooks/06-backpropagation.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

将学习率从 0.05 改为 100，先预测损失，再运行；尝试 epsilon=1e-12 并观察误差。

**一分钟复述：** 链式法则给出解析梯度，数值差分只作为独立验证。

<!-- 参考答案：过大学习率可能跨过低损失区；极小 epsilon 易受舍入误差影响。梯度正确不代表任意步长都下降。 -->


---
routeAlias: lesson-07
---

# 07｜SGD、Momentum、Adam 与 AdamW

> 梯度已经知道了，为什么 Adam 和 SGD 的更新轨迹不同？

- SGD 直接使用梯度；Momentum 积累方向
- Adam 维护 m/v 并进行偏差校正
- AdamW 把 weight decay 与梯度计算解耦
- 同目标、同起点比较损失和稳定性

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 07｜动手验证

打开 Notebook：`notebooks/07-optimizers.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

尝试学习率 0.2，比较二次目标的轨迹；将 AdamW 衰减 λ 设为 0，理论上会退化为什么？

**一分钟复述：** 优化器利用梯度及其历史，AdamW 还独立施加权重衰减。

<!-- 参考答案：大步长可能导致 SGD 不稳定；λ=0 时 AdamW 的解耦项消失，其他参数相同则等同 Adam。 -->


---
routeAlias: lesson-08
---

# 08｜权重初始化与梯度消失/爆炸

> 为什么多层网络全零初始化或者权重过大会训练失败？

- 零/相同权重可能导致神经元对称
- Xavier：var=2/(fan_in+fan_out)
- He：var=2/fan_in（ReLU）
- 观察深度上的激活和梯度统计

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 08｜动手验证

打开 Notebook：`notebooks/08-initialization.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

改变 fan_in；使用正确的方差缩放与固定 std=0.01 比较。

**一分钟复述：** 初始化塑造信号与梯度的初始规模，并打破对称性。

<!-- 参考答案：固定 std 随 fan_in 变化会改变输出量级；按 fan_in 缩放能近似稳定二阶矩，真实训练仍应检查统计值。 -->


---
routeAlias: lesson-09
---

# 09｜BatchNorm、LayerNorm 与 RMSNorm

> 归一化到底是对一批样本，还是对一个 token 的各维特征？

- BN：按批统计每个特征，推理用运行统计
- LN：按样本/Token 的特征统计
- RMSNorm：不减均值，只按 RMS 缩放
- 用轴、均值和平方均值检验实现

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 09｜动手验证

打开 Notebook：`notebooks/09-normalization.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

将第一行加 10，比较第一行 LayerNorm 与 RMSNorm 的变化；增加第三行并观察第一行 BN 输出。

**一分钟复述：** 先明确统计维度与训练/推理状态，再选择归一化。

<!-- 参考答案：LN 对样本内统一平移不敏感；RMSNorm 会变化。BN 训练统计随 batch 其他样本变化，推理统计另行处理。 -->


---
routeAlias: lesson-10
---

# 10｜Dropout、权重衰减与过拟合

> 训练时随机关闭一部分神经元，推理时为什么不能也随意关掉？

- 训练随机屏蔽，保留激活乘 1/(1−p)
- 推理关闭 Dropout，保持全量激活
- L2：惩罚大参数；AdamW：解耦衰减
- 验证必须隔离，正则并非越大越好

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 10｜动手验证

打开 Notebook：`notebooks/10-regularization.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

把 p 改成 0.8（总样本增加以减少 MC 误差），观察单次输出波动；再用干净训练样本解释正则并非越强越好。

**一分钟复述：** Dropout 在训练期随机化，权重惩罚约束模型；泛化须用独立数据验证。

<!-- 参考答案：保留率越低，保留者放大越多，波动增大。干净数据本已准确时，过大的惩罚可能引入偏差。 -->


---
routeAlias: lesson-11
---

# 11｜卷积神经网络：卷积、池化与特征图

> 检测一条竖直边缘，为何不需要每个像素使用完全独立的权重？

- 互相关：局部滑窗乘加
- 共享权重，参数量与图像尺寸解耦
- 尺寸由核、步长、padding、dilation 决定
- Pooling 压缩空间，可能丢定位信息

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 11｜动手验证

打开 Notebook：`notebooks/11-convolution.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

将图像左右翻转，输出边缘符号如何变化？用 stride=2 计算输出尺寸与实际特征。

**一分钟复述：** 卷积共享局部检测器，池化减少分辨率，但保留信息与位置之间有取舍。

<!-- 参考答案：亮到暗的边缘变成负值；stride=2 时输出宽高为 2，本例可能跳过中央强边缘，说明步长影响空间信息。 -->


---
routeAlias: lesson-12
---

# 12｜序列模型：RNN、LSTM 与 GRU

> 处理时序数据，一个隐藏状态如何记住之前的输入？

- RNN：上一状态与当前输入共同决定 h_t
- LSTM：遗忘、输入、输出门管理 cell
- GRU：更新门和重置门简化状态
- BPTT 的长链仍可能存在梯度问题

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 12｜动手验证

打开 Notebook：`notebooks/12-recurrent.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

把遗忘门从 0.95 改为 0.1，预测细胞状态在四个零输入后变化；改变 GRU 更新门。

**一分钟复述：** 循环状态传递历史，门控控制保留与更新；不是对长序列的万能记忆。

<!-- 参考答案：细胞状态变为 tanh(1)×0.1^4，记忆快速消失。更新门越大（本约定）越依赖新候选状态。 -->


---
routeAlias: lesson-13
---

# 13｜注意力机制：Q、K、V 与因果掩码

> 同一个词出现在不同句子中，怎样根据当前上下文选择相关信息？

- Q/K 计算相似度，V 提供信息
- scaled logits = QKᵀ / √d_k
- Softmax 沿 key 轴；每行和为 1
- Causal mask 阻止未来 token 泄漏

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 13｜动手验证

打开 Notebook：`notebooks/13-attention.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

将第二个 query 改为 [10,0]，观察前两个 key 的权重；禁用 causal mask，再改最后一个 value。

**一分钟复述：** 注意力将查询与键匹配，归一化后加权 Value；掩码约束可见信息。

<!-- 参考答案：第二个 query 更偏向第一个 key；关闭 mask 后前缀输出可能受到未来 value 影响。 -->


---
routeAlias: lesson-14
---

# 14｜Transformer Block：多头、残差、FFN

> 从 Attention 的输出到下一层 Transformer，信息经过哪些步骤？

- PreNorm：x + MHA(LN(x))
- FFN：扩张 → 非线性 → 缩回，再加残差
- 多头拆分 d_model，拼接后投影
- 位置编码、因果约束及 O(T²d) 注意力

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 14｜动手验证

打开 Notebook：`notebooks/14-transformer.ipynb`

**环境：Python 标准库**

预测 → 运行 → 修改 → 解释

去掉第二个残差或改变位置向量，观察输出；解释为什么本实验不是完整可训练模型。

**一分钟复述：** Transformer 以多头混合 token 信息、FFN 变换每个 token、残差和归一化稳定堆叠。

<!-- 参考答案：残差影响输出和梯度路径；位置改变输入表示。示例 Q/K/V 投影固定且没有训练，完整模型需要可学习参数及损失反传。 -->


---
routeAlias: lesson-15
---

# 15｜PyTorch 工程：Dataset、DataLoader 与训练验证

> 一段训练循环怎样组织数据、前向、梯度与验证，才能避免把训练误差当作泛化？

- Dataset → DataLoader → Module
- 训练：清梯度 → 前向 → loss → backward → step
- 验证：eval() + no_grad()，用独立数据
- CPU 合成数据，验证 MSE 与权重断言

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 15｜动手验证

打开 Notebook：`notebooks/15-pytorch-training.ipynb`

**环境：CPU PyTorch 2.6.0**

预测 → 运行 → 修改 → 解释

删除 zero_grad 后用不同学习率重复实验并解释梯度累计；增加噪声后观察独立验证 MSE。

**一分钟复述：** 框架只是组织计算与梯度，训练、验证与正确的更新顺序仍需明确。

<!-- 参考答案：未清零会跨批累计梯度，改变实际更新方向和步长；有计划的梯度累计是不同机制。噪声可能造成训练与验证误差差异。 -->


---
routeAlias: lesson-16
---

# 16｜综合实战：从零训练 Tiny Decoder Language Model

> 一个小小的语言模型如何从字符 ID 学习下一个 token，并逐个生成？

- 数据：input 与 target 错开一位
- 可训练 QKV + causal mask + FFN + 输出头
- 训练最小化 next-token CE，验证独立区段
- 生成逐 token 迭代；合成规则≠真实语言能力

<!-- 讲师：将每个符号指向实际变量，先让学生预测输出再运行。 -->

---

# 16｜动手验证

打开 Notebook：`notebooks/16-tiny-language-model.ipynb`

**环境：CPU PyTorch 2.6.0**

预测 → 运行 → 修改 → 解释

改变上下文长度或训练步数（相应调整窗口和位置 embedding），对比验证 CE；改变生成起点为 b，预测结果。

**一分钟复述：** 字符 ID → embedding → causal decoder → logits → next-token CE；生成时反复预测下一个 token。

<!-- 参考答案：不同训练预算可能影响拟合；学到周期规则时 b 会生成 bcabcabca。若未达到断言阈值，应根据验证结果诚实报告。 -->

