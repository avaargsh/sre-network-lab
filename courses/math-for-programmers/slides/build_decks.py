"""Compile the five additional course decks using one pinned Slidev toolchain.

Generated entries live in disposable workspaces. Original decks are never edited.
The original Math Studio paths and standalone Math-only ZIP remain supported.
"""
import argparse
from html import escape
import json
import re
import shutil
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path

SLIDES=Path(__file__).resolve().parent
DIST=SLIDES.parent/"dist"
COURSES=SLIDES.parent.parent
SPECS={"ai-foundations":11,"deep-learning":16,"llm-studio":13,"post-training":12,"ai-infra":18}

def teaching_guides(slug):
    rows=json.loads((SLIDES.parent/"courseware/core_ai_guides.json").read_text(encoding="utf-8"))
    selected=[g for g in rows if g["module"]==slug]
    if len({g["number"] for g in selected})!=len(selected):
        raise ValueError(f"duplicate core AI teaching guide: {slug}")
    return {g["number"]:g for g in selected}

def guide_slides(g,row):
    """Append two teaching slides without changing lesson/practice ordering."""
    tag=f'{g["number"]:02d}'
    steps="\n".join(f'<li v-click>{escape(step)}</li>' for step in g["steps"])
    quiz=g["post"]
    choices=" · ".join(f'{i+1}. {escape(option)}' for i,option in enumerate(quiz["options"]))
    answer=escape(quiz["options"][quiz["correct"]])
    return (
        f'\n\n---\nrouteAlias: derive-{tag}\n---\n\n'
        f'# {tag}｜逐步推导\n\n'
        f'<p class="text-base">{escape(g["title"])}</p>\n\n'
        f'<ol data-core-ai-derivation="{tag}" class="space-y-2 text-base leading-snug">\n{steps}\n</ol>\n\n'
        f'<Link to="worked-{tag}">手算与检测 →</Link> · <Link to="lesson-{tag}">返回本课</Link>\n\n'
        f'<!-- 讲师：先提出问题，每次只揭示一步；请学生先预测下一步。{escape(g["hook"])} -->'
        f'\n\n---\nrouteAlias: worked-{tag}\n---\n\n'
        f'# {tag}｜手算与检测\n\n'
        f'<div data-core-ai-worked="{tag}" class="text-base leading-snug">\n'
        f'<p>{escape(g["worked"])}</p>\n'
        f'<p><strong>课堂检测：</strong>{escape(quiz["question"])}</p>\n'
        f'<p>{choices}</p>\n'
        f'<p v-click data-core-ai-answer><strong>答案：</strong>{answer}。{escape(quiz["explanation"])}</p>\n'
        f'</div>\n\n'
        f'<a href="/{escape(row["page"],quote=True)}#practice">阅读与运行实验</a> · <Link to="derive-{tag}">返回推导</Link> · <Link to="contents">课程目录</Link>\n\n'
        f'<!-- 讲师：请学生作答再揭示答案。迁移练习：{escape(g["exercise"])} 参考：{escape(g["answer"])} 边界：{escape(g["boundary"])} -->\n'
    )

def prepare_entry(slug, source, lessons):
    if slug not in SPECS or len(lessons)!=SPECS[slug]:
        raise ValueError("invalid module")
    if not source.startswith("---\n") or re.search(r"^routerMode:",source,re.M):
        raise ValueError("expected canonical deck frontmatter")
    headings={int(n):title for n,title in re.findall(r"^routeAlias: lesson-(\d{2})\n---\n\s*# (.+)$",source,re.M)}
    if sorted(headings)!=list(range(1,SPECS[slug]+1)):
        raise ValueError(f"invalid slide aliases: {slug}")
    if source.count("\n---\n\n# 课程地图")<1:
        raise ValueError(f"missing course map: {slug}")
    generated=source.replace("---\n","---\nrouterMode: hash\nwakeLock: false\n",1)
    generated=generated.replace("\n---\n\n# 课程地图","\n---\nrouteAlias: contents\n---\n\n# 课程地图",1)
    # Add a static return link on the cover, leaving the authored teaching notes intact.
    cover=generated.index("\n---\nrouteAlias: contents")
    cover_text=generated[:cover].rstrip()
    note=cover_text.rfind('<!--')
    if note>=0 and cover_text.endswith('-->'):
        cover_text=cover_text[:note].rstrip()+f'\n\n<a href="/course-{slug}.html">返回课程目录</a>\n\n'+cover_text[note:]
    else:
        cover_text+=f'\n\n<a href="/course-{slug}.html">返回课程目录</a>'
    generated=cover_text+'\n'+generated[cover:]
    guides=teaching_guides(slug)
    if not set(guides)<=set(headings): raise ValueError(f"unknown guide lesson: {slug}")
    supplemental=[]
    for row in lessons:
        token=chr(96)+"notebooks/"+row["notebook"]+chr(96)
        if generated.count(token)!=1:
            raise ValueError(f"expected one canonical notebook reference: {row['notebook']}")
        link=f'<a href="/{escape(row["download"],quote=True)}" download>下载 Notebook</a> · <a href="/{escape(row["page"],quote=True)}#practice">阅读与运行实验</a>'
        n=row["number"]
        if n in guides:
            link+=f' · <Link to="derive-{n:02d}">逐步推导</Link>'
            supplemental.append(guide_slides(guides[n],row))
        generated=generated.replace(token,link)
    return generated.rstrip()+"".join(supplemental)+"\n",headings

class Assets(HTMLParser):
    def __init__(self,base):
        super().__init__()
        self.base=base
        self.paths=[]
    def handle_starttag(self,tag,attrs):
        for key,value in attrs:
            if key in {"src","href"} and value and value.startswith(self.base):
                self.paths.append(value.split("?",1)[0])

def verify_assets(destination,slug):
    base=f"/decks/{slug}/"
    deck=destination/"decks"/slug
    parser=Assets(base)
    parser.feed((deck/"index.html").read_text(encoding="utf-8"))
    if not parser.paths or any(not (destination/p.lstrip("/")).is_file() for p in parser.paths):
        raise ValueError(f"missing built assets for {slug}")
    (deck/"_redirects").unlink(missing_ok=True)

def build(destination):
    manifest=json.loads((destination/"course-manifest.json").read_text(encoding="utf-8"))
    cli=SLIDES/"node_modules/.bin/slidev"
    if not cli.is_file(): raise RuntimeError("npm ci must run in math-for-programmers/slides")
    index={}
    for module in manifest["modules"]:
        slug=module["id"]
        if slug not in SPECS: continue
        source=(COURSES/slug/"slides/slides.md").read_text(encoding="utf-8")
        entry,headings=prepare_entry(slug,source,module["lessons"])
        out=destination/"decks"/slug
        with tempfile.TemporaryDirectory(prefix=".deck-",dir=SLIDES) as tmp:
            work=Path(tmp)
            (work/"slides.md").write_text(entry,encoding="utf-8")
            shutil.copyfile(SLIDES/"package.json",work/"package.json")
            (work/"node_modules").symlink_to(SLIDES/"node_modules",target_is_directory=True)
            subprocess.run([str(cli),"build","slides.md","--base",f"/decks/{slug}/","--out",str(out.resolve())],
                           cwd=work,check=True,timeout=240)
        verify_assets(destination,slug)
        for row in module["lessons"]:
            n=row["number"]
            reading=(destination/row["page"]).read_text(encoding="utf-8")
            for route in (f"decks/{slug}/#/lesson-{n:02d}",f"decks/{slug}/#/presenter/lesson-{n:02d}"):
                if route not in reading: raise ValueError(f"missing reading link {route}")
        guides=teaching_guides(slug)
        index[slug]={"headings":headings,"entry":f"decks/{slug}/#/contents",
                     "derivations":{str(n):len(g["steps"]) for n,g in guides.items()}}
    (destination/"deck-manifest.json").write_text(json.dumps(index,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Built {len(index)} additional Slidev decks; {sum(len(d['headings']) for d in index.values())} lesson aliases")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=DIST)
    build(p.parse_args().output.resolve())
