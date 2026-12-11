# AI Foundations · 人工智能基础课

**从经典搜索、知识推理到机器学习和序列决策。** 面向有 Python 基础、希望理解 AI/Agent 原理的学习者。先修建议：[Math Studio](../math-for-programmers/README.md)，尤其是概率、统计、线性代数和优化。每讲约 30 分钟。

本课程是独立教学模块，仅用 Python 标准库模拟，不操作集群、生产网络、GPU、外部服务或敏感数据。所有数字均为合成算例，不代表生产测量。

## 课程地图

| 课次 | Jupyter Notebook | 模块 | 工程联想（非生产实现） |
| --- | --- | --- | --- |
| 01 | [状态空间搜索与 A*](notebooks/01-search.ipynb) | 搜索与规划 | 加权拓扑路径 |
| 02 | [局部搜索、元启发式与遗传算法](notebooks/02-local-optimization.ipynb) | 搜索与规划 | 资源配置目标 |
| 03 | [群体智能：蚁群与粒子群](notebooks/03-swarm.ipynb) | 搜索与规划 | 调度优化 |
| 04 | [Minimax、Alpha-Beta 与 MCTS](notebooks/04-adversarial-search.ipynb) | 博弈与决策 | 任务规划与模拟 |
| 05 | [命题逻辑、CNF 与归结推理](notebooks/05-logic.ipynb) | 知识推理 | SRE 规则和证据 |
| 06 | [概率、贝叶斯网络与采样推理](notebooks/06-bayesian-inference.ipynb) | 知识推理 | 告警概率与诊断 |
| 07 | [监督学习、风险与线性回归](notebooks/07-supervised-learning.ipynb) | 统计学习 | 指标预测与泛化 |
| 08 | [无监督学习与 K-Means 聚类](notebooks/08-clustering.ipynb) | 统计学习 | 告警特征分组 |
| 09 | [半监督学习与集成学习](notebooks/09-semi-supervised-ensemble.ipynb) | 统计学习 | 少标签样本与模型融合 |
| 10 | [强化学习、MDP 与 Bellman 方程](notebooks/10-reinforcement-learning.ipynb) | 博弈与决策 | 长期决策、PPO/GRPO 前置 |
| 11 | [博弈论、纳什均衡与社会最优](notebooks/11-game-theory.ipynb) | 博弈与决策 | 多参与者资源策略 |

## 上课方式

1. 0–3 分钟：用开场问题引导学员预测。
2. 3–10 分钟：讲直觉、公式和成立条件。
3. 10–20 分钟：打开 Notebook，逐步执行并解释断言。
4. 20–25 分钟：修改参数，验证预测。
5. 25–30 分钟：不看资料，复述结论、限制与工程联想。

Notebook 包含完整定义、公式、数值算例、可执行 Python、动手题和参考答案。[Slidev 授课版](slides/slides.md) 只投屏重点，不复制所有代码；先讲后练。讲师备注置于 HTML 注释。

## 本地 Notebook

```bash
cd courses/ai-foundations
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jupyterlab
jupyter lab notebooks/
```

也可用 VS Code 打开 Notebook，选择 Python 3 kernel 后 Run All。每讲自包含，提交时不保存执行输出；安装 Jupyter 需要网络，执行核心代码不需要。

## 本地 Slidev

课件为兼容 Math Studio 版本的独立 Slidev Markdown；不修改既有 Math Studio 站点、Worker、部署配置或课程编号。首次安装需要 npm 网络访问；当前模块不自动部署。

```bash
cd courses/ai-foundations/slides
npm ci
npm run dev
# 构建静态文件（可选）
npm run build
```

## 离线验收

从仓库根目录运行（仅需 Python 3）：

```bash
python3 -m unittest discover -s tests -p 'test_ai_foundations.py' -v
```

测试检查 Notebook 结构、元数据、清空输出、导航、每课独立标准库执行和课件覆盖。它不是 Jupyter 界面渲染或 Cloudflare 发布证明。独立的 AI Foundations CI 同时使用锁文件编译 Slidev；实际结果以对应 GitHub Actions run 为准。

## 结课综合项目

[从数据到可信回归评估](projects/regression/README.md)：独立完成训练、验证、测试拆分，正则参数选择、常数基线和 JSON 实验报告。提供初始代码与可运行参考实现；不新增课次，不使用 GPU 或第三方依赖。建议完成第 07 讲后进行，60–90 分钟。

## 教材与补充路线

- [UC Berkeley CS188](https://inst.eecs.berkeley.edu/~cs188/textbook/)：搜索、对抗搜索、逻辑、概率、MDP 与 RL。
- [Stanford CS229](https://cs229.stanford.edu/)：风险、回归、生成式/判别式模型和聚类。
- [Artificial Intelligence: A Modern Approach](https://aima.cs.berkeley.edu/)：经典人工智能知识体系。

完成后建议进一步学习神经网络、反向传播、Attention、Transformer、策略梯度、Actor-Critic、PPO 和 GRPO。本课程尚不包含完整大模型训练或 GPU 工程实验。

下一课系：[Deep Learning Studio · 深度学习基础课](../deep-learning/README.md)，从神经元、梯度与反传到可训练 Transformer。
