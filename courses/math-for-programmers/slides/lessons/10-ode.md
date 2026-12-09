---
layout: default
class: hero
routeAlias: lesson-10
---

<div class="eyebrow">MATH STUDIO / LESSON 10 · 几何与变化</div>

# 微分方程与动态系统

<div class="prompt">电机接到指令，为什么不会瞬间达到转速？</div>

理解状态、微分方程、响应曲线与 Euler 离散仿真。

<!--
用一阶归一化电机简化模型，说明它不是完整电机仿真。
-->

---

# 微分方程描述变化规律，而非直接列出状态

$$
\frac{dy}{dt}=1-y,\qquad y(0)=0
$$

- y 离目标 1 很远时，变化速度大。
- y 接近目标时，变化速度减小。
- 满足初始条件的精确解：

$$
y(t)=1-e^{-t}
$$

<!--
请学员代入 y=0、0.5、1，说出三种斜率；解释状态反馈决定下一瞬间变化。
-->

---

# 阶跃响应：惯性让状态逐渐跟上

<img class="graph graph-wide" src="/graphs/step.svg" alt="一阶阶跃响应从零上升并趋近目标 1" />

<div class="legend">绿：状态 y(t)　·　橙：目标 1　·　t=1 时约 63.2%</div>

<!--
让听众猜 t→∞ 的状态；纠正 1 秒后达到 100% 的误解。
-->

---

# Euler 方法把连续规律写成循环

$$
y_{k+1}=y_k+\Delta t(1-y_k)
$$

~~~python
y += dt * (1-y)
~~~

设误差 $e_k=1-y_k$，则 $e_{k+1}=(1-\Delta t)e_k$。

本例当 $0<\Delta t<2$ 时误差衰减；过大的步长可能振荡发散。

<!--
推导误差递推式，指出离散不稳定不代表原连续系统不稳定。
-->

---

# 进阶理解 · Euler 稳定性与步长

<div class="prompt">为何 Δt=1.5 时振荡却稳定？</div>

对 y′=1−y，误差 eₙ=yₙ−1 满足 eₙ₊₁=(1−Δt)eₙ。绝对值 |1−Δt|<1 才渐近衰减，即 0<Δt<2。Δt=2 时持续振荡，Δt>2 时误差增长。稳定性不等于精度。

<!-- 参考答案：误差乘以 −0.5，符号反转而绝对值衰减。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 10 / 先预测，再运行</div>

1. 运行 dt=0.1 的 Euler 解，和解析解比较。
2. 改 dt 为 0.5、2.1，观察响应趋势。
3. 保持目标为 1，解释步长为何影响稳定性。

<a class="lab-link" href="/notebooks/10-ode.ipynb" download>下载 10-ode.ipynb ↓</a>

<div class="accent">复述：微分方程刻画动态规律；离散仿真受时间步长影响。</div>

<Link to="contents">返回目录</Link>

<!--
2.1 时误差乘 −1.1，交替放大。为第 17 课传递函数铺垫。
-->
