"""Unified static catalog and Notebook reading pages, using the shared Python runtime."""
import html
import json
import re
import shutil
from pathlib import Path

from online import lab
from exercises import get_exercise, EXERCISES
from practice_catalog import write_practice_catalog
from capstone_catalog import write_capstone_catalog
from core_ai import sections as core_ai_sections
from render import markdown, code_block
from agent_catalog import build_agent_catalog

ROOT=Path(__file__).resolve().parent.parent
H=html.escape
SPECS=(
    ("ai-foundations","AI Foundations","搜索、逻辑、概率与决策",11),
    ("deep-learning","Deep Learning Studio","神经网络、反向传播与 Transformer",16),
    ("llm-studio","LLM Studio","Tokenizer、GPT、训练与推理",13),
    ("post-training","Post-Training Studio","SFT、LoRA、偏好与强化学习",12),
    ("ai-infra","AI Infra Studio","GPU、并行训练与推理基础设施",18),
)
def source_code(nb):
    return "\n\n".join("".join(c["source"]).rstrip() for c in nb["cells"] if c["cell_type"]=="code")+"\n"

def read_module(slug,count):
    path=ROOT.parent/slug
    if not path.is_dir(): return None
    rows=[]
    for notebook in sorted((path/"notebooks").glob("*.ipynb")):
        nb=json.loads(notebook.read_text(encoding="utf-8"))
        info=nb["metadata"]["course"]
        n=info["number"]
        if not re.fullmatch(r"[a-z0-9-]+",info["slug"]) or notebook.name!=f"{n:02d}-{info['slug']}.ipynb":
            raise ValueError(f"invalid canonical notebook {notebook}")
        dependency=info.get("dependency","stdlib" if slug=="ai-foundations" else None)
        if dependency not in {"stdlib","torch"}: raise ValueError(f"unknown dependency {notebook}: {dependency}")
        rows.append({"number":n,"title":info["title"],"notebook":notebook.name,
                     "page":f"{slug}-lesson-{n:02d}.html",
                     "download":f"course-notebooks/{slug}/{notebook.name}",
                     "runtime":"browser" if dependency=="stdlib" else "local",
                     "module":info.get("module","工程原理与实验"),
                     "source":notebook,"nb":nb})
    if [r["number"] for r in rows]!=list(range(1,count+1)):
        raise ValueError(f"unexpected lesson sequence for {slug}")
    return rows

def badge(runtime):
    return "在线 Python · 标准库" if runtime=="browser" else "本地 PyTorch CPU · 需安装"

def render_lesson(slug,title,rows,row,page,with_slides=False):
    n=row["number"]
    blocks=[]
    for i,cell in enumerate(row["nb"]["cells"],1):
        src="".join(cell["source"])
        if cell["cell_type"]=="markdown":
            src=re.sub(r"(?m)^~~~", chr(96)*3, src)
            blocks.append(f'<section class="slide" id="cell-{i}">{markdown(src)}</section>')
        elif cell["cell_type"]=="code":
            blocks.append(f'<section class="slide" id="cell-{i}"><h2>实验代码 {i}</h2>{code_block(src)}</section>')
        else: raise ValueError("unsupported cell")
    if row["runtime"]=="browser":
        editor=lab({"number":n,"course":slug},source=source_code(row["nb"]))
        experiment='<section class="slide" id="practice"><h2>在线 Python · 编辑与运行</h2>'+editor+'</section>'
    else:
        experiment=f'<section class="slide" id="practice"><h2>本地真实 PyTorch CPU 实验</h2><p>本课依赖 PyTorch，不在当前标准库 Wasm 环境运行。下载原始 Notebook，按模块 README 安装 CPU PyTorch 后运行全部单元。不能用浏览器数值模拟替代真实训练或张量验证。</p><a class="primary" href="{H(row["download"])}" download>下载 Notebook ↓</a></section>'
        if get_exercise(slug,n) is not None:
            experiment += '<section class="slide" id="coding-practice"><h2>独立在线编程自测</h2>'+lab({"number":n,"course":slug},practice_only=True)+'</section>'
    last_code=max(i for i,c in enumerate(row["nb"]["cells"]) if c["cell_type"]=="code")
    blocks.insert(last_code+1,experiment)
    intro,review=core_ai_sections(slug,n)
    blocks=blocks[:1]+intro+blocks[1:]+review
    prev=f'<a href="{rows[n-2]["page"]}">← 上一课</a>' if n>1 else f'<a href="course-{slug}.html">← 模块目录</a>'
    nxt=f'<a href="{rows[n]["page"]}">下一课 →</a>' if n<len(rows) else f'<a href="course-{slug}.html">模块目录 →</a>'
    presentation=(f'<div class="lesson-actions"><a class="primary" href="decks/{slug}/#/lesson-{n:02d}">打开 Slidev 课件 ↗</a><a class="secondary" href="decks/{slug}/#/presenter/lesson-{n:02d}">讲师模式</a></div>' if with_slides else '')
    if with_slides and intro:
        presentation+=f'<div class="lesson-actions"><a class="primary" href="decks/{slug}/#/derive-{n:02d}">逐步推导课件</a><a class="secondary" href="decks/{slug}/#/presenter/derive-{n:02d}">推导讲师模式</a><a class="secondary" href="decks/{slug}/#/worked-{n:02d}">手算与课堂检测</a></div>'
    body=f'''<div class="lesson-layout"><aside class="sidebar"><a class="back" href="learning-path.html">← 全部课程</a><a class="back" href="course-{slug}.html">← {H(title)}</a><p class="eyebrow">LESSON {n:02d} / {len(rows)}</p><h2>{H(row["title"])}</h2><p>{H(badge(row["runtime"]))}</p><a class="download" href="{H(row["download"])}" download>↓ 下载原始 Notebook</a><p><a href="#practice">跳到实验 ↓</a></p></aside>
<main id="main" class="lesson-main"><div class="lesson-top"><div><p class="eyebrow">{H(title)} / 第 {n:02d} 课</p><h1>{H(row["title"])}</h1><p class="muted">{H(row["module"])} · {H(badge(row["runtime"]))}</p></div>{presentation}</div>
{"".join(blocks)}<div class="lesson-end"><button type="button" class="primary" id="complete" aria-pressed="false">标记本课完成</button><nav aria-label="前后课程">{prev}{nxt}</nav></div></main></div>'''
    return page(row["title"],body,lesson=n,course=slug,course_count=len(rows),brand=title)

def build_catalog(destination,page,math_lessons,with_slides=False):
    math_rows=[{"number":l["number"],"title":l["title"],"notebook":l["filename"],
                "page":f'lesson-{l["number"]:02d}.html',"download":f'notebooks/{l["filename"]}',"runtime":"browser"} for l in math_lessons]
    modules=[{"id":"math-for-programmers","title":"Math Studio","description":"数学通识、概率、优化与控制","page":"index.html","lessons":math_rows}]
    if with_slides: modules[0]["deck"]="slides/#/contents"
    pending=[]
    for slug,title,description,count in SPECS:
        rows=read_module(slug,count)
        if rows is None:
            pending.append((slug,title,description))
            continue
        download_dir=destination/"course-notebooks"/slug
        download_dir.mkdir(parents=True,exist_ok=True)
        for row in rows:
            shutil.copyfile(row["source"],destination/row["download"])
            (destination/row["page"]).write_text(render_lesson(slug,title,rows,row,page,with_slides),encoding="utf-8")
        shutil.copyfile(ROOT.parent/slug/"README.md",download_dir/"README.md")
        shutil.copyfile(ROOT.parent/slug/"slides/slides.md",download_dir/"slides.md")
        cards="".join(f'<a class="lesson-row" href="{r["page"]}"><span class="lesson-no">{r["number"]:02d}</span><span class="lesson-details"><strong>{H(r["title"])}</strong><small>{H(badge(r["runtime"]))}</small></span><span class="status" data-progress="{r["number"]}">未完成</span></a>' for r in rows)
        online=sum(r["runtime"]=="browser" for r in rows)
        lecture=(f'<a class="secondary" href="decks/{slug}/#/contents">Slidev 授课版 ↗</a>' if with_slides else '')
        body=f'''<main id="main" class="home"><a href="learning-path.html">← 统一学习路线</a><section class="hero"><div><p class="eyebrow">SRE NETWORK LAB / COURSE</p><h1>{H(title)}</h1><p>{H(description)}</p><p>{len(rows)} 讲 · {online} 讲在线执行 · {len(rows)-online} 讲本地 PyTorch</p><a class="primary" href="{rows[0]["page"]}">开始学习 →</a>{lecture}</div><div class="hero-aside"><div class="progress-track" role="progressbar" aria-label="模块进度" aria-valuemin="0" aria-valuemax="{len(rows)}" aria-valuenow="0"><span id="progress-fill"></span></div><p id="progress-text">0 / {len(rows)} 已完成</p><p>进度保存在当前浏览器，模块间独立。</p></div></section><div class="method"><a href="course-notebooks/{slug}/README.md" download>本地环境指南 ↓</a><a href="course-notebooks/{slug}/slides.md" download>Slidev 源课件 ↓</a><a href="https://github.com/avaargsh/sre-network-lab/archive/refs/heads/main.zip">完整项目 ↓</a></div><section class="module">{cards}</section><p class="muted">阅读与标准库实验已集成本站；PyTorch 训练、真实 GPU/集群实验仍需在本地或授权环境执行。教学算例不代表生产性能。</p></main>'''
        name=f"course-{slug}.html"
        (destination/name).write_text(page(title,body,course=slug,course_count=len(rows),brand=title),encoding="utf-8")
        modules.append({"id":slug,"title":title,"description":description,"page":name,
                        "lessons":[{k:v for k,v in r.items() if k not in {"source","nb"}} for r in rows]})
        if with_slides: modules[-1]["deck"]=f"decks/{slug}/#/contents"
    lessons=sum(len(m["lessons"]) for m in modules)
    online=sum(r["runtime"]=="browser" for m in modules for r in m["lessons"])
    manifest={"schema":1,"lessons":lessons,"browser_lessons":online,"local_lessons":lessons-online,"modules":modules}
    (destination/"course-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    practice_count=write_practice_catalog(destination,page,modules,EXERCISES)
    capstone_count=write_capstone_catalog(destination,page,modules)
    cards="".join(f'<section class="module"><div class="module-head"><h2>{H(m["title"])}</h2><p>{H(m["description"])}</p><p>{len(m["lessons"])} 讲 · {sum(r["runtime"]=="browser" for r in m["lessons"])} 在线 Python</p><a href="{m["page"]}">进入课程 →</a></div></section>' for m in modules)
    external="".join(f'<section class="module"><div class="module-head"><h2>{H(title)}</h2><p>{H(desc)}</p><p>当前本地数学源码包不包含此模块</p><a href="https://github.com/avaargsh/sre-network-lab/tree/main/courses/{slug}">仓库课程 →</a></div></section>' for slug,title,desc in pending)
    advanced=build_agent_catalog(destination,page)
    body=f'<main id="main" class="home"><section class="hero"><div><p class="eyebrow">SRE NETWORK LAB / LEARNING STUDIO</p><h1>从数学到 AI 工程</h1><p>统一阅读、可执行实验、独立复述和本地下载。</p><a class="primary" href="practice.html">核心编程题库 · {practice_count} 道 →</a> <a class="secondary" href="capstones.html">综合工程项目 · {capstone_count} 个 →</a></div><div class="hero-aside"><div class="metric"><strong>{lessons}</strong><span>本站课程</span></div><div class="metric"><strong>{online}</strong><span>浏览器 Python 实验</span></div><p>{lessons-online} 讲需本地 CPU PyTorch；真实 GPU/集群专项另行验证。</p></div></section><div class="catalog">{cards}{external}</div>{advanced}<p><a href="https://github.com/avaargsh/sre-network-lab/archive/refs/heads/main.zip">下载完整项目源码 ↓</a></p></main>'
    (destination/"learning-path.html").write_text(page("统一学习路线",body,brand="Learning Studio"),encoding="utf-8")
    print(f"Unified catalog: {len(modules)} modules, {lessons} lessons, {online} browser, {lessons-online} local")
