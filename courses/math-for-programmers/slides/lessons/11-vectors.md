---
layout: default
class: hero
routeAlias: lesson-11
---

<div class="eyebrow">MATH STUDIO / LESSON 11 · 线性代数</div>

# 向量、点积与矩阵

<div class="prompt">一层神经网络为什么可以用矩阵表示？</div>

理解向量维度、点积和矩阵乘向量。

<!--
让听众举出一个用户特征向量；说明分量有固定顺序。
-->

---

# 点积：对应分量相乘再相加

$$
a\cdot b=\sum_i a_i b_i=\|a\|\|b\|\cos\theta
$$

$$
[1,2,3]\cdot[2,0,1]=1\times2+2\times0+3\times1=5
$$

- 两个向量维度必须相同。
- 点积既可以是加权求和，也与方向一致程度有关。
- 对非零向量，余弦相似度是归一化后的点积。

<!--
对照手算 2+0+3。解释零向量相似度未定义；大模长可能使点积大但方向并不更接近。
-->

---

# 矩阵的每一行，都在做一次点积

$$
\begin{bmatrix}1&2\\3&4\end{bmatrix}
\begin{bmatrix}2\\1\end{bmatrix}
=
\begin{bmatrix}
1\cdot2+2\cdot1\\
3\cdot2+4\cdot1
\end{bmatrix}
=
\begin{bmatrix}4\\10\end{bmatrix}
$$

<div class="two">
<div class="panel"><p class="big">A: 2 × 2</p><p>两行权重</p></div>
<div class="panel"><p class="big">x: 2 → Ax: 2</p><p>输入与输出维度</p></div>
</div>

神经网络线性层：$y=Wx+b$（之后可以加非线性激活）。

<!--
让学习者独立算第二行并解释矩阵行数是输出维度、列数是输入维度。
-->

---

# 进阶理解 · 矩阵形状、范数与批量计算

<div class="prompt">点积大是否意味着方向最相似？</div>

A 为 m×n，x 为 n 维列向量，Ax 是 m 维；AB 要求 A 列数等于 B 行数。对非零向量 cosine(a,b)=dot(a,b)/(||a||₂||b||₂)。批量计算可采用 X[B,in] 与 W[out,in]，Y=XWᵀ+b。

<!-- 参考答案：不一定；点积受长度影响，余弦相似度比较方向但对零向量无定义。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 11 / 先预测，再运行</div>

1. 用 Notebook 的 dot 与 matvec 逐项验证。
2. 输入不同维度的向量，观察校验。
3. 计算非零向量的余弦相似度。

<a class="lab-link" href="/notebooks/11-vectors.ipynb" download>下载 11-vectors.ipynb ↓</a>

<div class="accent">复述：矩阵乘向量的每个输出是权重行与输入的点积。</div>

<Link to="contents">返回目录</Link>

<!--
问一个 3×2 矩阵能接收什么维度输入、输出几维；答案 2→3。
-->
