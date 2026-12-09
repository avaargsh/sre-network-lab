---
layout: default
class: hero
routeAlias: lesson-08
---

<div class="eyebrow">MATH STUDIO / LESSON 08 · 几何与变化</div>

# 导数与差分

<div class="prompt">位置 x(t)=t²，第 3 秒的速度是多少？</div>

理解导数的极限定义、切线与有限差分。

<!--
先问从第 3 秒到 4 秒的平均速度，区别于第 3 秒瞬时速度。
-->

---

# 从平均变化率逼近瞬时变化率

$$
f'(x)=\lim_{h\to0}\frac{f(x+h)-f(x)}{h}
$$

若 $f(x)=x^2$：

$$
\frac{(x+h)^2-x^2}{h}=2x+h\quad(h\ne0)
$$

因此 $f'(x)=2x$，所以 $f'(3)=6$。

<div class="accent">导数描述局部变化率；差分用两个采样点逼近它。</div>

<!--
先展开平方让听众消去 h，再取极限。提醒 h=0 不能直接代入原分式。
-->

---

# 切线斜率就是局部变化率

<img class="graph graph-wide" src="/graphs/derivative.svg" alt="抛物线 y=x² 和 x=3 处斜率为 6 的切线" />

<div class="legend">绿：y=x²　·　橙：切线 y=6x−9</div>

<!--
用图上的 x=3 处解释切线接近局部曲线。连接梯度和监控指标变化率。
-->

---

# 步长并不是越小越好

$$
D_h f(3)=\frac{f(3+h)-f(3)}h
$$

- 较大 h：差分还不能很好描述局部变化。
- h 很小：减法消去和浮点舍入可能主导误差。
- 解析值为 6；数值近似要选择合适的 h。

<div class="accent">截断误差与舍入误差，是两个不同的来源。</div>

<!--
请学习者预测 h=1e-16 时发生什么；具体输出由浮点运算决定。
-->

---

# 进阶理解 · 偏导、梯度与链式法则

<div class="prompt">为什么反向传播需要链式法则？</div>

F(x,y)=x²+3xy，固定 y 求偏导为 2x+3y，固定 x 求偏导为 3x。梯度由偏导组成。复合函数 h=g∘f 的导数为 g′(f(x))f′(x)。中心差分对足够光滑函数常有 O(h²) 截断误差，但仍受舍入影响。

<!-- 参考答案：各层是复合函数，局部导数按链式法则传播。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 08 / 先预测，再运行</div>

1. 运行 h=0.1 到 1e−16 的前向差分。
2. 对比解析导数 6，找出精度开始恶化的步长。
3. 改变 x，重新预测导数。

<a class="lab-link" href="/notebooks/08-derivatives.ipynb" download>下载 08-derivatives.ipynb ↓</a>

<div class="accent">复述：导数是数学极限；差分是有限步长的近似。</div>

<Link to="contents">返回目录</Link>

<!--
在常见双精度下 3+1e-16 与 3 相等，差分为 0。让学员自己解释。
-->
