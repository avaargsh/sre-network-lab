---
layout: default
class: hero
routeAlias: lesson-14
---

<div class="eyebrow">MATH STUDIO / LESSON 14 · 数据与决策</div>

# 统计量与数据分布

<div class="prompt">平均延迟不高，用户为什么还觉得卡？</div>

理解均值、中位数、标准差和分位数的不同含义。

<!--
先给出五个正常延迟和一个极端延迟，让学员猜平均值。
-->

---

# 少数极端值可能改变均值

<img class="graph graph-wide" src="/graphs/latency.svg" alt="六次延迟样本前五次在 10 至 14 ms，第六次为 1000 ms" />

<div class="legend">样本：10, 11, 12, 13, 14, 1000 ms；均值 ≈176.67，中位数 12.5 ms。</div>

<!--
请听众计算若去掉 1000，均值和中位数各为 12。强调这里样本小，不是一段真实服务监控。
-->

---

# 统计量回答不同的问题

| 指标 | 关注的问题 |
|---|---|
| 均值 | 平均每次多少？ |
| 中位数 | 中间位置在哪里？ |
| 标准差 | 样本有多分散？ |
| P95 | 约 95% 的样本不超过什么值？ |

对排序样本 1–100，nearest-rank 定义下 P95 = 95。

<div class="accent">不能把多个服务的 P95 直接平均得到全局 P95。</div>

<!--
分位数定义有多种；直方图分位数可能为估计值。标准差本例采用总体标准差。
-->

---

# 进阶理解 · 总体方差、样本方差与分位数

<div class="prompt">100 个 1ms 请求加一个 1000ms 请求，全局 P95 是多少？</div>

若 n 个值是全部总体，方差使用 1/n；若 IID 样本用于估计总体方差，通常用 1/(n−1) 的样本方差（n≥2）。标准差与方差单位不同。nearest-rank 分位数取排序后第 ceil(pn) 项，0<p≤1。聚合 P95 需要原始数据或兼容直方图，不是平均局部 P95。

<!-- 参考答案：nearest-rank 为 1ms；局部 P95 的平均 500.5ms 不等于全局 P95。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 14 / 先预测，再运行</div>

1. 运行 mean、median 与 pstdev。
2. 删除 1000 后重新观察统计量。
3. 计算 1–100 的 nearest-rank P95，说明排序和索引。

<a class="lab-link" href="/notebooks/14-statistics.ipynb" download>下载 14-statistics.ipynb ↓</a>

<div class="accent">复述：均值和分位数衡量的不是同一类风险。</div>

<Link to="contents">返回目录</Link>

<!--
请学员解释为什么 P95 不等于最大值，也不等于平均延迟。
-->
