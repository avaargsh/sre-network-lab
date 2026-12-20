# Math Studio · 程序员数学通识课

**先讲为什么，再讲是什么，最后用代码证明理解。** 面向具备编程基础的学习者，每课约 25–30 分钟。不是刷题课程，而是培养数学直觉、工程表达与数值实验能力。

本模块与 SRE Network Lab 的 Kubernetes 网络实验独立：所有核心代码仅使用 Python 标准库，不需要 Kubernetes、Docker、root 或外部服务。

## 统一课程与在线编程入口

完整仓库已包含六个模块共 88 讲，四个核心 AI 模块提供 24 个知识点的 L1/L2/L3 三级编程练习（72 道、360 组公开测试）。从统一站点 `learning-path.html` 进入 `practice.html`，支持题目独立判题、本地答题记录与代码草稿恢复。详见[统一课程学习指南](../README.md#在线编程题库与本地学习记录)。本页后部的分批建设记录保留历史增量，不代表当前题库总量。

## 学习路线

| 课次 | Jupyter Notebook | 工程关联 |
| --- | --- | --- |
| 01 | [变量、函数与分段模型](notebooks/01-functions.ipynb) | 业务规则、API |
| 02 | [数字表示与浮点误差](notebooks/02-numbers.ipynb) | 精度、测试 |
| 03 | [方程与数值求解](notebooks/03-equations.ipynb) | 二分法、阈值搜索 |
| 04 | [指数、对数与复杂度](notebooks/04-exponents.ipynb) | 算法复杂度、dB |
| 05 | [三角函数与圆周运动](notebooks/05-trigonometry.ipynb) | 旋转、周期 |
| 06 | [复数与欧拉公式](notebooks/06-complex.ipynb) | 相位、振动 |
| 07 | [极限与收敛](notebooks/07-limits.ipynb) | 数值近似 |
| 08 | [导数与差分](notebooks/08-derivatives.ipynb) | 变化率、梯度 |
| 09 | [积分与累积](notebooks/09-integrals.ipynb) | 速度积分、计量 |
| 10 | [微分方程与动态系统](notebooks/10-ode.ipynb) | 电机、热系统 |
| 11 | [向量、点积与矩阵](notebooks/11-vectors.ipynb) | Embedding、线性层 |
| 12 | [线性变换与特征值](notebooks/12-eigenvalues.ipynb) | 坐标变换 |
| 13 | [概率、条件概率与 Bayes](notebooks/13-probability.ipynb) | 告警、分类 |
| 14 | [统计量与数据分布](notebooks/14-statistics.ipynb) | SRE 延迟、P95 |
| 15 | [优化与梯度下降](notebooks/15-optimization.ipynb) | 模型训练 |
| 16 | [采样、DFT 与傅里叶思想](notebooks/16-fourier.ipynb) | 频谱 |
| 17 | [拉普拉斯、传递函数与频率响应](notebooks/17-control.ipynb) | Bode/Nyquist |
| 18 | [数学建模与机器学习](notebooks/18-machine-learning.ipynb) | 线性回归与推理 |

### 教学节奏

1. 用现实或工程问题开场（3 分钟）。
2. 画图、手算、猜结果（5 分钟）。
3. 说明公式中每个符号的实际意义（5 分钟）。
4. 在 Notebook 中逐个执行代码单元（8 分钟）。
5. 修改参数，先预测结果再验证（4 分钟）。
6. 让听众不看讲义，复述关键概念（5 分钟）。

第一课保留完整口述讲稿；18 讲均设进阶理解、可执行数学断言、预测题、参考答案和一分钟口述。后续每课都是独立教学卡和代码；数学推导、实验假设及数值计算边界均在相应 Notebook 中描述。课堂实验是简化模型，不是生产系统验证。

## 本地运行 Notebook

从仓库根目录进入本模块：

```bash
cd courses/math-for-programmers
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jupyterlab
# 可选：用于第一课、控制理论课的绘图；未安装时自动跳过绘图单元
python -m pip install matplotlib
jupyter lab notebooks/
```

也可用 VS Code 的 Jupyter 扩展打开单个 `.ipynb`，选择 Python 3 kernel，然后执行 Run All。每课自包含，不依赖从其他 Notebook 拷贝执行状态。

## Slidev 授课幻灯片（推荐投屏）

[Slidev 上课与部署指南](slides/README.md) · [Markdown 课件入口](slides/slides.md)

- 18 节精简的原理课件：工程问题、重点公式、图解、预测问题和讲师备注。
- 通过课程地图选课，实验页直接下载对应 Notebook；不要在 PPT 上展示所有实验代码。
- 使用 **Slidev 讲原理 → Jupyter Notebook 做实验 → 复述结果** 的教学节奏。
- 独立构建并部署到 Workers Static Assets，保留下面的网页阅读版。

```bash
cd courses/math-for-programmers/slides
npm ci
npm run dev
```

## 推荐：统一授课站点（Slidev + Notebook）

从同一个站点访问课程目录、Slidev 原理课件、详细阅读页与 Notebook 下载。幻灯片沿用 [Slidev 授课版](slides/README.md) 的同一组源文件，无需重复维护。

```bash
cd courses/math-for-programmers/slides
npm ci
npm run build:site
npm run preview:site          # http://localhost:8080/
npm run dry-run:site          # 仅验证打包
```

从课程首页选择「打开 Slidev 授课版」，或从任一阅读页选择「打开 Slidev 课件」或「讲师模式」。例如控制理论为 `/slides/#/lesson-17`。Slidev 内可开启讲师模式与页面概览，Notebook 仍用本地 Jupyter/VS Code 运行。

Cloudflare Workers Git 集成（Node.js ≥22.12，Python 3）。Cloudflare 的生产分支独立于 GitHub 默认分支；本项目固定由 `main` 触发部署。Workers Builds 的 Root directory 决定命令执行目录，不能保留 `/` 再使用相对 `slides/` 的命令，否则会在仓库根目录查找不存在的 `slides/package-lock.json`。

| 配置 | 值 |
| --- | --- |
| Git branch | `main`（Cloudflare Workers Builds 的生产分支） |
| Root directory | `courses/math-for-programmers`（相对仓库根目录，不带前导斜杠） |
| Build command | `npm ci --prefix slides && npm run build:site --prefix slides` |
| Deploy command | `npm run deploy:site --prefix slides` |
| Worker name | `sre-lab`（与现有 Cloudflare Worker 服务一致） |
| Config | `wrangler.jsonc` |
| Output directory | `dist` |

统一版使用 hash 路由，避免 SPA 回退吞掉阅读页、下载或不存在的地址。该配置部署到已有的 `sre-lab` Worker；不要改用 `slides/wrangler.jsonc`，它是独立 Slidev 站点的另一套配置。仍可选择下方原有独立阅读版部署，或单独部署 Slidev，但应使用不同 Worker 名称，不要覆盖 `sre-lab`。

## 网页课件（自主阅读版）

```bash
cd courses/math-for-programmers
python3 courseware/build.py
python3 -m http.server 8080 --directory dist
```

浏览 http://localhost:8080/ 。功能：

- 6 模块 / 18 节课程目录，逐课展示公式、讲解、Python 代码。
- 计算绘制的函数、导数、阶跃响应、梯度下降、DFT 和频率响应示意图。
- **讲课模式**：逐页展示，左右方向键翻页，Esc 退出；长代码可以滚动。
- 支持手机阅读、打印、复制代码以及下载对应 Notebook。
- 学习完成状态仅保存到当前浏览器 localStorage；不是账号同步或服务端记录。
- 网页不执行 Python；实际运行由本地 Jupyter 负责。

## Cloudflare Workers 网页阅读版部署

本模块使用 [Workers Static Assets](https://developers.cloudflare.com/workers/static-assets/)，**不需要 Worker JavaScript 后端、数据库、KV 或其他绑定**。配置仅位于此目录，避免影响仓库网络实验。静态站点部署内容为生成的 `dist/`，其中包含 HTML、CSS、JavaScript 与 Notebook 下载文件，不会部署仓库的实验脚本或本地 evidence。

本地构建与部署（需要 Cloudflare 账户、Node.js/npm；部署前可在 wrangler.jsonc 修改 Worker 名称）：

```bash
cd courses/math-for-programmers
python3 courseware/build.py
npx --yes wrangler@4.171.1 login
npx --yes wrangler@4.171.1 deploy
```

本地预览 Worker（Wrangler 版本与已验证的打包版本一致）：

```bash
python3 courseware/build.py
npx --yes wrangler@4.171.1 dev
# 只检查打包，不部署、不上传
npx --yes wrangler@4.171.1 deploy --dry-run
```

通过 Cloudflare Workers Git 集成部署时，连接本仓库并设置：

| 配置 | 值 |
| --- | --- |
| Root directory | `courses/math-for-programmers` |
| Build command | `python3 courseware/build.py` |
| Deploy command | `npx --yes wrangler@4.171.1 deploy` |
| Config | 此目录的 `wrangler.jsonc` |

生产分支由部署者选择。部署前请确认 Worker 名称不会覆盖其他同名站点。不需要填写 API key 或把任何凭据写入仓库。

## 内容维护与验收

`notebooks/` 是完整实验、模型参数和详细教案的来源。独立的 Slidev 授课版由 `slides/lessons/*.md` 精简组织，变更实验时应同步核对相应幻灯片；网页阅读版生成器读取 Notebook Markdown/代码单元，不执行其中的代码。修改内容时维护 level-two headings 作为讲课页分隔符，保留 `metadata.course` 的编号、模块、标题和 slug。Markdown 渲染支持本课程使用的标题、段落、列表、引用、表格、加粗、行内代码、代码块；不解释原始 HTML。新增不受支持的 Markdown 格式需要同步扩展渲染器。

```text
notebooks/         # 18 个可独立运行的 .ipynb
courseware/        # Python 阅读版构建器、图形、静态样式/交互
slides/            # Slidev 投屏课件、统一站点构建和独立部署
wrangler.jsonc     # Workers Static Assets
dist/              # 生成物（git 忽略）
```

仓库根目录运行：

```bash
python3 -m unittest discover -s tests -p 'test_math_course.py' -v
python3 -m unittest discover -s tests -v
```

以后大模型课程可沿用同样的双源结构：每课 Slidev 保留开场问题、公式、数字算例、流程图、工程重点与讲师备注；Jupyter 保留完整推导、最小实现、参数实验、复述与课后练习。

自动测试检查 Notebook 结构、18 讲独立 Python 代码与数学断言、Slidev/Notebook 进阶主题同步、网页构建、导航/下载完整性与 HTML 转义。专项 CI 强制运行真实 Jupyter kernel（MATH_REQUIRE_JUPYTER=1）及统一站点 build:site。可选 Matplotlib 绘图、浏览器视觉与真实 Cloudflare 部署另行验证。

**2026-12-09 教学修订：** [数学正确性与证据清单](REVISION.md)。

## 交互教学版（本次增量）

- 18 讲概念图与数学图形、四步推导（点击逐步揭示；关闭 JS 时仍可阅读完整推导）。
- 六个参数实验：分段计费、割线导数、Euler、Bayes、梯度下降、三阶闭环极点。全部为本地浏览器数学模型，无服务端执行、无 GPU 或生产设备。
- 每讲前测/后测各一道，附参考答案、课后实践和可下载的 30 分钟分段讲授稿（含板书与互动，不是 30 分钟逐字全文）。
- 三个阶段综合实验说明与验收清单；六大课程入口页先链接仓库，其他五个模块尚未集成完整在线阅读。
- 保留原版 Notebook 和原始 Slidev 课程路由；Slidev 在构建时从同一份数据生成 18 页 v-click 推导，阅读页可直接跳转。现有 Cloudflare 配置不变。

构建后从首页进入上述页面。开发验收：

~~~bash
python3 -m unittest discover -s tests -p 'test_math_pedagogy.py' -v
node tests/test_math_models.cjs
python3 -m pip install playwright==1.51.0
python3 -m playwright install chromium  # 请使用 Playwright 1.51 支持的系统，如 Ubuntu 24.04
python3 courses/math-for-programmers/courseware/build.py
python3 courses/math-for-programmers/courseware/browser_check.py courses/math-for-programmers/dist
~~~

CI 另保留原有数学 Notebook、统一站点与 SRE 回归。此增量不执行任何 Cloudflare 发布。

## 在线 Python 实验与 Cloudflare 静态部署

阅读页直接编辑整讲核心 Python 代码，点击运行，查看真实 CPython/Wasm 输出与数值图形（show_plot）。18 个 Notebook 是核心代码唯一来源，11 讲预置绘图示例；可选 Matplotlib 单元仍在原 Notebook 中。下载当前 .py 包含本地绘图适配器；首页提供完整数学课程源 ZIP、整仓库 main ZIP 和逐讲 Notebook 下载。

浏览器运行时锁定 Pyodide 0.29.3，在构建时通过 npm pack 获取并同站点静态托管，记录 npm integrity，检查单文件 25 MiB 限制；学生运行时不依赖第三方 CDN。隔离 iframe（opaque origin）+ disposable Web Worker，输出以文本/数值渲染，不将代码发送给后端。加载 90 秒、执行 15 秒超时，允许停止重跑。课程只运行自写/可信代码；这不是生产多租户安全沙箱，不承诺对恶意代码或极端内存占用提供完全隔离。标准库教学范围，不自动安装任意第三方包；iOS/Safari 等兼容性另行验证。

~~~bash
cd courses/math-for-programmers/slides
npm ci
npm run build:site
npm run preview:site
npm run dry-run:site
# 已确认 Cloudflare 账号与现有 Worker 归属后，由有权限的维护者发布：
npm run deploy:site
~~~

本地 HTTP 预览需同 Cloudflare 的 _headers 一样对 /python-runtime/* 和 /python-worker.js 返回 Access-Control-Allow-Origin: *，否则 opaque iframe 无法获取运行时。推荐用 courseware/preview.py（如已安装），或使用 Wrangler 本地 dev。直接 file:// 打开不支持 Wasm 运行。

部署使用已有 sre-math-studio Workers Static Assets 配置，不新建 Worker/API，不写入或读取 Cloudflare 密钥。CI 验收真实 Chromium、真实 WASM 和 Wrangler dry-run；实际发布需要账号授权，不能把 dry-run 当已发布。

## 深化教学内容（18 讲）

每讲新增学习目标、手算示范、常见误区及反例、工程迁移与适用条件，并设置 L1 手算、L2 迁移、L3 编程验证共 54 道题（附答案或验收思路）。阅读页与下载讲师稿复用同一 JSON。讲师稿包含可口述解释与停顿、互动提示，仍非完整 30 分钟逐字稿。

三阶段综合实验已提供独立可运行 Python 与 Notebook 参考实现，分别验证计费/数值/几何、动态系统/数值误差、合成告警/统计/频谱/回归。仅使用标准库；先独立完成再查看参考实现，合成数据不作为生产指标。生成站点与数学课程 ZIP 均包括这些项目。


## 统一学习站点

完整仓库构建时，learning-path.html 根据六个课程目录中的 Notebook 自动生成 88 讲阅读页面（数学 18 讲保持原路径）。77 讲标准库实验共用本站 Python/Wasm 执行器，11 讲 PyTorch CPU 实验只提供原始 Notebook、本地安装指南和源码，不虚构浏览器训练。每模块进度分开存储，课程 ID 避免同号课次冲突。完整仓库的 build:site 同时生成六门 Slidev 投屏课件；其他五门使用 decks/<模块>/ 子路径与 hash 路由，逐讲链接到阅读页、讲师模式、Notebook 与在线/本地实验入口。原始独立课件保留不变。数学课程独立 ZIP 缺少其他模块时仍可独立构建，并显示仓库入口。

本轮仍使用现有 npm run build:site 与 Cloudflare 静态资源配置，无新增服务或云密钥。原有 Math Studio 的阅读、进度、Slidev 路径保持不变。
\n\n统一投屏验收：python3 -m unittest discover -s tests -p 'test_unified_decks.py' -v；完整构建后运行 slides/deck_browser_check.py dist（需 Playwright Chromium）。纯阅读构建不展示未生成的课件链接。\n

## 核心 AI 图解试点

深度学习第 13、14 讲与后训练第 09 讲新增概念图、逐步推导、手算、前后测及实时参数实验。Attention 的权重与输出、Transformer 的九阶段矩阵、GRPO 的组内优势均使用本地数值计算。默认结果通过 Node/Python 对照原 Notebook；交互验收在 Chromium 中执行。仅为固定参数教学模型，不声称真实大模型训练或多 token GRPO 验收。其他课程继续使用原有实验入口。

LLM Studio 第 02、05 讲新增 BPE 合并历史与 UTF-8 字节 ID、RoPE 二维旋转图及四维相对点积。固定训练语料、合并平局规则、相邻配对和频率均与原 Notebook 对齐；BPE 字节片段按十六进制显示，非逐 token UTF-8 解码。交互模型不代替生产 tokenizer 或模型长上下文验证。

LLM Studio 第 10 讲新增 KV payload 与矩形因果掩码账本；Post-Training 第 03 讲新增 LoRA 参数量与二维矩阵前向/合并对照。两课保留原本地 PyTorch Notebook，不开放标准库在线编辑器。网页只解释固定教学模型，不训练 LoRA，也不测量真实 GPU cache 性能。默认 KV payload 和 LoRA 参数量与原 Notebook 维度一致；二维 LoRA 数值用独立 Python Fraction 参考验收。

Post-Training 第 06、08 讲新增 DPO 相对冻结参考的单 token 概率与稳定 loss 计算，以及 PPO 有符号裁剪曲线和两步 GAE。DPO 保留原本地 PyTorch 训练；PPO 保留标准库在线 Notebook。A 滑块与 GAE 算例独立，避免误把手动参数当作训练输出；网页不执行梯度更新或承诺 KL 约束。验收使用独立 Python DPO 参考、原 PPO Notebook 函数对照及真实 Chromium。

AI Infra 第 04、06 讲新增 Roofline 双对数理论上界、GEMM/GEMV 流量与分项训练显存账本。默认计算对照原标准库 Notebook；两个 Notebook 保留真实浏览器 Python 执行与下载。峰值和带宽为假设，账本不是实测显存峰值，也不自动推断分片或保证训练成功。新增真实 Chromium 控件、复位、测验和移动端检查。

LLM Studio 第 12 讲新增静态/连续批处理双时间轴、请求级 TTFT/E2E/TPOT、makespan 和槽位工作利用率。可调整 1–4 槽位以及 A 的 prefill/decode 工作量；320 组参数与原 Notebook schedule() 对照（两种策略）。保留真实标准库 Python 执行。离散 tick 与槽位利用率均非真实 GPU 吞吐、延迟或利用率。

AI Infra 第 07 讲新增 DDP 样本分配、局部梯度和、错误 rank 等权平均与全局有效样本归一化。27 组参数对照原 Notebook 数学模型；保留在线 Python 与原本地 labs/ddp_cpu.py 真实 CPU Gloo 实验。网页不执行分布式通信，也不测 NCCL/GPU 性能。

AI Infra 第 08 讲新增 TP 行列矩阵切分、局部结果形状、concat/sum 与重复 bias 反例。12 组设置对照原 Notebook 的 mm()，保留真实标准库在线 Python。非等长分片仅为数学示例，实际框架可能有整除、布局和通信约束；网页不执行真实多 GPU 通信或性能测量。

AI Infra 第 09 讲新增等时长前向 PP 微批次时间轴、stage 数与 microbatch 数滑块、忙碌/空闲时隙和气泡率。256 组设置对照原 Notebook timeline()。网页只模拟前向依赖，不宣称 GPipe/1F1B 完整训练、激活峰值或真实设备性能；保留原在线 Python 与下载。

AI Infra 第 11 讲新增 Ring AllReduce 的 ReduceScatter / AllGather 逐轮分片状态、贡献 rank 数、发送路径和理论字节预算。56 组参数与原 Notebook ring_sent() 及全局 SUM 参考对照；保留在线 Python 和本地 CPU Gloo 实验。网页逻辑环不执行真实 NCCL，理论发送字节不是实测带宽或延迟。

AI Infra 第 10 讲新增 ZeRO-0/1/2/3 持久状态分片对照、最大完整层的保守额外预算、激活、额外空间及单卡容量。80 组设置（320 个阶段账本）对照原 Notebook budget()；保留在线 Python 与原下载。此讲统一使用十进制 GB；FSDP FULL_SHARD 只共享理想分片口径，非生命周期等价或真实峰值测量。

AI Infra 第13讲新增 Paged KV 物理块映射、接纳拒绝、释放重用、尾部舍入与生成预留预算。180组输入（1080个状态）对照原 Notebook Pool；固定32层、8 KV heads、16 tokens/block。保留原在线 Python；不模拟真实 vLLM/Paged Attention kernel、GPU 或生产调度。

AI Infra 第14讲新增 SGLang 前缀 trie、共享分支、最长连续 token 匹配、tenant/model/adapter 命名空间及每请求 token 命中率。96组设置与原 Notebook Prefix 对照，保留在线 Python 与下载。仅为逐 token trie，不是压缩 radix tree、真实 KV 生命周期或实际 SGLang 性能；作用域演示不等同生产授权边界。

AI Infra 第18讲加入综合推理调度实验：预热共享前缀、KV 私有预算、FIFO 队首阻塞、动态接纳、逐 tick prefill/decode、拒绝与请求指标。原发布与恢复 gate 代码不变；新增独立 Python 时间戳参考，176 组设置全状态对照，在线 Python 同时执行两段。模拟 tick 禁止作为真实发布延迟证据。

Post-Training 第01讲新增 Chat Template 因果位移、助手正文/EOS 掩码、padding、拒绝截断、有效目标 CE 交互。272 组设置对照原 format_chat 与独立四候选概率参考，保留第01讲标准库在线 Python 与第02讲原本地真实 CPU GRU 训练。四候选 CE 不代表真实模型输出。

Post-Training 第04讲新增分组均匀 INT4、最近偶数舍入、nibble 字节打包、离群值、全零边界、反量化误差和 scale 账本。84 组设置对照原 Notebook quantize/dequantize；保留在线 Python 与下载。仅为 INT4 教学，不是 NF4、double quantization 或真实 QLoRA GPU 训练。

Post-Training 第05讲新增 Bradley–Terry 奖励模型权重、共同 bias、成对概率与 NLL、训练/长度反转留出排序交互。385组设置对照原 Notebook 的六对特征和独立 Python 概率，原本地 PyTorch CPU AdamW 训练不变。手动权重不是训练结果，网页不执行真实模型训练。

Post-Training 第 07 讲新增 REINFORCE 双动作梯度估计与动作无关 baseline 的解析期望、方差及反例。1281 组参数与独立 Python 两点分布参考对照，保留原 Notebook 的有限差分与 Monte Carlo 在线实验。网页不执行实际 LLM rollout 或参数更新。

Core AI 授课版：共享 core_ai_guides.json 自动生成独立的逐步推导与手算检测 Slidev 页面；保留原课件顺序和 Notebook 入口，从阅读页直接进入推导、讲师模式或手算页。课堂答案通过 v-click 揭示，讲师备注复用教学目标、迁移练习与适用边界（不是完整逐字稿）。纯静态阅读构建不显示缺失的课件路由。

在线编程自测试点：LLM Studio 12 请求延迟、AI Infra 07 DDP 全局梯度、Post-Training 07 REINFORCE。每题五组公开确定性测试；完整实验与填空模式各自保留本页草稿，支持提示、重置、下载含测试的 Python 脚本。运行仍使用现有一次性 Pyodide worker，不新增网络后端，不宣称可信考试、学分认证或防作弊。

在线编程第二批：AI Infra 第 04 讲 Roofline 理论上界、第 06 讲单 Rank Adam 显存预算、第 13 讲 Paged KV 接纳。沿用每题五组公开自测；合计六个核心实验（24 个核心推导中的 6 个）。这些练习采用标准库与合成输入，不代表真实 GPU 性能或显存分配。浏览器回归按练习注册表逐题检查未完成、典型错误、参考实现、下载和模式草稿，结果以当前提交 CI 为准。

在线编程第三批：Deep Learning 13 因果注意力、14 Pre-Norm 首 token 残差，LLM Studio 02 BPE 非重叠合并、05 RoPE 二维点积、10 KV Cache 与矩形掩码，Post-Training 03 rank-1 LoRA 前向。累计十二个核心实验、六十组公开测试，实际浏览器通过状态以当前候选 CI 为准。全部练习为确定性教学模型，不表示完整模型训练或生产推理性能。

第三批兼容修复：原始 PyTorch Notebook 仍为本地执行（课程清单保留 77 个 browser、11 个 local）；若该课有独立标准库编程练习，则额外显示仅自测编辑器，默认进入判题模式，不提供完整 PyTorch 示例在线运行。原始 Notebook 下载内容不变。真实浏览器判题验收与 Notebook 运行环境验收分别记录。

在线编程第四批：Post-Training 01 SFT 下一 token 标签、04 均匀 INT4 打包、05 Bradley–Terry 成对偏好概率、06 DPO 稳定损失、08 PPO 有符号裁剪、09 GRPO 组内优势。累计 18/24 核心实验、90 组公开测试；Post-Training 八个核心推导均有独立自测。Reward Model 与 DPO 的原始 PyTorch Notebook 仍只在本地执行；均匀 INT4 不代表 NF4，GRPO 优势不代表策略训练。验收以当前候选 CI 为准。

在线编程第五批：AI Infra 08 TP 行分片归约与 bias、09 PP 前向气泡率、10 ZeRO 理想持久状态账本、11 Ring AllReduce 发送量、14 兼容命名空间内最长 token 前缀、18 FIFO 队首容量接纳。累计 24/24 核心推导均有独立编程练习、120 组公开确定性测试，注册表与核心推导清单逐项匹配。所有分布式/推理算例为简化教学模型，不代表 NCCL、真实 GPU、生产调度或实际隔离验收；实际通过状态以候选 CI 为准。
