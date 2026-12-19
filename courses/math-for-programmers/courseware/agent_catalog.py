"""Advanced Agent Engineering pages using the existing static courseware shell.

The browser only replays precomputed synthetic evidence. Real LangGraph,
SQLite, HTTP and external model/knowledge services must run separately.
"""
from html import escape as H
import json
from pathlib import Path
import re
import shutil
import zipfile
from render import markdown, code_block

ROOT=Path(__file__).resolve().parent.parent.parent/"agent-engineering"
COURSE="agent-engineering"
TITLE="Agent Engineering Studio"
DESCRIPTION="LangGraph、Codex、WeKnora、RAG、工具、记忆、审批与多 Agent"
GUIDES=("README.md","LEARNING-GUIDE.md","INCIDENT-LABS.md","INCIDENT-WORKSHEET.md",
        "INCIDENT-INSTRUCTOR.md","LIVE-LAB.md","POSTGRES-LAB.md","PROJECTS-LAB.md",
        "EVIDENCE.md","ROADMAP.md","VERIFICATION.md","AGENTS.md")
TRACKS=(("基础编排",1,3),("知识问答",4,6),("可靠执行",7,10),("综合项目",11,12))

def read_lessons(root):
    paths=sorted((root/"lessons").glob("*.md"))
    if [p.name[:2] for p in paths]!=[f"{n:02d}" for n in range(1,13)]:
        raise ValueError("Expected exactly 12 ordered Agent Engineering lessons")
    flows=json.loads((root/"fixtures/learning-flows.json").read_text(encoding="utf-8"))
    observations=json.loads((root/"fixtures/incident-replays.json").read_text(encoding="utf-8"))
    ids={f"{n:02d}" for n in range(1,13)}
    if set(flows)!=ids or observations.get("schema")!=1 or set(observations["lessons"])!=ids:
        raise ValueError("Flow and observation coverage must match lessons")
    result=[]
    for n,p in enumerate(paths,1):
        text=p.read_text(encoding="utf-8")
        heading=text.splitlines()[0]
        match=re.fullmatch(rf"# 第 {n:02d} 讲｜(.+)",heading)
        if not match:
            raise ValueError(f"Lesson title/number mismatch: {p}")
        nb=root/"notebooks"/(p.stem+".ipynb")
        data=json.loads(nb.read_text(encoding="utf-8"))
        if not any(c["cell_type"]=="code" for c in data["cells"]):
            raise ValueError(f"Missing executable notebook code: {nb}")
        flow=flows[f"{n:02d}"]
        stages=observations["lessons"][f"{n:02d}"]
        if set(flow)!={"question","incident","recovery"} or set(stages)!={"incident","recovery"}:
            raise ValueError(f"Invalid scenario stages {n}")
        for stage in ("incident","recovery"):
            steps=flow[stage]["steps"]
            obs=stages[stage]
            if (not isinstance(steps,list) or len(steps)<2 or
                not all(isinstance(step,str) and step for step in steps) or
                not isinstance(flow[stage]["outcome"],str) or not flow[stage]["outcome"] or
                not isinstance(flow[stage].get("condition"),str) or not flow[stage]["condition"] or
                obs["lesson"]!=f"{n:02d}" or obs["stage"]!=stage or not obs["evidence"]):
                raise ValueError(f"Invalid scenario {n}/{stage}")
        if flow["incident"]["outcome"]==flow["recovery"]["outcome"]:
            raise ValueError(f"Predictions must differ: lesson {n}")
        result.append({"number":n,"title":match[1],"source":p,"notebook":nb,"nb":data,
                       "page":f"agent-engineering-lesson-{n:02d}.html",
                       "download":f"course-notebooks/{COURSE}/{nb.name}",
                       "lesson_download":f"course-notebooks/{COURSE}/{p.name}",
                       "runtime":"local-langgraph","flow":flow,"observations":stages})
    return result

def safe_bundle(root,target):
    # Explicit course source types and directories. Never include arbitrary local data.
    allowed={".py",".md",".json",".ipynb",".txt"}
    files=[root/name for name in GUIDES]
    files.extend(root/name for name in (
        "requirements.txt","requirements.lock.txt","requirements.app.lock.txt",
        "requirements.notebook.lock.txt","requirements.postgres.lock.txt",".env.example",".gitignore"))
    for directory in ("lessons","notebooks","labs","practice","fixtures","scripts","tests","integration","skills"):
        for p in (root/directory).rglob("*"):
            rel=p.relative_to(root)
            if (any(part.startswith(".") or part=="__pycache__" for part in rel.parts) or
                any((root.joinpath(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1))):
                continue
            if p.is_file() and p.suffix in allowed:
                files.append(p)
    with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(set(files)):
            if not p.is_file() or p.is_symlink():
                raise ValueError(f"Missing or unsafe bundle member: {p}")
            rel=p.relative_to(root)
            if not p.resolve().is_relative_to(root.resolve()):
                raise ValueError("Bundle path escapes course")
            # Fixed timestamp and canonical paths for reproducible downloads.
            info=zipfile.ZipInfo(f"{COURSE}/{rel.as_posix()}",date_time=(2026,1,1,0,0,0))
            archive.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    if target.stat().st_size>25*1024*1024:
        raise ValueError("Agent Engineering download exceeds per-asset limit")

def flow_panel(row):
    data=H(json.dumps({"flow":row["flow"],"observations":row["observations"]},ensure_ascii=False),quote=True)
    return f'''<section class="slide" id="flow"><h2>先预测，再观察：故障与恢复</h2>
<p>逐步教学路径是示意，不是框架事件流。最后展示本地实验导出的合成观测值；此处不会执行 Python、访问模型、连接知识库或修改数据库。</p>
<div class="agent-flow" data-agent-flow="{data}">
<div class="agent-inputs"><label>对照情境<select data-agent-stage><option value="incident">情境 A</option><option value="recovery">情境 B</option></select></label>
<label>先预测结果<select data-agent-prediction><option value="">请选择预测</option><option value="incident">{H(row["flow"]["incident"]["outcome"])}</option><option value="recovery">{H(row["flow"]["recovery"]["outcome"])}</option></select></label></div>
<p class="agent-question">{H(row["flow"]["question"])}</p><p data-agent-condition aria-live="polite"></p>
<ol class="agent-steps" data-agent-steps aria-label="教学路径"></ol>
<div class="agent-actions"><button class="secondary" type="button" data-agent-prev disabled>上一步</button><button class="primary" type="button" data-agent-next disabled>下一步</button><button class="secondary" type="button" data-agent-reset>重新预测</button></div>
<p data-agent-status aria-live="polite">选择预测后，按步骤观察。</p>
<pre data-agent-evidence hidden aria-label="本地实验观测值"></pre>
<noscript><p>需启用 JavaScript 查看分步教学；可使用下方 Notebook 与本地源码包直接实验。</p></noscript>
</div></section>'''

def lesson_page(row,rows,page):
    n=row["number"]
    source=row["source"].read_text(encoding="utf-8").split("\n",1)[1]
    # Shared Markdown subset does not implement links. Provide explicit actionable
    # downloads above; avoid showing unresolved Markdown link syntax.
    source=re.sub(r"\[([^\]\n]+)\]\(([^)\n]+)\)",r"\1",source)
    code="".join(code_block("".join(c["source"])) for c in row["nb"]["cells"] if c["cell_type"]=="code")
    prev=f'<a href="{rows[n-2]["page"]}">← 上一课</a>' if n>1 else f'<a href="course-{COURSE}.html">← 课程目录</a>'
    nxt=f'<a href="{rows[n]["page"]}">下一课 →</a>' if n<len(rows) else f'<a href="course-{COURSE}.html">返回课程目录 →</a>'
    commands=f"python -m labs.incidents --lesson {n:02d}\npython -m labs.incidents --lesson {n:02d} --stage recovery\npython -m practice.check --lesson {n:02d}"
    body=f'''<div class="lesson-layout"><aside class="sidebar"><a class="back" href="learning-path.html">← 统一学习路线</a><a class="back" href="course-{COURSE}.html">← Agent 课程目录</a><h2>{H(row["title"])}</h2><ol class="outline"><li><a href="#theory">原理与任务</a></li><li><a href="#flow">交互式预测</a></li><li><a href="#experiment">真实本地实验</a></li><li><a href="#review">独立验收</a></li></ol><a class="download" href="{row["download"]}" download>下载 Notebook ↓</a><a class="download" href="{row["lesson_download"]}" download>下载原始教案 ↓</a></aside>
<main id="main" class="lesson-main"><div class="lesson-top"><div><p class="eyebrow">第 {n:02d} / 12 讲 · 3 小时</p><h1>{H(row["title"])}</h1><p class="muted">浏览器教学回放 · 本地真实 LangGraph / Python 实验</p></div></div>
<section class="slide" id="theory"><h2>原理与课程任务</h2>{markdown(source)}</section>
{flow_panel(row)}
<section class="slide" id="experiment"><h2>真实本地实验与代码</h2>
<p>下载完整源码包并解压，进入 agent-engineering 目录。按 README 建立 Python 3.12 环境、安装 requirements.lock.txt（Notebook 使用 requirements.notebook.lock.txt）。单独下载 Notebook 不能替代完整代码包。先执行故障情境，写出假设后再对照恢复。</p>
<div class="method"><a href="agent-engineering-local.zip" download>完整本地源码包 ↓</a><a href="{row["download"]}" download>本课 Notebook ↓</a><a href="course-notebooks/{COURSE}/INCIDENT-WORKSHEET.md" download>学生排障工作单 ↓</a></div>
{code_block(commands,"bash")}<details><summary>查看 Notebook 实验代码</summary>{code}</details></section>
<section class="slide" id="review"><h2>独立验收</h2><p>记录两条竞争假设、实际证据、排除理由、最小修复与新反例；用两分钟说明机制 → 现象 → 证据 → 修复 → 验收。网页预测结果只用于自测；完成标记是自我记录，不代表通过实验或正式考试。</p><a href="course-notebooks/{COURSE}/LEARNING-GUIDE.md" download>评分与学习指南 ↓</a></section>
<div class="lesson-end"><button type="button" class="primary" id="complete" aria-pressed="false">标记本课完成</button><nav aria-label="前后课程">{prev}{nxt}</nav></div></main></div>'''
    return page(row["title"],body,lesson=n,course=COURSE,course_count=12,brand=TITLE,
                description=DESCRIPTION,extra_head='<link rel="stylesheet" href="agent-flow.css"><script src="agent-flow.js" defer></script>')

def build_agent_catalog(destination,page,root=ROOT):
    if not root.is_dir():
        return ""
    rows=read_lessons(root)
    download=destination/"course-notebooks"/COURSE
    download.mkdir(parents=True,exist_ok=True)
    for asset in ("agent-flow.js","agent-flow.css"):
        shutil.copyfile(Path(__file__).with_name(asset),destination/asset)
    for name in GUIDES:
        shutil.copyfile(root/name,download/name)
    safe_bundle(root,destination/"agent-engineering-local.zip")
    for row in rows:
        shutil.copyfile(row["notebook"],destination/row["download"])
        shutil.copyfile(row["source"],destination/row["lesson_download"])
        (destination/row["page"]).write_text(lesson_page(row,rows,page),encoding="utf-8")
    manifest={"schema":1,"id":COURSE,"title":TITLE,"page":f"course-{COURSE}.html","lesson_count":12,
              "browser_replays":12,"local_runtime_lessons":12,"bundle":"agent-engineering-local.zip",
              "lessons":[{k:r[k] for k in ("number","title","page","download","lesson_download","runtime")} for r in rows]}
    (destination/"agent-engineering-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    groups=[]
    for track,first,last in TRACKS:
        cards="".join(f'<a class="lesson-row" href="{r["page"]}"><span class="lesson-no">{r["number"]:02d}</span><span class="lesson-details"><strong>{H(r["title"])}</strong><small>分步预测 · Notebook · 本地排障</small></span><span class="status" data-progress="{r["number"]}">未完成</span></a>' for r in rows[first-1:last])
        groups.append(f'<section class="module"><div class="module-head"><h2>{H(track)}</h2></div>{cards}</section>')
    body=f'''<main class="home" id="main"><a href="learning-path.html">← 统一学习路线</a><section class="hero"><div><h1>{TITLE}</h1><p>{DESCRIPTION}</p><p>12 讲 · 36 小时 · 12 个故障/恢复对照 · 全部真实代码在本地运行。</p><a class="primary" href="{rows[0]["page"]}">开始第一课 →</a><a class="secondary" href="{manifest["bundle"]}" download>完整源码包 ↓</a></div><div class="hero-aside"><div class="progress-track" role="progressbar" aria-label="Agent 课程学习进度" aria-valuemin="0" aria-valuemax="12" aria-valuenow="0"><span id="progress-fill"></span></div><p id="progress-text" aria-live="polite">0 / 12 已完成</p><p>进度是当前浏览器的自我标记，不是认证或评测成绩。</p></div></section>
<div class="method"><a href="course-notebooks/{COURSE}/LEARNING-GUIDE.md" download>学习指南 ↓</a><a href="course-notebooks/{COURSE}/INCIDENT-LABS.md" download>排障专项 ↓</a><a href="course-notebooks/{COURSE}/LIVE-LAB.md" download>真实服务联调指南 ↓</a></div><div class="catalog">{''.join(groups)}</div><p class="muted">浏览器只展示教学步骤及本地实验快照，不执行 LangGraph、WeKnora 或模型 API。真实环境须另行授权、部署及验收。</p></main>'''
    (destination/manifest["page"]).write_text(page(TITLE,body,course=COURSE,course_count=12,brand=TITLE,description=DESCRIPTION),encoding="utf-8")
    return f'<section class="module"><div class="module-head"><h2>{TITLE}（独立进阶）</h2><p>{DESCRIPTION}</p><p>12 讲 · 分步预测与本地真实实验，不计入上方 88 讲或浏览器 Python 数量。</p><a href="{manifest["page"]}">进入 Agent 工程课程 →</a></div></section>'
