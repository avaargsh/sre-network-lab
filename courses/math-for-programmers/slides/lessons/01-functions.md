---
layout: default
class: hero
routeAlias: lesson-01
---

<div class="eyebrow">MATH STUDIO / LESSON 01 · 数学语言</div>

# 变量、函数与分段模型

<div class="prompt">坐 2、3、4、10 公里，各多少钱？</div>

理解输入、输出、定义域、分段规则和函数复合。

<!--
0–3 分钟。先宣布教学用简化出租车规则：前三公里 10 元，超出部分 2 元/km。请对方猜，不急着给答案；问他是如何得到数字的。
-->

---

# 一个函数：一个输入对应一个输出

<div class="two">
<div class="panel">
<p class="big">x = 5 km</p>
<p>输入 / 自变量</p>
</div>
<div class="panel">
<p class="big">f(x) = 14 元</p>
<p>输出 / 函数值</p>
</div>
</div>

$$
x \xrightarrow{\quad f\quad} y
$$

定义域：非负有限实数。每个合法输入恰有一个输出；不同输入可以有相同输出。

<div class="accent">函数是描述关系的语言，不是一个孤立的答案。</div>

<!--
3–6 分钟。请学员举出温度换算、API 参数等例子。提问：1 公里与 2 公里的价格相同，会不会违反函数定义？不会，唯一性针对输入。
-->

---

# 分段函数：规则可以随区间改变

$$
f(x)=\begin{cases}
10,&0\le x\le3\\
10+2(x-3),&x>3
\end{cases}
$$

| 距离 (km) | 0 | 2 | 3 | 4 | 10 |
|---|---:|---:|---:|---:|---:|
| 费用 (元) | 10 | 10 | 10 | 12 | 24 |

等价写法：

$$
f(x)=10+2\max(0,x-3)
$$

<!--
6–10 分钟。强调边界 3 km；模型被调用时 0 km 也返回起步价。真实出租车规则不止这一种。让听众手算 5 km。
-->

---

# 把规则画出来，比背公式更直观

<img class="graph graph-wide" src="/graphs/fare.svg" alt="前三公里为水平线，之后斜率为 2 的费用曲线" />

<div class="legend">x = 3 是规则切换点；斜率从 0 变为 2 元/km。</div>

<!--
10–13 分钟。沿图从左到右指：为什么前 3 公里价格不变？超过 3 后每走 1 公里增加多少？用手比出斜率。
-->

---

# 从数学函数到程序函数

~~~python
def fare(km):
    if not math.isfinite(km) or km < 0:
        raise ValueError("距离必须是非负有限数")
    return 10 + 2 * max(0, km - 3)
~~~

- 参数 → 自变量；输入校验 → 定义域
- return → 函数值；assert → 验证边界
- 读数据库、取时间或产生随机数的函数可能依赖隐藏状态。

<div class="accent">数学函数要求相同输入得到唯一输出；程序函数还可能有副作用。</div>

<!--
13–21 分钟。代码只展示核心；切入 Notebook 执行完整单元（含 import math）。让对方解释 max 为什么能替代显式两个分支。
-->

---

# 函数复合：把一个输出交给下一个函数

$$
f(x)=10+2\max(0,x-3),\qquad g(y)=1.1y
$$

<div class="two">
<div class="panel"><p class="big">5 → 14</p><p>先计算车费 f</p></div>
<div class="panel"><p class="big">14 → 15.4</p><p>再计算服务费 g</p></div>
</div>

$$
h(x)=g(f(x))
$$

数据处理流水线和神经网络都可以用这种组合思想理解。

<!--
21–25 分钟。先问哪一个函数先运行，再揭示结果。提示真实流水线还会有状态、错误与 I/O。
-->

---

# 进阶理解 · 函数定义域与程序契约

<div class="prompt">为什么负距离、NaN 和无穷大不能当成正常价格？</div>

本例数学值域为 [10,+∞)，程序有限浮点值还受表示范围限制。函数复合要求前一函数的输出落在后一函数的定义域中。

<!-- 参考答案：这些输入不属于本模型定义域，应明确拒绝；真实计价还需精确金额与舍入规则。 -->

---

# 动手验证 · Notebook

<div class="eyebrow">LAB 01 / 先预测，再运行</div>

1. 执行计费函数与边界断言，检查 3 km 和 4 km。
2. 将每公里增收费 2 改为 3：先猜 5 km 与 10 km 的费用。
3. 尝试非法输入 −1，并用自己的话说明为何应报错。

<a class="lab-link" href="/notebooks/01-functions.ipynb" download>下载 01-functions.ipynb ↓</a>

<div class="accent">复述：函数描述输入与输出的关系，复合描述计算的先后顺序。</div>

<Link to="contents">返回目录</Link>

<!--
25–30 分钟。预测答案分别为 16、31；−1 不在定义域。让学习者解释 random.random 为何不只依赖显式参数。不要替他抢答。
-->
