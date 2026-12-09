---
layout: default
class: hero
routeAlias: lesson-12
---

<div class="eyebrow">MATH STUDIO / LESSON 12 · 线性代数</div>

# 线性变换与特征值

<div class="prompt">哪些方向经过变换后仍然共线？</div>

理解线性变换、特征向量、特征值和模式。

<!--
先用矩阵把二维向量旋转 90°，问是否所有变换都旋转所有方向。
-->

---

# 矩阵把一个向量映射到另一个向量

$$
\begin{bmatrix}0&-1\\1&0\end{bmatrix}
\begin{bmatrix}2\\1\end{bmatrix}
=
\begin{bmatrix}-1\\2\end{bmatrix}
$$

这是逆时针旋转 90°。

若存在非零向量 $v$ 满足

$$
Av=\lambda v
$$

则 $v$ 为特征向量，$\lambda$ 为特征值。

<!--
把 [2,1] 与 [-1,2] 画在纸上。特征向量只要求共线或被压到零；负特征值会反向。
-->

---

# 同一个矩阵，不同方向伸缩不同

$$
A=\begin{bmatrix}2&1\\1&2\end{bmatrix}
$$

$$
A\begin{bmatrix}1\\1\end{bmatrix}=3\begin{bmatrix}1\\1\end{bmatrix},
\qquad
A\begin{bmatrix}1\\-1\end{bmatrix}=1\begin{bmatrix}1\\-1\end{bmatrix}
$$

<div class="accent">重复应用 A：沿第一个方向放大 3ᵏ 倍，而第二个方向不变。</div>

这为 PCA 与线性动态系统的模式分析提供直觉。

<!--
请学习者分别画出两个方向。并非任意实矩阵都有一组完整实特征向量基。
-->

---

# 进阶理解 · 特征值、行列式与 PCA

<div class="prompt">旋转 90° 的实矩阵有实特征向量吗？</div>

Av=λv，v≠0，等价于 (A−λI)v=0，所以 det(A−λI)=0。实对称矩阵有正交特征向量基；一般矩阵未必有实特征值或完整特征向量基。PCA 对中心化数据的协方差矩阵寻找主要方差方向；是否标准化需按数据决定。

<!-- 参考答案：没有非零实向量旋转后仍与原向量共线；复特征值为 ±j。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 12 / 先预测，再运行</div>

1. 运行旋转矩阵与两个特征方向。
2. 手算再核对 Av 与 λv。
3. 对 v=[1,1] 重复应用 A，预测 3 次后的结果。

<a class="lab-link" href="/notebooks/12-eigenvalues.ipynb" download>下载 12-eigenvalues.ipynb ↓</a>

<div class="accent">复述：特征向量是特殊方向，特征值描述沿该方向的伸缩。</div>

<Link to="contents">返回目录</Link>

<!--
答案重复 3 次为 [27,27]。再问 λ=0 与 λ<0 分别意味着什么。
-->
