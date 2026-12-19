# 第 10 讲｜Supervisor、多 Agent 与研究报告工作流

**课时：3 小时。**

## 教学目标
掌握任务分解、研究-评估-写作职责、退出条件与验证证据。

## 原理（25 分钟）
多 Agent 不是必要前提；角色独立时才拆分。Supervisor 决定控制流，Worker 产出证据，Evaluator 独立判断，Writer 仅综合已接受证据；子图局部状态需有明确输入输出。

## 架构与数据流（20 分钟）
Supervisor→Researcher→Evaluator→Writer 或有限重试/NOT_VERIFIED。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.capstones
python -m unittest discover -s tests -p test_labs.py -v
```

## 学员实操（50 分钟）
阅读 research_graph：替换 research 为无结果函数；观察两次后 HOLD；扩展 Send 动态 worker、多 Agent 并行、单独评估契约和子图。设计每角色模型、权限和预算。

## 故障演练（30 分钟）与验收（15 分钟）
成功报告保留资料；无证据不生成虚假报告；工作流可终止；每角色结果可定位。

## 口述复盘（15 分钟）
何时单 Agent 更合适？Evaluator 与 Writer 共用模型时如何避免同源错误？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 当前边界
脚本角色、真实图；真实 LLM Supervisor、子图动态并发评估待验证。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/10-multi-agent.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 10`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 10`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 10 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
