# AI Infra Studio · 大模型基础设施工程

接续 [LLM Studio](../llm-studio/README.md) 与 [Post-Training Studio](../post-training/README.md)。第一阶段完成 8 讲 CPU 教学实验，区分数值等价、理论上限、模拟资源和真实设备指标。

## 第一阶段（8 讲）

| 课次 | Notebook | 教学重点 |
| --- | --- | --- |
| 01 | [GPU 架构与 SIMT](notebooks/01-gpu-simt.ipynb) | SM、线程块、warp、lane 分层 |
| 02 | [CUDA Kernel 与 Grid-stride Loop](notebooks/02-cuda-kernel-indexing.ipynb) | grid / block / thread 的索引 |
| 03 | [HBM、Cache、Shared Memory 与访存合并](notebooks/03-memory-hierarchy.ipynb) | 内存层级和数据复用 |
| 04 | [GEMM、算子融合与 Roofline](notebooks/04-gemm-roofline.ipynb) | 算术强度 FLOPs/byte |
| 05 | [FP32、FP16、BF16、FP8 与量化边界](notebooks/05-numeric-formats.ipynb) | 指数范围和有效精度 |
| 06 | [训练显存账本与 OOM 预算](notebooks/06-training-memory.ipynb) | 权重、梯度、优化器状态分别计量 |
| 07 | [DDP 数据并行与梯度归一化](notebooks/07-data-parallel.ipynb) | 副本、数据分片、梯度同步 |
| 08 | [TP 张量并行：行切分与列切分](notebooks/08-tensor-parallel.ipynb) | 列切分、输出拼接 |

每讲建议 30–40 分钟：问题与图解 5 分钟，公式手算 10 分钟，实验 15 分钟，修改参数并口述 5–10 分钟。每讲独立运行。

## 运行方式

在仓库根目录安装 JupyterLab 后运行：

~~~bash
jupyter lab courses/ai-infra/notebooks/
python3 -m unittest discover -s tests -p 'test_ai_infra_course.py' -v
~~~

8 讲仅使用标准库。真实 CPU DDP 专题需要 PyTorch CPU 2.6.0、允许本地进程通信的环境；两进程仅使用本机合成数据：

~~~bash
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python -m torch.distributed.run --standalone --nproc-per-node=2 courses/ai-infra/labs/ddp_cpu.py
~~~

[DDP 代码](labs/ddp_cpu.py) 比较真实 Gloo DDP 的不等样本梯度与单进程全局均值，另验证错误的 rank 等权平均确实不等价。没有 GPU、NCCL 或跨机测量。

## Slidev 投屏

复用 AI Foundations 依赖锁文件：

~~~bash
npm ci --prefix courses/ai-foundations/slides
cd courses/ai-foundations/slides
npm exec -- slidev ../../ai-infra/slides/slides.md
npm exec -- slidev build ../../ai-infra/slides/slides.md --out ../../ai-infra/slides/dist
~~~

## 后续路线（未实现）

09 Pipeline Parallel（GPipe/1F1B 与 bubble）；10 ZeRO/FSDP；11 Collective 与 NCCL；12 PCIe/NVLink/RDMA/RoCE；13 vLLM；14 SGLang；15 Kubernetes GPU Operator/DRA；16 GPU 调度与多租户；17 GPU 遥测与性能排查；18 综合推理平台。

## 验收与边界

专项 CI 强制执行 8 个 Notebook 的真实 kernel、标准库断言、Slidev 构建和独立 CPU Gloo DDP。真实状态以对应 Actions run 为准，不把工作流定义当作通过。无真实 CUDA kernel、GPU 显存或带宽、NCCL、厂商设备、Kubernetes GPU 资源、生产推理服务实测。GPU/集群实践仅限授权隔离环境，按实际软件硬件版本记录证据，不将理论数字当实测。后续阶段明确区分模拟、真实 CPU、真实 GPU 和生产级验证。

[返回统一学习路线](../README.md)
