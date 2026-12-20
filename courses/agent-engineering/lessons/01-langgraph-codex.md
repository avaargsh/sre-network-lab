# 第 01 讲｜LangGraph 基础与 Codex 编程

**课时：3 小时。**

## 教学目标
能用自己的话讲清状态、边、节点、合并规则、图执行与终止；能够用 Codex 开发但独立审查。

## 原理（25 分钟）
StateGraph 定义图，compile 生成可运行图。节点读取当前 state，返回局部更新，框架按 channel/reducer 汇合。并行节点对同一个普通字段写入会冲突，列表可通过明确 reducer 合并；不要假定并行节点的完成顺序。START/END 表示入口与终止。循环须有退出条件和 recursion_limit 兜底。Codex 是开发工具，LangGraph 是业务执行框架。

## 架构与数据流（20 分钟）
START → prepare → left/right → finish；循环由 prepare 自增后条件返回，对比串行和并行。Mermaid 显示拓扑不证明实际执行路径。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.graph_basics parallel
python -m labs.graph_basics serial
python -m labs.graph_basics conditional
python -m labs.graph_basics loop
```

## 学员实操（50 分钟）
安装 Python/依赖；先画四种图；预测输入 0 的状态；运行 stream(updates) 对照每个节点的数据更新；用 Codex 读取 AGENTS.md，要求先加断言再修改节点，审查 diff 和测试；将两个分支改为同时写 value，观察冲突后恢复。

## 故障演练（30 分钟）与验收（15 分钟）
串行顺序明确；并行两个分支均完成才 finish 一次；条件只走一侧；循环达到 value=3 终止。故意去掉退出条件应触发递归限制；不要把其当正常停止。

## 口述复盘（15 分钟）
为什么并行节点不能随意写同一 state 字段？Reducer 如何解决冲突？Mermaid 与 stream 分别能证明什么？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 当前边界
真实框架运行，不需要 LLM。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/01-langgraph-codex.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 01`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 01`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 01 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
