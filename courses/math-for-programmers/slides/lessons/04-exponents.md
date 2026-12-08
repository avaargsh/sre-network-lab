---
layout: default
class: hero
routeAlias: lesson-04
---

<div class="eyebrow">MATH STUDIO / LESSON 04 · 数学语言</div>

# 指数、对数与复杂度

<div class="prompt">1024 条数据折半到一条，需要几步？</div>

把指数、对数、二分复杂度和 dB 连起来。

<!--
请听众口算 2、4、8、16，再反过来问达到 1024 需要几次。
-->

---

# 指数问结果，对数问次数

$$
2^n=N\quad\Longleftrightarrow\quad n=\log_2N
$$

<div class="two">
<div class="panel"><p class="big">2¹⁰ = 1024</p><p>给次数，求规模</p></div>
<div class="panel"><p class="big">log₂(1024) = 10</p><p>给规模，求次数</p></div>
</div>

从百万条记录折半至一条约 20 次；普通二分搜索最坏复杂度为 $O(\log N)$。

<!--
不要把折半次数与某个具体二分实现的精确比较次数混为一谈。
-->

---

# 对数尺度把乘法变化变成加法

$$
\log(ab)=\log a+\log b
$$

对于幅值比 $A_2/A_1$：

$$
G_{\rm dB}=20\log_{10}(A_2/A_1)
$$

- 幅值比 10 → +20 dB
- 幅值比 1 → 0 dB
- 幅值比 0.1 → −20 dB

功率比使用 $10\log_{10}$，不是同一个公式。

<!--
准备后续 Bode 图：强调 dB 是比值的对数表示。幅值到功率的 20 与 10 关系要求适当的物理条件。
-->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 04 / 先预测，再运行</div>

1. 执行翻倍实验和 `math.log2(1024)`。
2. 把 N 改为 1,000,000，观察折半次数数量级。
3. 分别试幅值比 0.1、1、10 的 dB。

<a class="lab-link" href="/notebooks/04-exponents.ipynb" download>下载 04-exponents.ipynb ↓</a>

<div class="accent">复述：指数、对数互为反函数；dB 描述比值。</div>

<Link to="contents">返回目录</Link>

<!--
引导学习者解释为什么输入规模增长千倍，二分搜索步数仅约多十。
-->
