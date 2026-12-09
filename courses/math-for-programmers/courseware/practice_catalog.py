"""Public practice metadata and static navigation; no grading or learner state."""
import json
from html import escape


def practice_rows(modules, exercises):
    rows = []
    for module in modules:
        slug = module["id"]
        lessons = {row["number"]: row for row in module["lessons"]}
        for course, number in sorted(exercises):
            if course != slug:
                continue
            if number not in lessons:
                raise ValueError(f"Missing practice lesson: {slug}/{number}")
            row = lessons[number]
            exercise = exercises[(slug, number)]
            runtime = row["runtime"]
            if runtime not in {"browser", "local"}:
                raise ValueError(f"Unknown notebook runtime: {runtime}")
            topic = f"{slug}:{number:02d}"
            anchor = "practice" if runtime == "browser" else "coding-practice"
            rows.append({"id": f"{topic}:l1", "topic_id": topic, "level": 1,
                         "course": slug, "lesson": number, "title": exercise["title"],
                         "task": exercise["task"], "case_count": len(exercise["cases"]),
                         "notebook_runtime": runtime, "href": f'{row["page"]}#{anchor}'})
    return rows


def write_practice_catalog(destination, page, modules, exercises):
    rows = practice_rows(modules, exercises)
    manifest = {"schema": 1, "count": len(rows), "exercises": rows}
    (destination / "practice-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cards = []
    for module in modules:
        entries = [r for r in rows if r["course"] == module["id"]]
        if not entries:
            continue
        links = "".join(f'<a class="lesson-row" href="{escape(r["href"], quote=True)}"><span class="lesson-no">{r["lesson"]:02d}</span><span class="lesson-details"><strong>{escape(r["title"])}</strong><small>{escape(r["task"])}</small></span><span class="status">L1 · {r["case_count"]} 组</span></a>' for r in entries)
        cards.append(f'<section class="module"><h2>{escape(module["title"])}</h2>{links}</section>')
    empty = "<p>当前源码包不包含核心 AI 编程练习。</p>" if not rows else ""
    body = f'<main id="main" class="home"><a href="learning-path.html">← 统一学习路线</a><h1>核心编程题库</h1><p>{len(rows)} 道 L1 基础题 · 公开自测，非正式认证。L2/L3 尚未发布。</p><p>进入课程后选择编程填空与自测；本地 PyTorch 课的独立自测不执行原始 Notebook。</p>{empty}<div class="catalog">{"".join(cards)}</div></main>'
    (destination / "practice.html").write_text(page("核心编程题库", body, brand="Learning Studio"), encoding="utf-8")
    return len(rows)
