# LLM Studio · 本地验收记录

本文件记录本次课程实现阶段可重复的本地检查；CI 状态应以对应 PR 的 Actions run 为准。

- 环境：Linux x86_64，Python 3.12.16，PyTorch 2.6.0+cpu，Node 24.22.3，Slidev 53.2.1。
- 标准库实验以 `python -S` 独立进程运行；四个 Torch Notebook 用 CPU 执行，所有检查均使用合成数据。
- 13 个 Notebook 通过 nbformat 5.11.1 schema 验证，原始文件未保存执行输出。TCP/IPC 本地套接字在当前执行环境被拒绝（Operation not permitted），因此本地真实 Jupyter kernel 未验收；CI 配置严格 kernel gate。

| 课次与证据 | 本地结果 | 边界 |
| --- | --- | --- |
| 01–05/09/11–13 标准库独立执行 | 9/9 通过 | 固定教学算例 |
| 06 GPT | 20,800 参数；logits (2, 4, 5)，未来改写不影响先前 logits | 小型模型 |
| 07 真实 CPU 预训练 | 140 次更新；验证 CE 1.701946139 → 0.001814098，PPL 1.001815745；生成 `deabcdea` | 周期合成序列，独立文档仍共享子串 |
| 08 累积与恢复 | 6 个有效 targets 的梯度等价；恢复/未中断第二步 loss 均为 0.953840196；参数逐位相同 | 固定 CPU 实验，不保证跨设备复现 |
| 10 KV Cache | 整段、单 token、混合分块输出一致；最大绝对差 5.9604645e-8；FP32 cache payload 7,168 B | 动态拼接缓存，不是性能 benchmark |
| 11 资源账本 | MHA 8 GiB，GQA 2 GiB；最大量化误差 0.005276 | 公式及量化算例，不是显存实测 |
| 12 调度 | 静态/连续批 makespan 12/9 ticks | 离散模拟，不是生产延迟 |
| 13 评估 | 合成候选 4/6 → 5/6 exact，TTFT p95 130 → 200 ms | 手工日志，不是模型或服务实测 |
| Slidev | 28 页课件构建成功 | 未检验浏览器显示/布局；未部署 |

## 重跑本地检查

~~~bash
python3 -m unittest discover -s tests -p 'test_llm_studio_course.py' -v
# 使用已安装 torch==2.6.0 CPU 的 Python：
LLM_STUDIO_REQUIRE_TORCH=1 python3 -m unittest discover -s tests -p 'test_llm_studio_course.py' -v
npm ci --prefix courses/ai-foundations/slides
cd courses/ai-foundations/slides
npm exec -- slidev build ../../llm-studio/slides/slides.md --out ../../llm-studio/slides/dist
~~~

对于允许 kernel 本地通信的环境，安装 `nbformat==5.11.1 nbclient==0.11.0 ipykernel==7.4.0` 后，在仓库根目录额外设置 `LLM_STUDIO_REQUIRE_JUPYTER=1` 与 `LLM_STUDIO_REQUIRE_TORCH=1`，执行上面的 unittest 命令。CI 使用两项严格 gate。

不声称已完成自然语言能力评测、真实 GPU/集群/分布式训练、vLLM 上线服务、JupyterLab GUI 或 Cloudflare 部署。
