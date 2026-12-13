---
layout: default
class: hero
routeAlias: lesson-09
---

<div class="eyebrow">MATH STUDIO / LESSON 09 · 几何与变化</div>

# 积分与累积

<div class="prompt">速度不断变化时，总位移怎样算？</div>

理解积分是带区间宽度的累积。

<!--
让听众先回答匀速 v×t，再问每个时刻的速度都不同怎么办。
-->

---

# 把时间切成小段，累计每段贡献

$$
\int_a^b v(t)\,dt=\lim_{\max\Delta t_i\to0}\sum_i v(t_i^*)\Delta t_i
$$

在每个小区间选一个采样点，用速度乘时间，再求和。

<div class="two">
<div>

$$
\int_0^3 2t\,dt=[t^2]_0^3=9
$$

直观上，这是速度曲线下的三角形面积。

</div>
<div>
<img class="graph" src="/graphs/integral.svg" alt="从 0 到 3 的速度曲线 v=2t" />
<p class="legend">面积 = ½ × 3 × 6 = 9</p>
</div>
</div>

<!--
以连续速度为例。曲线在轴下的积分是有符号面积；此例速度非负。
-->

---

# 中点法：用矩形近似面积

$$
\Delta t=\frac{b-a}{n},\qquad
I_n=\Delta t\sum_{i=0}^{n-1} f(a+(i+\tfrac12)\Delta t)
$$

~~~python
dx = (b-a) / n
sum(f(a+(i+0.5)*dx) * dx for i in range(n))
~~~

线性函数的等宽中点法在本例精确（忽略舍入）；非线性曲线一般只是近似。

<!--
在纸上画矩形，强调不是简单加采样值，还必须乘宽度。
-->

---

# 进阶理解 · 定积分、单位与误差阶

<div class="prompt">为什么不能直接相加监控采样值当作总量？</div>

定积分是带符号累积；负速度贡献负位移，路程需要积分 |v|。二阶连续可导函数的等宽复合中点法全局截断误差为 O(h²)。t² 在 [0,3] 的积分为 9，本例分段翻倍时误差缩小为 1/4。

<!-- 参考答案：必须考虑采样间隔和指标语义；计数器重置需专门处理。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 09 / 先预测，再运行</div>

1. 运行中点积分，改变 n。
2. 对比 v(t)=2t 与 v(t)=t² 的近似结果。
3. 两者在 [0,3] 的解析积分均为 9，解释为何误差不同。

<a class="lab-link" href="/notebooks/09-integrals.ipynb" download>下载 09-integrals.ipynb ↓</a>

<div class="accent">复述：导数描述变化，积分描述累积，数值积分用有限分段近似。</div>

<Link to="contents">返回目录</Link>

<!--
让听众手算 n=2 的线性案例；t² 时细分通常改善截断误差。
-->
