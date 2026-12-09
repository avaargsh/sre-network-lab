"""Static capstone navigation; reuse lesson assets, never infer runtime evidence."""
import json
import shutil
from html import escape as H
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SPECS={
    "math-for-programmers":("数学建模与数值可靠性",[18],"browser","完成已有三个阶段项目，核验数值误差、稳定性及留出评估。","模型与参数表、Notebook、断言日志、口述","数值边界断言通过；区分计算误差与统计误差。","合成算例，不代表生产计费、控制或预测性能。"),
    "ai-foundations":("从数据到可信回归评估",[7],"local","独立实现训练、验证和测试拆分，完成岭回归与常数基线比较。","Python 实现、JSON 报告、口述","验证集选择正则参数；测试集不参与选参；可重复运行。","仅需 Python 标准库；固定小数据，不代表真实泛化。"),
    "deep-learning":("训练 Tiny Decoder LM",[13,14,16],"local","解释因果注意力与残差，执行真实 CPU 小型模型训练。","模型形状、训练日志、验证结果、口述","核查因果约束和训练/验证指标，记录实际执行证据。","需要本地 CPU PyTorch；不代表大模型训练性能。"),
    "llm-studio":("从 Tokenizer 到 GPT 与缓存推理",[2,6,7,8,10,12,13],"local","串联自包含实验，记录分词、训练、恢复、缓存与评估。","数据切分、配置、损失、恢复与缓存误差报告","训练与留出指标、恢复断言、缓存前向一致性及调度口径。","CPU PyTorch 与标准库模拟分开验收；非真实分布式预训练。"),
    "post-training":("后训练与独立发布评估",[1,2,3,5,6,9,10,11,12],"local","执行独立 SFT、LoRA、偏好、GRPO 及发布门禁实验。","标签与掩码、参数量、奖励、独立评估与门禁报告","记录冻结、合并误差、组完整性及独立评估断言。","独立 CPU 教学模型，不声称形成一个完整训练好的 LLM。"),
    "ai-infra":("推理容量规划、调度与恢复",[4,6,13,14,18],"browser","计算资源预算，模拟共享前缀、KV 分配与 FIFO 调度，执行发布恢复门禁。","容量账本、请求 trace、调度及恢复证据","预算不超分；拒绝与回收一致；发布证据完整。","标准库理论与模拟，不代表真实 GPU/NCCL、集群或线上 SLO。"),
}
REGRESSION=("README.md","starter.py","reference.py")
STAGES={
    "math-for-programmers":(
        ("分段计费、旋转与数值边界：先明确单位和舍入规则。","边界表、手算结果、输入单位"),
        ("执行动态系统步长对比与信号分析。","步长、稳定性判断、解析误差及频谱断言"),
        ("独立留出评估并解释模型适用条件。","训练/留出 MSE、断言日志、误差说明")),
    "ai-foundations":(
        ("冻结训练、验证、测试样本与基线定义。","8/3/3 数据划分、候选 lambda、预期指标"),
        ("在训练集拟合，在验证集选择正则参数。","候选验证 MSE、所选 lambda、模型参数"),
        ("对所选模型执行一次独立测试并对比基线。","JSON 报告、测试 MSE、基线 MSE")),
    "deep-learning":(
        ("画出因果注意力、残差与输入输出形状。","张量形状、mask、参数量"),
        ("运行本地 CPU Tiny Decoder LM 并记录训练过程。","版本、种子、配置、实际 loss 日志"),
        ("核查因果约束与训练/验证差异。","断言输出、验证指标、失败样例及限制")),
    "llm-studio":(
        ("记录 token、目标位移和 decoder 配置。","token ID、输入目标、形状、数据切分"),
        ("运行 CPU GPT 训练、梯度累积与恢复实验。","种子、训练/验证 CE、恢复断言"),
        ("比较缓存前向与调度/评估日志。","缓存误差、payload、模拟延迟口径")),
    "post-training":(
        ("标记对话监督范围、偏好对和奖励定义。","mask、chosen/rejected、奖励规则"),
        ("分别运行 SFT、LoRA、DPO、GRPO 教学实验。","冻结断言、参数量、合并误差、策略更新日志"),
        ("核验 rollout 完整性及独立评估发布门禁。","异常组拒绝证据、独立评估及 PASS/HOLD 理由")),
    "ai-infra":(
        ("建立理论显存、KV 和请求容量预算。","模型配置、字节单位、容量账本与假设"),
        ("模拟共享前缀、接纳、执行和资源回收。","请求 trace、预算变化、拒绝和回收记录"),
        ("核查发布及恢复条件与资源一致性。","不变量断言、恢复日志、模拟边界说明")),
}
def milestones_for(slug):
    return [{"id":key,"task":task,"evidence":evidence} for key,(task,evidence) in zip(("plan","execute","verify"),STAGES[slug])]

def report_template(row):
    lines=[f'# {row["title"]}｜实验报告模板',"",f'项目 ID：{row["id"]}',"","## 环境与输入","- 源码版本 / Notebook：待填","- Python / 依赖 / 设备：待填","- 数据与随机种子：待填","- 执行命令：待填","","## 分阶段验收"]
    for milestone in row["milestones"]:
        lines.extend(["",f'### {milestone["id"]}',f'任务：{milestone["task"]}',f'证据：{milestone["evidence"]}',"状态：NOT_RUN（执行后填写 PASS / FAIL / NOT_RUN）","实际结果与日志位置：待填","偏差与下一步：待填"])
    lines.extend(["","## 最终交付",row["deliverables"],"","## 验收条件",row["acceptance"],"总体结论：NOT_RUN（依据实际证据填写）","","## 60 秒口述","问题是什么？方法和关键公式是什么？实际结果如何？哪些条件下不成立？","","## 证据边界",row["boundary"],"模板不代表已执行或自动评分；未执行、跳过和失败须如实记录。",""])
    return "\n".join(lines)

def project_rows(modules):
    rows=[]
    for module in modules:
        slug=module["id"]
        title,numbers,runtime,task,deliverables,acceptance,boundary=SPECS[slug]
        lessons={r["number"]:r for r in module["lessons"]}
        assets=[]
        if slug=="math-for-programmers":
            assets.append({"label":"已有三个阶段综合实验","href":"projects.html","download":False})
        if slug=="ai-foundations":
            for name in REGRESSION:
                assets.append({"label":name,"href":f"capstone-assets/{slug}/regression/{name}","download":True})
        for number in numbers:
            row=lessons[number]
            assets.extend([{"label":f"第 {number:02d} 讲阅读与实验","href":row["page"],"download":False},
                           {"label":f"第 {number:02d} 讲 Notebook","href":row["download"],"download":True}])
        rows.append({"id":slug,"course":module["title"],"title":title,"runtime":runtime,"task":task,
                     "deliverables":deliverables,"acceptance":acceptance,"boundary":boundary,"assets":assets,
                     "milestones":milestones_for(slug),"report_template":f"capstone-reports/{slug}.md"})
    return rows

def write_capstone_catalog(destination,page,modules):
    rows=project_rows(modules)
    if any(r["id"]=="ai-foundations" for r in rows):
        target=destination/"capstone-assets/ai-foundations/regression"
        target.mkdir(parents=True,exist_ok=True)
        for name in REGRESSION:
            shutil.copyfile(ROOT/"ai-foundations/projects/regression"/name,target/name)
    for row in rows:
        target=destination/row["report_template"]
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(report_template(row),encoding="utf-8")
    (destination/"capstone-manifest.json").write_text(json.dumps({"schema":1,"count":len(rows),"projects":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    cards=[]
    for row in rows:
        links="".join(f'<li><a href="{H(asset["href"],quote=True)}"{" download" if asset["download"] else ""}>{H(asset["label"])}</a></li>' for asset in row["assets"])
        stages="".join(f\'<li><strong>{H(m["task"])}</strong><br>{H(m["evidence"])}</li>\' for m in row["milestones"])
        cards.append(f\'<section class="module" data-capstone-id="{H(row["id"],quote=True)}"><h2>{H(row["course"])} · {H(row["title"])}</h2><p>{H(row["task"])}</p><p><strong>交付：</strong>{H(row["deliverables"])}</p><p><strong>验收：</strong>{H(row["acceptance"])}</p><p class="muted">{H(row["boundary"])}</p><h3>三个阶段</h3><ol>{stages}</ol><p><a href="{H(row["report_template"],quote=True)}" download>下载实验报告模板 ↓</a></p><ul>{links}</ul></section>')
    body=f'<main id="main" class="home"><a href="learning-path.html">← 统一学习路线</a><h1>综合工程项目中心</h1><p>{len(rows)} 个课程综合项目。先独立完成并记录证据，再核对参考实现；不作为自动评分或正式认证。</p><div class="catalog">{"".join(cards)}</div></main>'
    (destination/"capstones.html").write_text(page("综合工程项目中心",body,brand="Learning Studio"),encoding="utf-8")
    return len(rows)
