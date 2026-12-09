---
layout: default
class: hero
routeAlias: lesson-07
---

<div class="eyebrow">MATH STUDIO / LESSON 07 · 几何与变化</div>

# 极限与收敛

<div class="prompt">有限步骤如何理解无限接近？</div>

区分数学极限与计算机有限步近似。

<!--
请听众想象不断接近墙壁但没有一步恰好到达的序列。
-->

---

# 收敛是关于序列长期行为的陈述

$$
a_n=\left(1+\frac1n\right)^n,\qquad \lim_{n\to\infty} a_n=e
$$

| n | 10 | 100 | 1,000 | 10,000 |
|---|---:|---:|---:|---:|
| aₙ (约) | 2.59374 | 2.70481 | 2.71692 | 2.71815 |

目标值 $e\approx2.71828$。

<div class="accent">有限列表能帮助观察规律，不能代替收敛证明。</div>

<!--
区分 n 很大与 n→∞ 的含义。请学习者说明为何不需要真的执行无限次。
-->

---

# 计算资源有限，精度也有限

~~~python
1.0 + 1e-16 == 1.0  # True（常见双精度）
~~~

数学上：$1+10^{-16}>1$。

计算机上：增量过小，舍入后可能得到完全相同的表示。

<div class="accent">把 n 变得非常大，不保证数值结果就更接近数学极限。</div>

<!--
将这个现象和第 2 课连接。数学极限定义不受 CPU 精度限制，但实验有数值边界。
-->

---

# 进阶理解 · 极限与稳定数值计算

<div class="prompt">收敛是否一定单调？</div>

数列 aₙ→L 指任给 ε>0，存在 N，使得 n≥N 时 |aₙ−L|<ε。数列 1/n 可取 N>1/ε。对 (1+1/n)^n，可用 exp(n×log1p(1/n)) 避免 1+微小增量提前舍入。数值实验不等于数学证明。

<!-- 参考答案：不一定，例如 (−1)ⁿ/n 振荡并收敛到 0。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 07 / 先预测，再运行</div>

1. 运行四种 n 的近似值。
2. 增大 n，比较与 math.e 的差。
3. 观察极小增量如何被舍入。

<a class="lab-link" href="/notebooks/07-limits.ipynb" download>下载 07-limits.ipynb ↓</a>

<div class="accent">复述：有限实验是关于极限的证据，不是数学证明。</div>

<Link to="contents">返回目录</Link>

<!--
提示极端 n 可能导致精度恶化，请听众解释原因而非以输出推翻数学。
-->
