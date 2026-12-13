# Math Studio｜第一讲授课速查

适用：具备基础编程知识的初学者；建议 30 分钟。先讲直觉，再讲公式，最后动手。不要把 18 讲压缩到一次课。

## 授课前

- 阅读 [完整教案](notebooks/01-functions.ipynb)；投屏使用 [Slidev 第一讲](slides/lessons/01-functions.md)。
- 统一站点首页 `/`，第一讲 `/slides/#/lesson-01`，阅读页 `/lesson-01.html`，讲师模式 `/slides/#/presenter/lesson-01`，Notebook `/notebooks/01-functions.ipynb`。
- 只共享普通播放窗口；讲师备注和参考答案不作提前展示。
- Notebook 需要本地 Python/Jupyter；静态网页不能执行 Python。没有 Jupyter 时用 Python REPL 或纸笔。

## 30 分钟教学流程

| 时间 | 活动 | 通过标准 |
| --- | --- | --- |
| 0–3 min | 出租车计费：前三公里 10 元，超出每公里 2 元；先猜 2、3、4、10 km | 能说出 10、10、12、24 元 |
| 3–6 min | 输入、输出、定义域 | 理解两个输入可有相同输出 |
| 6–10 min | 手算分段函数与 max 写法 | 能独立算出 5 km 为 14 元 |
| 10–13 min | 观察费用曲线与切换点 | 能解释水平段和斜率 2 |
| 13–21 min | 运行 fare 与边界断言；尝试 -1 | 理解校验、return 和 assert |
| 21–25 min | 复合函数：加收 10% 服务费 | 能算出 5 km 总价 15.4 元 |
| 25–30 min | 修改增收费为 3，先预测再运行，复述 | 5 km 为 16 元，10 km 为 31 元 |

## 课后练习

1. 增收费为 3 元时，8 km 收费多少？（25 元）
2. 解释 f(1)=f(2) 为什么不违反函数定义。
3. 用函数复合表示先计费、再打九折；5 km 结果是多少？（原规则下 12.6 元）
4. 解释 fare(-1) 为什么应该报错。

下一课为数字表示与浮点误差；用 0.1 + 0.2 的实验连接今日金额案例。

## 发布和本地兜底

推荐使用统一站点，避免单独部署两个课件 Worker。Cloudflare Workers Git 集成选择当前课程分支，确认账号及 Worker 名称后配置：

- Root directory: `courses/math-for-programmers`
- Build command: `npm ci --prefix slides && npm run build:site --prefix slides`
- Deploy command: `npm run deploy:site --prefix slides`
- Worker config: `wrangler.jsonc`
- Node.js >= 22.12，Python 3。

本地（从仓库根目录，Node.js 与 Python 已安装）：

```bash
cd courses/math-for-programmers/slides
npm ci
npm run build:site
npm run preview:site
```

访问 http://localhost:8080/ ，按上面的相对路径打开第一讲。没有 Node.js 或 npm 构建不通时，退回阅读版：

```bash
cd courses/math-for-programmers
python3 courseware/build.py
python3 -m http.server 8080 --directory dist
```

（从仓库根目录运行；打开阅读页并选择讲课模式。）

发布后验证首页、第一讲播放/翻页、讲师备注、费用图和 Notebook 下载；确认无效路径返回 404。Dry-run 不是正式部署证明。站点为公开静态内容，不应包含私人信息或凭据。
