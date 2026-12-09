---
layout: default
class: hero
routeAlias: lesson-17
---

<div class="eyebrow">MATH STUDIO / LESSON 17 · 信号与系统</div>

# 拉普拉斯、传递函数与频率响应

<div class="prompt">电机能跟慢指令，为什么跟不上快指令？</div>

从微分方程进入传递函数，用 Bode / Nyquist 读同一份复数响应。

<!--
本课可分成两次讲。先复习第 6 课复数、第 10 课一阶动态方程、第 16 课频率分析，再展示小电机不能瞬间变速。
-->

---

# 拉普拉斯：把微分问题变成代数问题

一阶模型（零初始条件）：

$$
\frac{dy}{dt}+y=u(t)
\quad\xrightarrow{\mathcal L}\quad
(s+1)Y(s)=U(s)
$$

$$
G(s)=\frac{Y(s)}{U(s)}=\frac1{s+1},\qquad s=\sigma+j\omega
$$

<div class="accent">传递函数在零初始条件下刻画线性时不变系统的输入输出关系。</div>

稳定系统的正弦稳态频率响应，可令 $s=j\omega$。

<!--
强调零初始条件，避免把一般微分直接等价为 sY；非零初值会额外出现项。
-->

---

# 一个频率，得到一个复数

$$
G(j\omega)=\frac1{1+j\omega}
$$

当 ω=1 rad/s：

$$
G(j)=0.5-0.5j
$$

<div class="two">
<div class="panel"><p class="big">−3.01 dB</p><p>幅值 ≈0.707<br>20 log₁₀|G|</p></div>
<div class="panel"><p class="big">−45°</p><p>相位滞后<br>arg G</p></div>
</div>

如果输入是正弦，输出稳态频率不变，但幅值和相位发生变化。

<!--
请学员把 0.5−0.5j 标在复平面，再计算模长和角度。−3 dB 幅值不是一半。
-->

---

# Bode：把频率、幅值和相位拆开看

<div class="two top">
<div>
<img class="graph" src="/graphs/bode-magnitude.svg" alt="Bode 幅频图：随频率增大而衰减" />
<p class="legend">幅频图 · ω=1 时约 −3 dB</p>
</div>
<div>
<img class="graph" src="/graphs/bode-phase.svg" alt="Bode 相频图：相位从 0 向 -90 度逼近" />
<p class="legend">相频图 · ω=1 时 −45°</p>
</div>
</div>

- 横轴是对数频率；低频几乎无衰减，高频逐渐衰减。
- 一阶低通的高频幅值渐近斜率约 −20 dB/dec。

<!--
让听众找到 ω=0.01、1、100，先分别看幅值再看相位。提醒频率是 rad/s，不是直接 Hz。
-->

---

# Nyquist：在复平面上扫描同一响应

<img class="graph graph-wide" src="/graphs/nyquist.svg" alt="一阶频率响应的正频率下半轨迹与负频率上半轨迹，远离 -1" />

<div class="legend">绿：ω > 0　·　橙：ω < 0　·　×：临界点 (−1,0)</div>

<!--
指示从低频 G≈1 到高频 G≈0；正频率从下半平面走，负频率为共轭。此图是有限频率扫描，不是任意系统完整 Nyquist 轮廓。
-->

---

# 为什么 −1 是控制系统的关键点？

单位负反馈：

$$
T(s)=\frac{L(s)}{1+L(s)}
$$

当某频率 $L(j\omega)=-1$，闭环特征方程在虚轴上为零。

<div class="accent">Nyquist 判据关注完整曲线相对 −1 的环绕，并结合开环右半平面极点与虚轴奇点。</div>

只看到某一个点或一段正频率轨迹，不足以判断一般闭环稳定性。

<!--
强调 L 是开环环路传递函数，G 是此前一阶系统示例；一般判据须明确环绕方向和计数约定，不能以是否穿过 −1 作为唯一判断条件。
-->

---

# 三阶案例：增加增益可能破坏稳定性

$$
L(s)=\frac{K}{(1+s)^3},\qquad
L(j\sqrt3)=-\frac K8
$$

| K | 1 | 4 | 8 | 16 |
|---|---:|---:|---:|---:|
| L(j√3) | −0.125 | −0.5 | −1 | −2 |
| 闭环 | 稳定 | 稳定 | 临界 | 不稳定 |

仅对这个单位负反馈、正增益三阶模型：闭环方程 $(s+1)^3+K=0$；K=8 时有一对虚轴极点，K>8 时一对极点进入右半平面。

<!--
可手算根 s=−1+K^(1/3) exp(jπ/3)，其共轭对实部为 −1+K^(1/3)/2。强调表的稳定性来自本模型完整特征方程，而不是仅靠一个频率猜测。
-->

---

# 进阶理解 · 从频率响应到闭环极点

<div class="prompt">为什么只看 −2 这一实轴交点不能判断一般系统不稳定？</div>

本例单位负反馈、K>0，特征方程 (s+1)³+K=0。三根为 s=−1+K^(1/3)exp(j(π+2πk)/3)，k=0,1,2。共轭对实部 −1+K^(1/3)/2，因此 K<8 渐近稳定，K=8 临界，K>8 不稳定。一般 Nyquist 判据需要完整轮廓及开环右半平面极点计数。

<!-- 参考答案：本例可由完整特征方程证明；其他系统的开环极点与环绕不同。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 17 / 先预测，再运行</div>

1. 运行频率扫描，核对 ω=1 的 −3.01 dB / −45°。
2. 可选绘图：对比 Bode 两图与 Nyquist 轨迹。
3. 修改三阶模型增益 K，找出 −1 临界点并解释为何不能推广。

<a class="lab-link" href="/notebooks/17-control.ipynb" download>下载 17-control.ipynb ↓</a>

<div class="accent">复述：Bode 和 Nyquist 都源自 G(jω)；展示方式与稳定性判据不同。</div>

<Link to="contents">返回目录</Link>

<!--
结尾让对方不用公式讲一遍：时域方程→传递函数→频率响应→两类图。可把三阶稳定性留第二次课；Notebook 可选 Matplotlib 单元用于绘图。
-->
