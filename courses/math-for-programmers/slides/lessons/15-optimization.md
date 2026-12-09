---
layout: default
class: hero
routeAlias: lesson-15
---

<div class="eyebrow">MATH STUDIO / LESSON 15 · 数据与决策</div>

# 优化与梯度下降

<div class="prompt">只知道脚下坡度，能不能找到最低点？</div>

理解损失函数、梯度、更新规则和学习率。

<!--
画一个抛物线，把起点放在最低点左边，请听众说往哪走。
-->

---

# 梯度给出局部上升方向

$$
f(x)=(x-3)^2,\qquad f'(x)=2(x-3)
$$

$$
x_{k+1}=x_k-\eta f'(x_k)
$$

若 x=0、η=0.1：

$$
x_1=0-0.1\cdot(-6)=0.6
$$

最优点是 x=3。负梯度指导局部下降方向；学习率决定步长。

<!--
手算第一步，问第二步往哪。这里是凸二次函数，不能推广为所有非凸优化的全局保证。
-->

---

# 学习率不同，轨迹不同

<img class="graph graph-wide" src="/graphs/descent.svg" alt="三个学习率的十步梯度下降迭代轨迹" />

<div class="legend">绿 η=0.1：收敛 · 橙 η=0.6：交替收敛 · 蓝 η=1.1：交替发散</div>

<!--
从误差 e=x−3 推得 e_next=(1−2η)e。本例 0<η<1 收敛；学习率绝非越大越好。
-->

---

# 进阶理解 · 收敛条件与驻点

<div class="prompt">为什么 η=0.5 在本例一步到最优点？</div>

二次模型误差 xₙ−3=(1−2η)ⁿ(x₀−3)，所以 0<η<1 收敛；η=1 时通常等幅振荡。梯度为零只是驻点条件：例如 −x² 在 0 导数为零却是局部最大值。非凸目标不保证全局最优。

<!-- 参考答案：误差因子为零；不能推广为任意问题的最优学习率。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 15 / 先预测，再运行</div>

1. 执行 3 种学习率的迭代。
2. 将学习率改为 0.5、1.0，预测结果。
3. 观察 loss 和参数 x 的区别。

<a class="lab-link" href="/notebooks/15-optimization.ipynb" download>下载 15-optimization.ipynb ↓</a>

<div class="accent">复述：损失定义目标，梯度给出更新方向，学习率控制更新幅度。</div>

<Link to="contents">返回目录</Link>

<!--
η=0.5 一步到 3；η=1.0 误差等幅振荡。提醒这是特定二次模型。
-->
