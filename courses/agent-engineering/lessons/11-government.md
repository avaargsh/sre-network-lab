# 第 11 讲｜项目实战：智慧政务客服

**课时：3 小时。**

## 教学目标
完成基于政务数据的多轮查询、澄清及证据引用设计。

## 原理（25 分钟）
政务回答必须有官方原文、地区、有效时间和适用条件；无法确认时转人工。不能从检索相似片段直接推断用户资格。

## 架构与数据流（20 分钟）
用户→地区澄清→事项路由→授权知识库→检索→核验→材料/流程/来源。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.capstones
python -m unittest discover -s tests -p test_projects.py -v
python -m labs.evaluate_projects
```

## 增量实战
按 [综合项目 API 实验](../PROJECTS-LAB.md) 运行真实 FastAPI 进程，以实际 HTTP 请求、重启和 SSE 检查状态。

## 学员实操（50 分钟）
只用虚构示例市合成知识。测试缺地区、未知地区、示例地区三条链路；扩展多轮 session、政策生效与失效字段、原文 URL、转人工。真实政务资料需授权或可靠官方来源及更新机制。建立 50 条测试样本。

## 故障演练（30 分钟）与验收（15 分钟）
无地区先追问，真实城市无数据不编造，合成回答明确来源。验收时评估多意图、时效、越权与无依据场景；记录报告。

## 口述复盘（15 分钟）
为什么政策的辖区和时效是检索过滤条件而不是生成提示词？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 当前边界
已完成真实 FastAPI/SQLite 多轮合成案例，50 条政策回归；真实政策、企业身份系统与模型提取尚未验证。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/11-government.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 11`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 11`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 11 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
