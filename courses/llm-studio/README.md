# LLM Studio · 大语言模型原理与工程

**从 Tokenizer、数据与训练目标，到手写 GPT、预训练恢复、KV Cache 和推理服务评估。** 接续 [Deep Learning Studio](../deep-learning/README.md)；建议先熟练掌握 [Math Studio](../math-for-programmers/README.md) 的矩阵、概率和优化，[AI Foundations](../ai-foundations/README.md) 的评估与泛化，以及 Deep Learning 第 13–16 讲。课程侧重可验证的计算与工程，不调用在线模型，不下载现成模型或数据集。

## 课程地图

| 课次 | Notebook | 模块 | 环境 |
| --- | --- | --- | --- |
| 01 | [Tokenizer：字符、字节与 Token ID](notebooks/01-tokenizer-bytes.ipynb) | 数据与目标 | Python 标准库 |
| 02 | [BPE：从字节词表学习子词](notebooks/02-byte-pair-encoding.ipynb) | 数据与目标 | Python 标准库 |
| 03 | [语料、去重、切分与序列 Packing](notebooks/03-corpus-packing.ipynb) | 数据与目标 | Python 标准库 |
| 04 | [因果语言模型目标与 Perplexity](notebooks/04-language-model-objective.ipynb) | 数据与目标 | Python 标准库 |
| 05 | [位置编码：绝对位置与 RoPE](notebooks/05-rotary-position.ipynb) | GPT 架构 | Python 标准库 |
| 06 | [手写 GPT：RMSNorm、RoPE、MHA 与 SwiGLU](notebooks/06-gpt-from-scratch.ipynb) | GPT 架构 | PyTorch CPU |
| 07 | [综合实战：从零预训练 GPT](notebooks/07-pretrain-tiny-gpt.ipynb) | 训练与恢复 | PyTorch CPU |
| 08 | [梯度累积与可恢复训练](notebooks/08-gradient-accumulation-checkpoint.ipynb) | 训练与恢复 | PyTorch CPU |
| 09 | [解码：Greedy、Temperature、Top-k、Top-p](notebooks/09-decoding-strategies.ipynb) | 推理与评估 | Python 标准库 |
| 10 | [Prefill、Decode 与 KV Cache 一致性](notebooks/10-kv-cache.ipynb) | 推理与评估 | PyTorch CPU |
| 11 | [推理资源账本：参数、KV、GQA 与量化](notebooks/11-inference-memory.ipynb) | 推理与评估 | Python 标准库 |
| 12 | [推理调度：静态批处理与连续批处理](notebooks/12-serving-scheduler.ipynb) | 推理与评估 | Python 标准库 |
| 13 | [LLM 评估：留出集、质量、拒答与延迟](notebooks/13-evaluation.ipynb) | 推理与评估 | Python 标准库 |

## 学习与验收路径

- **01–04 数据与目标**：能解释 token ID、merge rank、文档边界、padding/loss mask、PPL 分母。
- **05–06 GPT 架构**：手算 RoPE 相对位置性质，画出 decoder block，核验参数量、shape 与因果不变性。
- **07–08 训练与恢复**：用真实 CPU 梯度降低留出集 CE，生成周期序列，并通过梯度累积与 checkpoint 中断恢复断言。
- **09–13 推理与评估**：解释采样、缓存等价、KV payload 资源计算、调度与质量/延迟指标。区分真实张量实验、理论预算、离散模拟、合成评估日志。

每讲 30–40 分钟（第 6、7、10 讲可延长到 50 分钟）：5 分钟问题，10 分钟原理和手算，15 分钟 Notebook，10 分钟改参数与复述。每讲自包含；第 6、7、10 讲共享同一模型定义的自包含副本（测试检查一致）。先看 [Slidev 课件](slides/slides.md)，后运行 Notebook。**先关闭参考答案，尝试预测并口述，再核对数值。**

## Jupyter 运行

建议 Python 3.12；实验无 GPU、集群或网络依赖。首次安装工具需要网络。

~~~bash
cd courses/llm-studio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jupyterlab
# 第 06/07/08/10 讲需要 CPU PyTorch；验收使用 Linux x86_64 2.6.0+cpu。
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
jupyter lab notebooks/
~~~

其他平台按 [PyTorch 安装指南](https://pytorch.org/get-started/locally/) 选择对应 CPU 版本。第 01–05、09、11–13 讲仅使用 Python 标准库；无需前序 notebook 的文件、权重或变量。

## Slidev 投屏

复用 AI Foundations 锁定的 Slidev 53.2.1 依赖；Node.js ≥22.12。

~~~bash
npm ci --prefix courses/ai-foundations/slides
cd courses/ai-foundations/slides
npm exec -- slidev ../../llm-studio/slides/slides.md
npm exec -- slidev build ../../llm-studio/slides/slides.md --out ../../llm-studio/slides/dist
~~~

## 自动化验收

在仓库根目录运行：

~~~bash
python3 -m unittest discover -s tests -p 'test_llm_studio_course.py' -v
# 在安装 CPU PyTorch 的环境中：
LLM_STUDIO_REQUIRE_TORCH=1 python3 -m unittest discover -s tests -p 'test_llm_studio_course.py' -v
~~~

默认检查结构、代码语法、九讲标准库实验、导航与共享模型；如果 PyTorch 未安装，明确跳过四个真实张量实验。严格模式缺依赖则失败；专项 CI 安装 CPU PyTorch 验证四讲并构建 Slidev，同时安装 nbformat/nbclient/ipykernel，设置 `LLM_STUDIO_REQUIRE_JUPYTER=1` 要求全部 Notebook 通过真实 kernel 执行及格式校验。普通本地测试按 code cell 顺序在新进程执行；kernel 验收需本地通信套接字，仍不等同于 JupyterLab GUI 验收。复现结果可能因平台和浮点舍入略有差异。

**证据边界：** 第 7 讲是 5 符号周期序列任务，不是自然语言能力评测；第 11 讲是理论 payload 与量化误差、第 12 讲是调度模拟、第 13 讲是合成日志评估，均不代表真实 GPU 资源/吞吐或线上 SLO。本课程未实现分布式预训练、真实 vLLM 服务、生产权重或 RAG；SFT、LoRA、DPO/PPO/GRPO 的独立 CPU 教学实验见 [Post-Training Studio](../post-training/README.md)，GPU 和分布式工程由后续 AI Infra 模块建设。沿用既有 Math Studio 网页部署，不动 Cloudflare 配置。

## 结课实践与验收表

用第 6–10 讲作为一个完整的教学项目，提交一份小型实验报告：

| 证据 | 要求 |
| --- | --- |
| 数据与目标 | 画出 token → x/y → logits → masked cross entropy，给出数据切分规则与有效 token 统计。 |
| 架构 | 列出每层 Q/K/V 和 logits 形状、参数量，展示未来 token 改写测试。 |
| 训练 | 记录随机种子、模型配置、训练/验证 CE，生成固定 prompt 的样例；用实测而非预期填写。 |
| 恢复与推理 | 比较完整/累积梯度，演示中断后恢复；记录完整与缓存前向误差及实际 KV payload。 |
| 服务与评估 | 对同一请求 trace 比较 TTFT/E2E/TPOT，并同时报告正确率、拒答、覆盖和时延；明确哪些是真实运行，哪些是模拟。 |

[本轮本地验收记录](VERIFICATION.md) 可作为证据表参考。完成后应能够用 5 分钟从输入文本一直讲到生成、缓存、调度和评估。

## 原始资料与延伸阅读

- [Sennrich et al., Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162/)
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762)；[RoFormer](https://arxiv.org/abs/2104.09864)
- [RMSNorm](https://arxiv.org/abs/1910.07467)；[GLU Variants Improve Transformer](https://arxiv.org/abs/2002.05202)
- [GQA](https://arxiv.org/abs/2305.13245)；[PagedAttention](https://arxiv.org/abs/2309.06180)；[Orca](https://www.usenix.org/conference/osdi22/presentation/yu)
- [Holistic Evaluation of Language Models](https://arxiv.org/abs/2211.09110)
- [PyTorch Tutorials](https://docs.pytorch.org/tutorials/)

[返回统一学习路线](../README.md)
