---
layout: default
class: hero
routeAlias: lesson-02
---

<div class="eyebrow">MATH STUDIO / LESSON 02 · 数学语言</div>

# 数字表示与浮点误差

<div class="prompt">0.1 + 0.2 为什么不等于 0.3？</div>

区分数学实数、浮点近似与业务误差容忍度。

<!--
先让听众在脑中回答，再展示 Python 运算结果。问：数学算错了，还是表示方式不同？
-->

---

# 有限位数只能表示有限种数

$$
0.1_{10}=0.0001100110011\ldots_2
$$

- 十进制 0.1 的二进制表示是无限循环小数。
- 浮点数以有限精度近似，运算也可能发生舍入。
- 不同量级的数，需要不同的误差衡量方式。

<div class="accent">计算值接近真实值，不意味着其二进制表示完全相等。</div>

<!--
画出纸上无限循环的小数，再指出只能保留有限位。这里不要求背 IEEE 754 位结构。
-->

---

# 直接比较与近似比较

~~~python
0.1 + 0.2                     # 0.30000000000000004
0.1 + 0.2 == 0.3              # False
math.isclose(0.1 + 0.2, 0.3)  # True
~~~

$$
|a-b|\le \max(r\max(|a|,|b|),\,t)
$$

相对容差 $r$ 与绝对容差 $t$ 要根据业务语义选取。

金额计量可能需要整数分或十进制方案，而不是任意放宽容差。

<!--
解释公式是 isclose 的有限数比较思想，若数接近零常需绝对容差。金额以具体业务舍入规则为准；不要将 isclose 当万能替代。
-->

---

# 进阶理解 · 表示误差与容差

<div class="prompt">为什么 isclose(1e-12,0) 默认返回 False？</div>

binary64 有 53 位有效二进制精度（含隐含位）。0.1 不能有限二进制表示，而 0.5 可以。isclose 的判据是 |a−b| ≤ max(rel_tol × max(|a|,|b|), abs_tol)。近零必须按业务尺度选择 abs_tol。Decimal 从字符串构造，避免继承已舍入的 float。

<!-- 参考答案：默认绝对容差为零；相对容差不足以跨越零。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 02 / 先预测，再运行</div>

1. 运行 3 个浮点比较。
2. 比较整数分 10 + 20 与浮点元运算。
3. 修改比较容差，解释为什么接近零时绝对误差重要。

<a class="lab-link" href="/notebooks/02-numbers.ipynb" download>下载 02-numbers.ipynb ↓</a>

<div class="accent">复述：浮点是有限精度模型，比较方法取决于业务。</div>

<Link to="contents">返回目录</Link>

<!--
检查听众能否说出实数与浮点的区别，并举一个不应随便近似比较的例子。
-->
