---
layout: default
class: hero
routeAlias: lesson-03
---

<div class="eyebrow">MATH STUDIO / LESSON 03 · 数学语言</div>

# 方程与数值求解

<div class="prompt">计算机怎样找到 √2？</div>

理解零点、二分法和保持区间的不变量。

<!--
请学习者在 [1,2] 内猜一个数，平方后与 2 比较。引导他们想到折半。
-->

---

# 求方程 = 找零点

$$
x^2=2\quad\Longleftrightarrow\quad f(x)=x^2-2=0
$$
<img class="graph graph-wide" src="/graphs/root.svg" alt="x 平方减 2 从负值变正并经过零点" />

<div class="legend">连续函数在 [1,2] 的端点异号，至少存在一个零点。</div>

<!--
用连续性解释中间值定理，强调存在性不是所有函数都只有一个零点。
-->

---

# 每次折半，但保留根

| 步骤 | 中点 | f(中点) | 保留区间 |
|---|---:|---:|---|
| 1 | 1.5 | 0.25 | [1, 1.5] |
| 2 | 1.25 | −0.4375 | [1.25, 1.5] |
| 3 | 1.375 | −0.109375 | [1.375, 1.5] |

$$
\text{区间长度}_n = \frac{b-a}{2^n}
$$

不变量：只要未直接求到根，保留端点异号的区间；停止条件是区间足够小。

<!--
让听众亲自决定第三步保留哪半边。残差小和定位误差小并非在任意函数中等价。
-->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 03 / 先预测，再运行</div>

1. 运行 `bisect`，观察 √2 近似值和残差。
2. 把函数改为 x³−10，选择 [2,3]。
3. 试试两端同号，解释为何拒绝输入。

<a class="lab-link" href="/notebooks/03-equations.ipynb" download>下载 03-equations.ipynb ↓</a>

<div class="accent">复述：二分依赖连续性与端点异号，通过保持不变量逼近零点。</div>

<Link to="contents">返回目录</Link>

<!--
根约 1.41421356；立方根约 2.15443。让听众自己解释算法为何不会把所有根扔掉。
-->
