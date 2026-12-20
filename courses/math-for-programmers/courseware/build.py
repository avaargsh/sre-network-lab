"""Build the static courseware directly from canonical Jupyter notebooks."""
import argparse
import html
import json
import re
import shutil
from pathlib import Path

from charts import visuals
from extra_charts import extra_visuals
from pedagogy import teaching_sections, write_guides, projects_body, learning_body
from render import code_block, inline, markdown
from online import lab, local_bundle
from catalog import build_catalog

ROOT = Path(__file__).resolve().parent.parent
COURSEWARE = ROOT / "courseware"
H = html.escape


def load_lessons():
    lessons = []
    for path in sorted((ROOT/"notebooks").glob("*.ipynb")):
        nb = json.loads(path.read_text(encoding="utf-8"))
        info = nb["metadata"]["course"]
        if not re.fullmatch(r"[a-z0-9-]+", info["slug"]):
            raise ValueError(f"Invalid slug in {path}")
        number = info["number"]
        if path.name != f"{number:02d}-{info['slug']}.ipynb":
            raise ValueError(f"Notebook filename and ID disagree: {path}")
        lessons.append({**info, "filename": path.name, "path": path, "cells": nb["cells"]})
    if [item["number"] for item in lessons] != list(range(1,19)):
        raise ValueError("Expected 18 ordered lessons")
    return lessons


def href(lesson):
    return f"lesson-{lesson['number']:02d}.html"


def page(title, body, *, lesson=None, course=None, course_count=18, brand='MATH STUDIO',
         description='数学直觉、公式与可运行 Python 实验：程序员数学通识课。',extra_head=''):
    data = f' data-lesson="{lesson}"' if lesson else ''
    if course:
        data += f' data-course="{H(course,quote=True)}" data-course-count="{course_count}"'
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{H(title)} · SRE Network Lab</title><meta name="description" content="{H(description,quote=True)}">
<link rel="stylesheet" href="style.css"><script src="app.js" defer></script><script src="pedagogy.js" defer></script><script src="practice-progress.js" defer></script><script src="online.js" defer></script><script src="core-ai.js" defer></script>{extra_head}</head>
<body{data}><a class="skip" href="#main">跳到课程内容</a><header class="topbar"><a class="brand" href="learning-path.html"><span class="brand-mark" aria-hidden="true">∑</span><span>SRE NETWORK LAB<small> / {H(brand)}</small></span></a><a class="repo" href="https://github.com/avaargsh/sre-network-lab">源代码 ↗</a></header>
{body}<footer>SRE Network Lab · Notebook 为内容源 · 教学示例非生产模型</footer></body></html>'''


def home(lessons, with_slides=False):
    lecture_link = ' <a class="secondary" href="slides/#/contents">打开 Slidev 授课版 ↗</a>' if with_slides else ""
    modules = {}
    for l in lessons:
        modules.setdefault(l["module"], []).append(l)
    chunks=[]
    for i,(name,items) in enumerate(modules.items(),1):
        rows=[]
        for l in items:
            rows.append(f'''<a class="lesson-row" href="{href(l)}"><span class="lesson-no">{l['number']:02d}</span>
<span class="lesson-details"><strong>{H(l['title'])}</strong><small>{H(l['application'])}</small></span><span class="status" data-progress="{l['number']}">未完成</span><span class="arrow" aria-hidden="true">→</span></a>''')
        chunks.append(f'<section class="module"><div class="module-head"><span>MODULE {i:02d}</span><h2>{H(name)}</h2></div>{"".join(rows)}</section>')
    body=f'''<main id="main" class="home">
<section class="hero"><div><p class="eyebrow">数学 × 工程 × 代码</p><h1>把数学讲明白。</h1><p class="hero-copy">从一个现实问题开始，用图像建立直觉，把公式翻译成 Python，再亲手验证。为有编程基础的学习者准备的 18 节通识课。</p><a class="primary" href="{href(lessons[0])}">开始第一课 <span aria-hidden="true">→</span></a>{lecture_link}</div>
<div class="hero-aside"><div class="metric"><strong>18</strong><span>独立实验课程</span></div><div class="metric"><strong>30<small> min</small></strong><span>建议每课时长</span></div><div class="progress-track" role="progressbar" aria-label="课程进度" aria-valuemin="0" aria-valuemax="18" aria-valuenow="0"><span id="progress-fill"></span></div><p id="progress-text" aria-live="polite">0 / 18 已完成</p><p class="muted">进度保存在当前浏览器。</p></div></section>
<nav class="method" aria-label="扩展学习"><a href="learning-path.html">六大课程学习路线 →</a><a href="projects.html">三个阶段综合实验 →</a><a href="math-studio-local.zip" download>下载数学课程完整源码包 ↓</a><a href="https://github.com/avaargsh/sre-network-lab/archive/refs/heads/main.zip">下载完整项目 ↓</a></nav>
<div class="method"><strong>课堂方法</strong><span>提出问题</span><b>→</b><span>建立直觉</span><b>→</b><span>公式</span><b>→</b><span>运行代码</span><b>→</b><span>复述</span></div>
<div class="catalog-title"><div><p class="eyebrow">CURRICULUM</p><h2>课程目录</h2></div><span>6 个模块 · 18 节</span></div><div class="catalog">{"".join(chunks)}</div></main>'''
    return page("程序员数学通识课",body)


def sections(lesson):
    """A level-two heading starts a slide; subsequent cells belong to that slide."""
    result=[{"title":"本课导读","body":[]}]
    for cell in lesson["cells"]:
        source="".join(cell["source"])
        if cell["cell_type"]=="markdown":
            first,*rest=source.splitlines()
            if first.startswith("# "):
                source="\n".join(rest)
            elif first.startswith("## "):
                result.append({"title":re.sub(r"^\d{2} · ", "", first[3:]),"body":[]})
                source="\n".join(rest)
            if source.strip():
                result[-1]["body"].append(markdown(source))
        elif cell["cell_type"]=="code":
            result[-1]["body"].append(code_block(source))
        else:
            raise ValueError("Unsupported notebook cell")
    graphic=visuals(lesson["number"]) or extra_visuals(lesson["number"])
    if graphic:
        result.insert(min(2,len(result)),{"title":"观察图像 · 建立直觉","body":[graphic]})
    intro,end=teaching_sections(lesson['number'])
    return result[:1]+intro+result[1:]+[{"title":"在线 Python 实验 · 编辑与运行","body":[lab(lesson)]}]+end


def lesson_page(lesson, lessons, with_slides=False):
    n=lesson["number"]
    slides=sections(lesson)
    outline=''.join(f'<li><a href="#section-{i+1}" data-slide-link="{i}">{i+1:02d} · {inline(slide["title"])}</a></li>' for i,slide in enumerate(slides))
    slide_html=''.join(f'<section class="slide" id="section-{i+1}" data-slide="{i}"><p class="eyebrow">SECTION {i+1:02d} / {len(slides):02d}</p><h2 tabindex="-1">{inline(slide["title"])}</h2>{"".join(slide["body"])}</section>' for i,slide in enumerate(slides))
    prev=f'<a href="{href(lessons[n-2])}">← 上一课</a>' if n>1 else '<a href="index.html">← 课程目录</a>'
    next_=f'<a href="{href(lessons[n])}">下一课 →</a>' if n<len(lessons) else '<a href="index.html">返回课程目录 →</a>'
    if with_slides:
        presentation_link = f'<div class="lesson-actions"><a class="primary" href="slides/#/lesson-{n:02d}">打开 Slidev 课件 ↗</a><a class="secondary" href="slides/#/derive-{n:02d}">Slidev 分步推导</a><a class="secondary" href="slides/#/presenter/lesson-{n:02d}">讲师模式</a></div>'
        presentation_controls = ""
    else:
        presentation_link = '<button class="secondary" type="button" id="presentation" aria-pressed="false">进入讲课模式</button>'
        presentation_controls = '<div class="slide-controls" id="slide-controls" hidden><button type="button" id="prev-slide">← 上一页</button><span id="slide-count" aria-live="polite"></span><button type="button" id="next-slide">下一页 →</button><span class="keyboard-hint">方向键翻页 · Esc 退出</span></div>\n'
    body=f'''<div class="lesson-layout"><aside class="sidebar"><a class="back" href="index.html">← 全部课程</a><p class="eyebrow">LESSON {n:02d} / 18</p><h2>{H(lesson['title'])}</h2><ol class="outline" aria-label="本课目录">{outline}</ol><a class="download" href="notebooks/{H(lesson['filename'])}" download>↓ 下载 Jupyter Notebook</a><p class="muted">可直接在网页编辑运行核心 Python 实验，或下载 Notebook 本地练习。</p></aside>
<main id="main" class="lesson-main"><div class="lesson-top"><div><p class="eyebrow">{H(lesson['module'])} / 第 {n:02d} 课</p><h1>{H(lesson['title'])}</h1><p class="muted">{H(lesson['application'])} · {lesson['minutes']} 分钟</p></div>{presentation_link}</div>
{presentation_controls}<div id="deck">{slide_html}</div><div class="lesson-end"><button type="button" class="primary" id="complete" aria-pressed="false">标记本课完成</button><nav aria-label="前后课程">{prev}{next_}</nav></div></main></div>'''
    return page(lesson["title"],body,lesson=n)


def build(destination, with_slides=False):
    lessons=load_lessons()
    destination.mkdir(parents=True, exist_ok=True)
    downloads=destination/"notebooks"
    downloads.mkdir(exist_ok=True)
    for name in ["style.css","app.js","pedagogy.js","practice-progress.js","online.js","runner-frame.html","runner-frame.js","python-worker.js","_headers","core-ai.js"]:
        shutil.copyfile(COURSEWARE/name,destination/name)
    shutil.copytree(ROOT/"projects",destination/"projects",dirs_exist_ok=True,ignore=shutil.ignore_patterns("__pycache__",".ipynb_checkpoints"))
    write_guides(destination)
    local_bundle(destination)
    (destination/"projects.html").write_text(page("阶段综合实验",projects_body()),encoding="utf-8")
    build_catalog(destination,page,lessons,with_slides)
    (destination/"index.html").write_text(home(lessons, with_slides),encoding="utf-8")
    for l in lessons:
        (destination/href(l)).write_text(lesson_page(l,lessons,with_slides),encoding="utf-8")
        shutil.copyfile(l["path"],downloads/l["filename"])
    (destination/"404.html").write_text(page("页面不存在",'<main id="main" class="home"><h1>页面不存在</h1><a class="primary" href="/index.html">返回课程目录</a></main>'),encoding="utf-8")
    print(f"Built {len(lessons)} lessons and {len(lessons)} downloads in {destination}")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=ROOT/"dist")
    parser.add_argument("--with-slides",action="store_true",help="Link to the integrated Slidev build")
    args=parser.parse_args()
    build(args.output,args.with_slides)
