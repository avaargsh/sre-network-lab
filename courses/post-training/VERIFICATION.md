# Post-Training Studio · 本地验收记录

记录本轮开发的固定算例；远端 CI 状态以 PR 对应 Actions run 为准。

环境：Linux x86_64，Python 3.12.16，PyTorch 2.6.0+cpu，Slidev 53.2.1，Node.js 24.22.3。数据全部为合成数据。

本地独立 Python 进程执行 7/7 标准库、5/5 真实 CPU 更新实验通过。12/12 Notebook 通过 nbformat 5.11.1 schema 校验，26 页 Slidev 静态构建成功；上游 LLM Studio 的导航、共享模型定义及标准库回归通过（常规 Python 模式不含 torch/kernel）。未做浏览器视觉或在线部署验收。

| 检查项 | 首次实际输出 |
| --- | --- |
| 01 Chat Template | 多轮助手标签 [3,4,92,8,92]，拒绝非法 role 与特殊 token |
| 02 SFT（小型 GRU） | 留出 4 个模板样本 CE 2.193220 → 0.000366874；助手首 token 准确率 0 → 1 |
| 03 LoRA | 可训练 44 / 120；合成目标 MSE 0.665950 → 6.126e-12；基座冻结且 merge 数值一致 |
| 04 均匀 INT4 | 7 个 FP32 数值 28 B；4 B nibble payload + 4 B 示例 scale；最大误差 0.1（非 NF4） |
| 05 奖励排序 | 留出 pair loss 1.410791 → 0.009905；2/2 排序正确；奖励平移不变 |
| 06 DPO（单 token logits） | chosen 概率 0.214478 / 0.229168 → 0.985019 / 0.987672；loss 0.693147 → 0.023072；reference 不变 |
| 07 策略梯度 | 理论梯度 0.221713；MC 0.222580；特例最佳 baseline 方差 0 |
| 08 PPO / GAE | GAE [0.592, 0.6]；正、负 advantage 裁剪案例均符合期望 |
| 09 GRPO | 组内优势和为零；当前采样的 k3 期望与精确 KL 同为 0.183787 |
| 10 单 token GRPO 风格策略更新 | 正确响应概率 0.25 / 0.25 → 0.998276 / 0.998100；精确 KL 1.371107；195 个零方差组 |
| 11 Rollout 契约 | 拒绝不完整、重复、旧版本、混 prompt 和 NaN 五类无效组 |
| 12 独立评估（合成日志） | 准确率 4/6 → 6/6，因格式、关键退化和长度门槛 HOLD |

实际实验并非同一个 LLM 的连续 SFT/DPO/GRPO 训练；SFT 是小型 GRU 模型，DPO/GRPO 是上下文 logits 表；PPO 为数值解析，QLoRA 仅均匀 INT4 教学量化。不能将这些结果当作真实 Qwen3、NF4、GPU 兼容性、训练稳定性或生产模型能力。

## 重跑

~~~bash
python3 -m unittest discover -s tests -p 'test_post_training_course.py' -v
POST_TRAINING_REQUIRE_TORCH=1 python3 -m unittest discover -s tests -p 'test_post_training_course.py' -v
npm ci --prefix courses/ai-foundations/slides
cd courses/ai-foundations/slides
npm exec -- slidev build ../../post-training/slides/slides.md --out ../../post-training/slides/dist
~~~

在允许 kernel 本地通信的环境，安装 `nbformat==5.11.1 nbclient==0.11.0 ipykernel==7.4.0`，回仓库根目录，同时设置 `POST_TRAINING_REQUIRE_JUPYTER=1`、`POST_TRAINING_REQUIRE_TORCH=1` 执行 unittest。CI 使用严格 kernel 与 CPU 更新门禁；本地环境禁止 TCP/IPC 套接字，不能将新进程执行冒充 kernel 实测。
