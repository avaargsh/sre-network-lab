# Post-Training Studio · 大模型后训练原理与工程

**从 SFT、参数高效微调，到偏好学习、PPO/GRPO 与评估发布门禁。** 接续 [LLM Studio](../llm-studio/README.md)，建议先掌握其因果训练目标、GPT、训练工程、解码与评估，以及 [AI Foundations](../ai-foundations/README.md) 的强化学习。所有核心实验独立、使用合成数据和 CPU；不下载模型权重、真实用户数据或访问训练集群。

~~~text
预训练策略 → 指令数据 → SFT（监督）
                    ├─ LoRA / 量化基座（参数与资源策略）
                    ├─ 偏好对 → DPO（离线偏好优化）
                    └─ 奖励模型 / 可验证规则
                          → Rollout → PPO / GRPO（在线策略更新）
                                  → 独立评估 → PASS / HOLD
~~~

图示为概念路径，不要求所有部署都逐项采用，也不代表本课程已经在同一个真实 LLM 上完成全流程。

## 课程地图

| 课次 | Notebook | 模块 | 环境 |
| --- | --- | --- | --- |
| 01 | [指令数据：Chat Template 与监督掩码](notebooks/01-instruction-data.ipynb) | 指令微调 | Python 标准库 |
| 02 | [SFT：助手响应的掩码监督训练](notebooks/02-supervised-finetuning.ipynb) | 指令微调 | PyTorch CPU |
| 03 | [LoRA：低秩更新、冻结与合并](notebooks/03-lora.ipynb) | 参数高效微调 | PyTorch CPU |
| 04 | [QLoRA：4-bit 基座、反量化与精度边界](notebooks/04-qlora-concepts.ipynb) | 参数高效微调 | Python 标准库 |
| 05 | [偏好数据与 Bradley–Terry 奖励模型](notebooks/05-reward-model.ipynb) | 偏好学习 | PyTorch CPU |
| 06 | [DPO：参考策略与直接偏好优化](notebooks/06-dpo.ipynb) | 偏好学习 | PyTorch CPU |
| 07 | [在线 RL：Rollout、Reward 与 REINFORCE](notebooks/07-policy-gradient.ipynb) | 强化学习 | Python 标准库 |
| 08 | [PPO：优势估计、重要性比率与裁剪](notebooks/08-ppo-gae.ipynb) | 强化学习 | Python 标准库 |
| 09 | [GRPO：同 Prompt 组内优势与 KL](notebooks/09-grpo-objective.ipynb) | 强化学习 | Python 标准库 |
| 10 | [手写 GRPO：在线 Rollout 与真实策略更新](notebooks/10-grpo-training.ipynb) | 强化学习 | PyTorch CPU |
| 11 | [Rollout 工程：策略版本、完整组与可验证奖励](notebooks/11-rollout-contract.ipynb) | 工程与评估 | Python 标准库 |
| 12 | [后训练验收：奖励、独立评估、回归与发布门禁](notebooks/12-evaluation-gates.ipynb) | 工程与评估 | Python 标准库 |

## 教学与验收路径

每讲 30–40 分钟，第 2、3、10 讲可延长。先用 [Slidev 课件](slides/slides.md) 讲明一个问题、公式和直觉，再独立运行 Notebook；修改一项参数，预测、测量、记录，最后关闭参考答案做一分钟口述。

- **01–02 指令微调**：手画 chat template 与 label shift；只监督助手输出和 EOS；实测留出模板。
- **03–04 参数高效微调**：推导低秩参数量，证明冻结和 merge 等价；量化存储和反量化，区分均匀 INT4 与 NF4。
- **05–06 偏好学习**：学习奖励排序、冻结参考、DPO 目标。理解离线偏好和在线 rollout 的区别。
- **07–10 RL**：策略梯度、baseline、GAE、PPO 有符号 clip、GRPO 组内优势；第 10 讲真实 CPU 更新离散单 token 策略，明确非真实 LLM/verl 训练。
- **11–12 工程与评估**：防止错版或不完整 rollout，独立评估质量并按门槛 PASS/HOLD。

## Jupyter 运行

建议 Python 3.12。依赖安装需网络；运行实验无 GPU、网络或集群依赖。

~~~bash
cd courses/post-training
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jupyterlab
# 第 02/03/05/06/10 讲需要 CPU PyTorch；验收版本 Linux x86_64 2.6.0+cpu。
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
jupyter lab notebooks/
~~~

其他系统参考 [PyTorch 安装指南](https://pytorch.org/get-started/locally/)。其余 7 讲仅需标准库。

## Slidev 投屏

复用 AI Foundations 锁定的 Slidev 53.2.1 工具链，Node.js ≥22.12。不改既有 Math Studio 网页部署。

~~~bash
npm ci --prefix courses/ai-foundations/slides
cd courses/ai-foundations/slides
npm exec -- slidev ../../post-training/slides/slides.md
npm exec -- slidev build ../../post-training/slides/slides.md --out ../../post-training/slides/dist
~~~

## 自动化验收

仓库根目录运行：

~~~bash
python3 -m unittest discover -s tests -p 'test_post_training_course.py' -v
POST_TRAINING_REQUIRE_TORCH=1 python3 -m unittest discover -s tests -p 'test_post_training_course.py' -v
~~~

默认检查结构、语法、标准库实验及导航；未安装 torch 时明确跳过五个真实训练实验。专项 CI 安装 CPU PyTorch 并设置严格变量，同时安装 nbformat/nbclient/ipykernel、设置 `POST_TRAINING_REQUIRE_JUPYTER=1` 要求 12 个真实 Jupyter kernel 执行及 schema 验证；构建 Slidev。不将跳过视为通过。核查 [本地验收记录](VERIFICATION.md)，远端结果以 Actions 为准。

## 结课综合实践

| 交付证据 | 验收标准 |
| --- | --- |
| 数据 | 至少一个多轮样本的输入、标签、mask 手算与代码一致；标出用户、助手及 EOS。 |
| SFT/LoRA | 留出模板 CE、助手准确率；可训练参数数、冻结断言和 merged 前向误差。 |
| 偏好 | chosen/rejected 定义，奖励模型的 held-out 排名；DPO 前后概率、参考是否冻结。 |
| RL | 写出 policy gradient、GAE 与 signed clip；GRPO 组内优势、旧/当前/参考区分、不同奖励和 KL 的统计。 |
| 工程 | 构造不完整组、重复样本或 stale policy，验证不进入训练；提供独立评估的回归门禁。 |

这是独立算例组成的验收项目，不应将五种教学模型拼接为一个已训练的真实 LLM。若进入真实后训练，先冻结数据和模型版本，明确硬件、软件版本、资源隔离、停止条件和留出任务；记录实际运行证据。

## 已有高阶教学材料：Qwen3 / verl / GRPO

项目先前的 [PR #24：Qwen3-4B 与 verl/LoRA/GRPO Workshop](https://github.com/avaargsh/sre-network-lab/pull/24) 是独立待合并 GPU 专题。该材料在其分支上有 3 个 CPU 算例通过，AMD ROCm/GPU 端到端训练尚未验收。本课程不复制或覆盖该 PR；完成第 1–12 讲后再阅读它，真正运行 GPU 版本须使用授权独占环境、核对兼容矩阵和版本。不得将 CPU 结果视为 GPU 训练通过。

## 原始资料

- [InstructGPT](https://arxiv.org/abs/2203.02155)；[LoRA](https://arxiv.org/abs/2106.09685)；[QLoRA](https://arxiv.org/abs/2305.14314)
- [Learning to summarize from human feedback](https://arxiv.org/abs/2009.01325)；[DPO](https://arxiv.org/abs/2305.18290)
- [GAE](https://arxiv.org/abs/1506.02438)；[PPO](https://arxiv.org/abs/1707.06347)；[DeepSeekMath / GRPO](https://arxiv.org/abs/2402.03300)

**证据边界：** 不含真实大模型 GPU 微调、NF4 算子、多 token PPO/GRPO、verl/Ray/vLLM 实际分布式训练、生产模型发布或线上回归验证。这些在后续 AI Infra Studio 按实际设备验收。

[返回统一学习路线](../README.md)
