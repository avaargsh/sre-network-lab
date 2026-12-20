# 第 06 讲｜ReAct、Function Calling、多工具与 Skills

**课时：3 小时。**

## 教学目标
实现有界 ReAct 循环、并行工具调用、结果汇总，理解 Skills 与 Tool 的区别。

## 原理（25 分钟）
模型产生 AIMessage.tool_calls；ToolNode 负责匹配工具、参数校验、调用与 ToolMessage 回传。模型决定下一步，不等于具备未知工具的执行权。Skill 为任务指令/操作流程，不能取代授权或输入校验。

## 架构与数据流（20 分钟）
model→ tools→ model；无 tool_calls 时结束；预算耗尽强制返回。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.react
python -m unittest discover -s tests -p test_labs.py -v
```

## 学员实操（50 分钟）
查看 lookup 与 add_numbers 两个只读工具的 schema；脚本模型一次生成两个 tool_calls，观察 tool_call_id与 ToolMessage；替换为真实模型 bind_tools 作为扩展。阅读 skills/incident-summary/SKILL.md，讨论它如何指导证据总结，而非自行执行。注入不存在工具、非法参数和持续调用。

## 故障演练（30 分钟）与验收（15 分钟）
能同时返回两个工具结果；预算达到上限终止；失败具备明确错误。真实写操作禁止在本实验启用。

## 口述复盘（15 分钟）
Function Calling 与普通文本生成的区别？为什么不使用 eval 执行模型生成的代码？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 增量实战
使用 `ModelToolDecision` 连接 Chat Completions：显式 tool schema、tool_call_id 与工具结果回传，拒绝未注册工具和错误回合。只有配置授权模型后才运行 [联调](../LIVE-LAB.md)。

## 当前边界
真实 ToolNode 和可连接兼容模型的 HTTP 适配器；本机协议测试通过，真实 LLM 选择和 Skill 自动加载尚未验收。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/06-react.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 06`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 06`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 06 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
