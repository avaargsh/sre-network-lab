# Deep Learning Studio · 深度学习基础课

**从神经元、计算图到一个可训练的 Tiny Decoder Language Model。** 适合具备 Python 编程基础的学习者。先修 [Math Studio](../math-for-programmers/README.md)（线代、函数导数、概率、优化）及 [AI Foundations](../ai-foundations/README.md)（机器学习、损失、泛化）。下一阶段：[LLM Studio](../llm-studio/README.md)（Tokenizer、GPT、预训练与推理工程）。

## 课程地图

| 课次 | Notebook | 模块 | 实验环境 |
| --- | --- | --- | --- |
| 01 | [感知机与神经元](notebooks/01-perceptron.ipynb) | 神经网络基本构件 | Python 标准库 |
| 02 | [激活函数：Sigmoid、ReLU、GELU、SiLU](notebooks/02-activations.ipynb) | 神经网络基本构件 | Python 标准库 |
| 03 | [多层感知机与 XOR](notebooks/03-mlp.ipynb) | 神经网络基本构件 | Python 标准库 |
| 04 | [损失函数、Softmax 与交叉熵](notebooks/04-losses.ipynb) | 神经网络基本构件 | Python 标准库 |
| 05 | [计算图与最小自动微分引擎](notebooks/05-autodiff.ipynb) | 训练原理 | Python 标准库 |
| 06 | [反向传播与数值梯度校验](notebooks/06-backpropagation.ipynb) | 训练原理 | Python 标准库 |
| 07 | [SGD、Momentum、Adam 与 AdamW](notebooks/07-optimizers.ipynb) | 训练原理 | Python 标准库 |
| 08 | [权重初始化与梯度消失/爆炸](notebooks/08-initialization.ipynb) | 训练原理 | Python 标准库 |
| 09 | [BatchNorm、LayerNorm 与 RMSNorm](notebooks/09-normalization.ipynb) | 训练稳定性与网络结构 | Python 标准库 |
| 10 | [Dropout、权重衰减与过拟合](notebooks/10-regularization.ipynb) | 训练稳定性与网络结构 | Python 标准库 |
| 11 | [卷积神经网络：卷积、池化与特征图](notebooks/11-convolution.ipynb) | 训练稳定性与网络结构 | Python 标准库 |
| 12 | [序列模型：RNN、LSTM 与 GRU](notebooks/12-recurrent.ipynb) | 训练稳定性与网络结构 | Python 标准库 |
| 13 | [注意力机制：Q、K、V 与因果掩码](notebooks/13-attention.ipynb) | 序列与语言模型 | Python 标准库 |
| 14 | [Transformer Block：多头、残差、FFN](notebooks/14-transformer.ipynb) | 序列与语言模型 | Python 标准库 |
| 15 | [PyTorch 工程：Dataset、DataLoader 与训练验证](notebooks/15-pytorch-training.ipynb) | 序列与语言模型 | PyTorch CPU |
| 16 | [综合实战：从零训练 Tiny Decoder Language Model](notebooks/16-tiny-language-model.ipynb) | 序列与语言模型 | PyTorch CPU |

## 教学节奏

每讲约 30–40 分钟。0–5 分钟用开场问题建立直觉，5–15 分钟推导关键公式并手算，15–25 分钟运行 Notebook，25–30 分钟改变参数、比对断言并复述。综合实验可延长至 40 分钟。先看 [Slidev 课件](slides/slides.md)，再实际运行 Notebook。讲师备注列出了参考答案，播放时先不要展示。每课都自包含，无需先运行其他 Notebook。

## 本地 Jupyter

建议 Python 3.12，创建独立环境。不需要 GPU 或 CUDA，不下载数据集：

```bash
cd courses/deep-learning
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jupyterlab
# 第 15–16 讲的实际 CPU 验收版本为 PyTorch 2.6.0+cpu（Linux x86_64）；其他系统参见官方安装指南。
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
jupyter lab notebooks/
```

前 14 讲可用纯 Python 3 独立运行；第 15–16 讲需要 PyTorch。核心实验固定种子、使用合成数据与 CPU；不保证跨所有硬件、版本逐位相同。实际 GPU 算子、模型性能和部署不在本课范围内。安装依赖需要网络，实验不需要。

## Slidev 投屏课件

本课复用 AI Foundations 已锁定的 Slidev 53.2.1 与主题依赖，不为另一套课程重复保存锁文件。Node.js ≥22.12。进入仓库根目录运行：

```bash
npm ci --prefix courses/ai-foundations/slides
cd courses/ai-foundations/slides
npm exec -- slidev ../../deep-learning/slides/slides.md
# 生成本课程静态课件
npm exec -- slidev build ../../deep-learning/slides/slides.md --out ../../deep-learning/slides/dist
```

本模块不修改已有 Cloudflare Workers 配置，也不会自动部署。

## 离线与 CPU 验收

仓库根目录：

```bash
python3 -m unittest discover -s tests -p 'test_deep_learning_course.py' -v
# 安装 CPU PyTorch 后，在相应 Python 环境中执行两讲真实训练（严格要求 PyTorch）。
DEEP_LEARNING_REQUIRE_TORCH=1 python3 -m unittest discover -s tests -p 'test_deep_learning_course.py' -v
```

默认检查 Notebook 结构、编号、导航、标准库独立执行及所有 Python 代码语法；PyTorch 未安装时，真实训练测试明确跳过。严格模式中缺依赖会失败，专项 CI 安装 CPU PyTorch 并执行两讲，不将跳过记为通过。CI 还构建 Slidev。测试只证明这些固定教学算例；Jupyter GUI、真 GPU、生产训练以及网站部署需单独验证。

## 参考资料

- [Dive into Deep Learning](https://d2l.ai/)：深度学习基本原理。
- [PyTorch Learn the Basics](https://docs.pytorch.org/tutorials/beginner/basics/)：框架、数据、自动微分与训练。
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762)：Transformer 原始论文。
- [Decoupled Weight Decay Regularization](https://arxiv.org/abs/1711.05101)：AdamW。
- [PyTorch 安装指南](https://pytorch.org/get-started/locally/)：平台兼容参考。
