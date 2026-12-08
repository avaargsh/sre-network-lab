# Math Studio · Slidev 授课版

**Slidev 讲原理，Jupyter Notebook 验证原理。**

这是程序员数学通识课的 18 节幻灯片入口（独立于原有网页阅读版）。每节用一个真实工程问题引入，展示数学模型、关键图形/公式、手算预测，再引导到对应的 Notebook。投屏不重复展示整份实验代码；详解、完整程序及可选绘图留在 Notebook 中。

## 开始授课

需要 Node.js ≥ 22.12、npm、Python 3 和一个现代浏览器。Python 仅用于准备静态素材，不依赖第三方库。

```bash
cd courses/math-for-programmers/slides
npm ci
npm run dev
```

- 打开终端显示的本地地址（默认 `http://localhost:3030/`），从课程地图选择课次。
- 可直接打开 `/lesson-01`（函数）或 `/lesson-17`（控制理论）；其他课次同样使用 `/lesson-02` 至 `/lesson-18`。
- 另开 `/presenter` 查看提示词、当前页与下一页。**只共享普通播放窗口**，不共享讲师窗口。使用方向键翻页，Slidev 自带全屏、绘制、页面概览。
- 实验页可下载对应 Notebook；用 VS Code Jupyter 或 JupyterLab 打开，运行、修改参数、观察输出。网页不会替你执行 Python。

### 一节课的节奏（约 30 分钟）

| 时间 | 媒介 | 内容 |
| --- | --- | --- |
| 0–3 min | Slidev | 真实问题，先让听众猜结果 |
| 3–12 min | Slidev | 画图、定义和关键公式 |
| 12–23 min | Jupyter | 运行实验，修改参数，解释输出 |
| 23–30 min | Slidev + 口述 | 结果对照，1 分钟复述，记录困惑 |

第一课建议照讲师备注准备一遍，并录一次短彩排。第 17 课信息量大，初学者可以将 Bode/Nyquist 与稳定性分两次讲。

讲师备注用于备课与口述练习，不含私人信息；静态发布后的页面和源码均可能被他人读取，**不要在备注写凭据或个人隐私**。

## Cloudflare Workers 静态托管

推荐使用[统一授课站点](../README.md#推荐统一授课站点slidev--notebook)，将阅读页、Notebook 下载和 Slidev 放在同一个 Worker。下列独立部署方式继续保留，方便只发布投屏课件。

这是独立的 Slidev SPA，使用单独的 Worker 名称，避免覆盖原来的网页阅读版。

```bash
npm run build
npm run preview              # 本地生产构建预览
npm run deploy:dry-run        # 验证打包，不发布
# 确认 Worker 名称、目标账户与部署内容后：
npx wrangler login
npm run deploy
```

Git 集成配置：

| 项目 | 值 |
| --- | --- |
| Root directory | `courses/math-for-programmers/slides` |
| Build command | `npm ci && npm run build` |
| Deploy command | `npx wrangler deploy` |
| Node.js | ≥ 22.12 |
| Output directory | `dist` |

`wrangler.jsonc` 使用 Workers Static Assets 的 SPA 回退保证 `/lesson-17` 等深链接可以直接打开。构建产物只包含幻灯片、公式/图形资源和 18 个 Notebook 下载，不包含 K8s 实验脚本、凭据或证据目录。务必先确认 Worker 名称不会覆盖其他项目。无需 KV、数据库或 Worker JS 后端。

## 维护方式

```text
slides.md             # 封面、课程目录、18 个 Markdown 导入
lessons/
  01-functions.md     # 对应 notebooks/01-functions.ipynb
  ...
  17-control.md       # Bode / Nyquist 重点课
  18-machine-learning.md
styles/index.css      # 统一屏幕比例、色彩、字号
global-bottom.vue     # 统一导航
prepare.py            # 从原 Notebook 复制下载，按模型计算 SVG
package.json          # 固定 Slidev / Wrangler 入口和锁文件
wrangler.jsonc        # 静态 SPA 配置
public/               # 生成物，不提交
dist/                 # 生成物，不提交
```

- 修改对应 Notebook 的实验时，核对同编号的 `lessons/*.md` 中模型、预测题与讲师备注。课件为独立精简的教学叙事，不是自动复制 Notebook。
- 图形共用现有 `courseware/charts.py` 的计算逻辑，并由 `prepare.py` 扩充；无需外部图床或 Google Fonts。
- 新增章节时维护课程地图、导入、稳定路由和下载链接；改图或 Notebook 后重新执行 `npm run dev` / `npm run build`。
- 课堂使用原生 Web 幻灯片，不生成 PowerPoint .pptx。如要离线 PDF，按 [Slidev Exporting](https://sli.dev/guide/exporting) 安装浏览器依赖（如 playwright-chromium），再执行 `npm run export`；PDF 不保留交互。该可选导出未纳入构建契约。

参考：[Slidev Getting Started](https://sli.dev/guide/)、[导入幻灯片](https://sli.dev/features/importing-slides)、[构建与托管](https://sli.dev/guide/hosting)、[Cloudflare Workers SPA](https://developers.cloudflare.com/workers/static-assets/routing/single-page-application/)。
