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
    for row in lessons:
        token=chr(96)+"notebooks/"+row["notebook"]+chr(96)
        if generated.count(token)!=1:
            raise ValueError(f"expected one canonical notebook reference: {row['notebook']}")
        link=f'<a href="/{escape(row["download"],quote=True)}" download>下载 Notebook</a> · <a href="/{escape(row["page"],quote=True)}#practice">阅读与运行实验</a>'
        generated=generated.replace(token,link)
    return generated,headings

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
        index[slug]={"headings":headings,"entry":f"decks/{slug}/#/contents"}
    (destination/"deck-manifest.json").write_text(json.dumps(index,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Built {len(index)} additional Slidev decks; {sum(len(d['headings']) for d in index.values())} lesson aliases")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=DIST)
    build(p.parse_args().output.resolve())
