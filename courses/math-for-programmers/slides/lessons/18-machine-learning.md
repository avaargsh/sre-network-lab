---
layout: default
class: hero
routeAlias: lesson-18
---

<div class="eyebrow">MATH STUDIO / LESSON 18 · 综合应用</div>

# 数学建模与机器学习

<div class="prompt">能否让电脑自己从数据里学出一条直线？</div>

串联模型、损失、梯度更新、训练与推理。

<!--
回到第 1 课函数关系：以前人工写规则，现在由样本估计参数。先让听众观察四个点尝试猜出关系。
-->

---

# 先选择模型，再让损失衡量差错

$$
\hat y=wx+b,\qquad
L(w,b)=\frac1n\sum_i(wx_i+b-y_i)^2
$$
<img class="graph graph-wide" src="/graphs/fit.svg" alt="四个合成训练样本落在 y=2x+1 的直线上" />

<div class="legend">训练点 (0,1)、(1,3)、(2,5)、(3,7)；待估参数 w、b。</div>

<!--
解释 MSE 为什么平方：误差不相互抵消，同时大的误差惩罚更大。
-->

---

# 利用偏导数更新两个参数

设 $e_i=wx_i+b-y_i$：

$$
\frac{\partial L}{\partial w}=\frac2n\sum_i e_i x_i,\qquad
\frac{\partial L}{\partial b}=\frac2n\sum_i e_i
$$

$$
w\leftarrow w-\eta\frac{\partial L}{\partial w},
\quad
b\leftarrow b-\eta\frac{\partial L}{\partial b}
$$

<div class="accent">训练更新参数；推理使用已学参数。两者不是同一操作。</div>

<!--
从 w=b=0 开始，类比第 15 课的单变量优化。提醒同时更新 w,b。
-->

---

# 进阶理解 · 偏导校验与独立评估

<div class="prompt">训练损失低为什么不能证明泛化？</div>

线性回归的 MSE 梯度来自平方损失和链式法则；同时更新 w,b。中心差分可独立核验两个偏导。训练集 x=0,1,2,3，留出 x=4,5 用同一人工直线构造，只能验证算例外推，不证明真实分布泛化。

<!-- 参考答案：训练优化不同于独立评估；真实数据可能噪声、分布变化、泄漏或欠拟合。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 18 / 先预测，再运行</div>

1. 运行 fit_line，观察 w≈2、b≈1 和 MSE。
2. 推理 x=5，预测 y=11。
3. 改变数据、轮数或学习率，观察拟合与误差。

<a class="lab-link" href="/notebooks/18-machine-learning.ipynb" download>下载 18-machine-learning.ipynb ↓</a>

<div class="accent">复述：模型、损失与优化是训练的核心；泛化需要独立数据验证。</div>

<Link to="contents">返回目录</Link>

<!--
本实验为合成直线数据，不能证明真实环境泛化。邀请对方从第 1 到第 18 课用自己的语言连接数学概念。
-->
