# 实施路线与门禁

- P0（已建立）：12 讲教案，真实 LangGraph/ToolNode/SQLite 可执行参考实验，API 契约测试，独立测试入口。
- P1（协议与联调工具已完成，真实外部服务 NOT_RUN）：在授权隔离环境锁定 WeKnora release，部署、建库、上传、解析与真实检索/问答；对接真实模型验证 structured output/function calling/SSE，记录 401/403、空检索、超时和重排序参数对照。已有 [现场验收命令](LIVE-LAB.md)、本机真实 HTTP/SSE、tool calling、structured output、负例与脱敏报告。实际外部 WeKnora/模型未执行前一律 NOT_RUN。
- P2（数据库实验与 CI 门禁已实现，真实验证以 CI 为准）：PostgreSQL checkpointer/Store 实际重启及跨会话恢复、服务端身份与租户授权、审批审计与幂等；跨进程恢复与 Store 实验见 [数据库实验](POSTGRES-LAB.md)；真实服务端认证、多进程并发与断连恢复继续推进。
- P3（24 条固定合成样本与 48 次流程回归已实现）：Agentic RAG 检索质量评审、引用逐句蕴含验证、重写/问题拆解及固定数据集对照；Supervisor 真实模型角色、动态任务分发、成本预算。
- P4（已完成合成项目持久化/API 基线）：真实 FastAPI、LangGraph SQLite、服务端测试身份映射、revision、SSE 和权限/restart 验证；50 条政务、30 条职位合成回归。见 [综合项目](PROJECTS-LAB.md)。实际授权政务/岗位数据、真实身份系统、LLM 自然语言抽取和生产部署仍 NOT_RUN。
- P5（教学质量工具）：12 讲 Notebook、48 项公开练习检查、独立参考实现、课堂评分/阶段验收、Notebook CI。真实班级学习效果尚未测量。Slidev 尚待评估；进阶统一阅读入口见 P7，未改六门公开课程数量或 Worker 部署。

- P6（生产排障思维实验）：12 个隔离故障/恢复场景，真实框架、loopback HTTP、SQLite 与模拟协作者；学生工作单、教师因果参考、独立回归检查。未进行真实学生课堂评估及线上故障演练。

- P7（统一课程网页进阶入口）：12 讲共享站点页面，24 个本地合成证据快照分步预测、独立进度、完整源码下载与浏览器门禁。浏览器不执行真实 LangGraph；真实服务及 Worker 发布仍 NOT_RUN。

没有真实服务或独立验证记录，禁止使用“生产验收通过”。当前岗位分数仅是教学确定性例子，不是招聘预测；政务知识完全虚构，不得对真实申请人提供办理指导。
