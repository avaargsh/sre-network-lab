---
layout: default
class: hero
routeAlias: lesson-16
---

<div class="eyebrow">MATH STUDIO / LESSON 16 · 信号与系统</div>

# 采样、DFT 与傅里叶思想

<div class="prompt">复杂振动信号中，究竟包含哪些频率？</div>

理解采样、复指数相关、频谱和 DFT/FFT 的区别。

<!--
从手机录音或设备振动开始，问：混在一起的频率能不能被分离出来？
-->

---

# 把信号与不同频率逐一匹配

取 N=32 个样本；窗口内包含 3 周期与 7 周期的正弦。

$$
x[n]=\sin(2\pi 3n/N)+0.5\sin(2\pi 7n/N)
$$

$$
X[k]=\sum_{n=0}^{N-1}x[n]e^{-j2\pi kn/N}
$$

在本整周期示例中，匹配的分量相干累积，不匹配的分量相互抵消。

<!--
解释 k 是频率格点编号，不是直接的 Hz；已知采样率才能转换。关联第 6 课的复数旋转。
-->

---

# 频谱告诉你每个频率有多少成分

<img class="graph graph-wide" src="/graphs/spectrum.svg" alt="32 点样本的单边频谱在 bin 3 与 bin 7 有峰值" />

<div class="legend">正频率幅值：bin 3 = 1，bin 7 = 0.5。</div>

<!--
对本例非直流、非 Nyquist 正频率 bin，用 2|X[k]|/N 恢复幅值。FFT 是计算 DFT 的高效算法，不是新变换。
-->

---

# 进阶理解 · 采样率、逆变换与混叠

<div class="prompt">32Hz 采样时，为什么 37Hz 的正弦与 5Hz 样本相同？</div>

采样率 fₛ 已知时，bin k 对应 k fₛ/N，负频率按周期索引解释。实信号单边幅值的非 DC、非 Nyquist bin 用 2|X[k]|/N，DC 和偶数 N 的 Nyquist 不翻倍。逆 DFT 用正指数并除以 N；Parseval：Σ|x|²=Σ|X|²/N。

<!-- 参考答案：采样点相位相差整数倍 2π；采样前应限制带宽以减少混叠。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 16 / 先预测，再运行</div>

1. 运行 32 点 DFT，找到两个峰值。
2. 改变一个振幅，再观察对应峰高度。
3. 把 3 个周期改成 3.5，观察谱泄漏。

<a class="lab-link" href="/notebooks/16-fourier.ipynb" download>下载 16-fourier.ipynb ↓</a>

<div class="accent">复述：傅里叶分解在频域观察信号；采样、混叠和窗函数影响结果。</div>

<Link to="contents">返回目录</Link>

<!--
提醒非整数周期不再只有两个理想峰，后续再学窗函数。
-->
