"""Generate local SVG illustrations and copy the original notebooks for download."""
from pathlib import Path
import re
import shutil
import sys
import math

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "courseware"))
from charts import chart, ticks, visuals

PUBLIC = ROOT / "public"
NB = PUBLIC / "notebooks"
GRAPH = PUBLIC / "graphs"
NB.mkdir(parents=True, exist_ok=True)
GRAPH.mkdir(parents=True, exist_ok=True)

# Remove stale generated assets only, not arbitrary files in the project.
for path in NB.glob("*.ipynb"):
    path.unlink()
for path in GRAPH.glob("*.svg"):
    path.unlink()
for path in sorted((ROOT.parent / "notebooks").glob("*.ipynb")):
    shutil.copyfile(path, NB / path.name)

def save(name, html, index=0):
    svg = re.findall(r"<svg\b.*?</svg>", html, re.S)[index]
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    svg = svg.replace("<title>", '''<style>
    text { font: 13px system-ui, sans-serif; fill: #334155; }
    .axis { stroke: #64748b; stroke-width: 1.5; fill: none; }
    .gridline { stroke: #dbe4ec; stroke-width: 1; }
    </style><title>''', 1)
    (GRAPH / (name + ".svg")).write_text(svg, encoding="utf-8")

for n, name in [(1,"fare"),(8,"derivative"),(10,"step"),(15,"descent"),(16,"spectrum")]:
    save(name, visuals(n))
for i, name in enumerate(("bode-magnitude","bode-phase","nyquist")):
    save(name, visuals(17), i)

# Additional diagrams match the notebook examples.
xs = [1+i/100 for i in range(101)]
save("root", chart("Root finding","Root lies where x²−2 crosses zero.", (1,2,-1.1,2.1),
     [("x²−2", [(x,x*x-2) for x in xs]),("zero",[(1,0),(2,0)])],
     "x","f(x)",ticks([1,1.25,1.5,1.75,2]),ticks([-1,0,1,2]),
     markers=[(math.sqrt(2),0,"sqrt(2)")]))
ts = [i*2*math.pi/120 for i in range(121)]
save("wave", chart("Sine and cosine","Two periodic projections of the unit circle.",(0,2*math.pi,-1.1,1.1),
     [("cos",[(t,math.cos(t)) for t in ts]),("sin",[(t,math.sin(t)) for t in ts])],
     "theta (rad)","value",[(0,"0"),(math.pi/2,"π/2"),(math.pi,"π"),(3*math.pi/2,"3π/2"),(2*math.pi,"2π")],ticks([-1,0,1])))
ts = [i/20 for i in range(61)]
save("integral", chart("Velocity and accumulated displacement","v(t)=2t; integral from 0 to 3 is 9.",(0,3,0,6.5),
     [("v(t)",[(t,2*t) for t in ts])],"t (s)","v",ticks([0,1,2,3]),ticks([0,2,4,6])))
save("latency", chart("Latency samples","The last sample is 1000; others range from 10 to 14.",(0.5,6.5,0,1050),
     [("latency",list(enumerate([10,11,12,13,14,1000],1)))],"sample","ms",ticks(range(1,7)),ticks([0,250,500,750,1000]),bars=True))
save("fit", chart("Linear regression","The four synthetic samples lie on y=2x+1.",(0,5,0,12),
     [("y=2x+1",[(0,1),(5,11)])],"x","y",ticks(range(6)),ticks([0,3,6,9,12]),
     markers=[(x,2*x+1,"") for x in range(4)]))
print(f"Prepared {len(list(NB.glob('*.ipynb')))} notebooks and {len(list(GRAPH.glob('*.svg')))} diagrams.")
(PUBLIC / "favicon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#0f2843"/><path d="M14 44V20l18 17 18-17v24" fill="none" stroke="#86efdc" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    encoding="utf-8")

# Reuse the reading site's authored derivations; one source of truth.
import json
from html import escape
guides=json.loads((ROOT.parent/"courseware/lesson_guides.json").read_text(encoding="utf-8"))
assert [g["number"] for g in guides]==list(range(1,19))
derivations=ROOT/"derivations"
derivations.mkdir(exist_ok=True)
for guide in guides:
    number=guide["number"]
    steps="\n".join(f'<li v-click>{escape(step)}</li>' for step in guide["steps"])
    markdown=(
        f"---\nrouteAlias: derive-{number:02d}\n---\n\n"
        f"# 第 {number:02d} 课 · 逐步推导\n\n"
        f"<p>{escape(guide['title'])}</p>\n\n"
        f'<ol class="space-y-3 text-lg">\n{steps}\n</ol>\n\n'
        f"<Link to=\"lesson-{number:02d}\">返回本课开场</Link> · <Link to=\"contents\">课程目录</Link>\n"
    )
    (derivations/f"{number:02d}.md").write_text(markdown,encoding="utf-8")
print("Prepared 18 Slidev derivations from the shared guide data")
