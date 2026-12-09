---
layout: default
class: hero
routeAlias: lesson-06
---

<div class="eyebrow">MATH STUDIO / LESSON 06 · 几何与变化</div>

# 复数与欧拉公式

<div class="prompt">工程公式中的 j 究竟代表什么？</div>

理解复数的大小、方向，以及乘法如何表示旋转。

<!--
先画实轴，再添加虚轴。不要把虚数解释成不存在。
-->

---

# 复数是复平面上的一个点

$$
z=a+jb,\qquad j^2=-1
$$

<div class="two">
<div class="panel"><p class="big">3 + 4j</p><p>实部 3 · 虚部 4</p></div>
<div class="panel"><p class="big">|z| = 5</p><p>相位 ≈ 53.13°</p></div>
</div>

$$
|z|=\sqrt{a^2+b^2},\qquad \arg z=\operatorname{atan2}(b,a)
$$

相位表示方向；零复数没有确定的相位。

<!--
让学员在坐标上标出 (3,4)，画出斜边，解释 atan2 能区分象限。
-->

---

# 乘 j，就是逆时针旋转 90°

$$
j(a+jb)=-b+ja
$$

<div class="two">
<div class="panel"><p class="big">3 + 4j</p><p>原坐标 (3,4)</p></div>
<div class="panel"><p class="big">−4 + 3j</p><p>旋转后 (−4,3)</p></div>
</div>

$$
e^{j\theta}=\cos\theta+j\sin\theta
$$

幅值和相位可以同时用一个复数描述——这是频率响应的基础。

<!--
请听众再乘一次 j，得到 −3−4j。引出欧拉公式只描述单位圆，其他模长需乘上幅值。
-->

---

# 进阶理解 · 复数的模、辐角和共轭

<div class="prompt">为什么 z 与其共轭的乘积为实数？</div>

z=a+jb，z̄=a−jb，zz̄=|z|²。非零复数可写为 |z|e^(jθ)，辐角相差 2π 表示相同方向；零复数辐角未定义，即使库返回约定值。相乘时模相乘，辐角相加（模 2π）。

<!-- 参考答案：虚部相消得到 a²+b²，联系频谱能量和复内积。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 06 / 先预测，再运行</div>

1. 输出 z=3+4j 的模长、相位。
2. 连续乘两次 j，对照手画坐标。
3. 运行 `cmath.exp(1j*math.pi)`，观察约等于 −1。

<a class="lab-link" href="/notebooks/06-complex.ipynb" download>下载 06-complex.ipynb ↓</a>

<div class="accent">复述：复数同时表示大小与方向，复数乘法可表示旋转。</div>

<Link to="contents">返回目录</Link>

<!--
追问复数乘 j 的模长是否改变；提醒约等于 −1 的虚部舍入。
-->
