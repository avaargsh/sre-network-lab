---
layout: default
class: hero
routeAlias: lesson-05
---

<div class="eyebrow">MATH STUDIO / LESSON 05 · 几何与变化</div>

# 三角函数与圆周运动

<div class="prompt">一个转动的车轮，为什么会产生波形？</div>

建立单位圆、弧度和正弦信号的直觉。

<!--
画一个圆，让学员先标出 0° 与 90° 对应的点。
-->

---

# 单位圆：角度映射到二维坐标

$$
(x,y)=(\cos\theta,\sin\theta)
$$

| θ | 0 | π/2 | π | 3π/2 | 2π |
|---|---:|---:|---:|---:|---:|
| cos θ | 1 | 0 | −1 | 0 | 1 |
| sin θ | 0 | 1 | 0 | −1 | 0 |

弧度 = 弧长 / 半径，360° = 2π rad。

<div class="accent">转动时的水平、垂直投影就是余弦、正弦。</div>

<!--
用手绕圆，逐个点观察横纵坐标；提醒 Python 的 math.sin 使用弧度。
-->

---

# 投影随角度周期变化

<img class="graph graph-wide" src="/graphs/wave.svg" alt="正弦和余弦曲线在一个周期内的变化" />

<div class="legend">绿：cos θ　·　橙：sin θ　·　相同周期，起始相位不同</div>

<!--
把横轴看成持续增大的角度。用正弦在 0 时为零、余弦为 1 区分两条曲线。
-->

---

# 进阶理解 · 弧度、相位与旋转矩阵

<div class="prompt">为什么 Python 中 sin(90) 不等于 1？</div>

单位圆满足 cos²θ+sin²θ=1。列向量逆时针旋转矩阵的两行是 [cosθ,−sinθ] 与 [sinθ,cosθ]；旋转保持长度，两个旋转的合成角度相加。

<!-- 参考答案：math.sin 的输入是弧度，90° 应转换为 π/2。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 05 / 先预测，再运行</div>

1. 运行 0° 到 360° 的坐标输出。
2. 将 45° 改成 90°，先写出坐标再验证。
3. 画单位圆与一个周期的波形。

<a class="lab-link" href="/notebooks/05-trigonometry.ipynb" download>下载 05-trigonometry.ipynb ↓</a>

<div class="accent">复述：三角函数将旋转转换为周期性的坐标与信号。</div>

<Link to="contents">返回目录</Link>

<!--
浮点计算的 cos(π/2) 可能近似 0 而非严格 0，呼应第 2 课。
-->
