"""Public practice metadata and static navigation; no grading or learner state."""
import json
from html import escape
from online import lab
from tiered_exercises import TIERED_EXERCISES


def practice_rows(modules, exercises, tiered=None):
    tiered = {} if tiered is None else tiered
    for course, number, level in tiered:
        if level not in (2,3) or (course, number) not in exercises:
            raise ValueError(f"Invalid tiered exercise: {course}/{number}/{level}")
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
            runtime = row["runtime"]
            if runtime not in {"browser", "local"}:
                raise ValueError(f"Unknown notebook runtime: {runtime}")
            topic = f"{slug}:{number:02d}"
            anchor = "practice" if runtime == "browser" else "coding-practice"
            for level in (1,2,3):
                exercise = exercises[(slug,number)] if level==1 else tiered.get((slug,number,level))
                if exercise is None:
                    continue
                href = f'{row["page"]}#{anchor}' if level==1 else f"practice-{slug}-{number:02d}-l{level}.html"
                rows.append({"id": f"{topic}:l{level}", "topic_id": topic, "level": level,
                             "course": slug, "lesson": number, "title": exercise["title"],
                             "task": exercise["task"], "case_count": len(exercise["cases"]),
                             "notebook_runtime": runtime, "href": href})
    return rows


def write_practice_catalog(destination, page, modules, exercises):
    rows = practice_rows(modules, exercises, TIERED_EXERCISES)
    manifest = {"schema": 1, "count": len(rows), "exercises": rows}
    (destination / "practice-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        if row["level"] == 1:
            continue
        peers = [r for r in rows if r["topic_id"] == row["topic_id"]]
        nav = " ".join(f'<a class="secondary" href="{escape(p["href"],quote=True)}">L{p["level"]} · {escape(p["title"])}</a>' if p["id"] != row["id"] else f'<strong aria-current="page">L{p["level"]}</strong>' for p in peers)
        exercise = TIERED_EXERCISES[(row["course"],row["lesson"],row["level"])]
        editor = lab({"course":row["course"],"number":row["lesson"]},practice_only=True,exercise=exercise,exercise_id=row["id"])
        body = f'<main id="main" class="home"><a href="practice.html">← 核心编程题库</a><h1>{escape(row["title"])}</h1><nav class="method" aria-label="选择难度">{nav}</nav><section class="slide">{editor}</section></main>'
        (destination / row["href"]).write_text(page(row["title"],body,brand="Learning Studio"),encoding="utf-8")
    cards = []
    for module in modules:
        entries = [r for r in rows if r["course"] == module["id"]]
        if not entries:
            continue
        links = "".join(f'<a class="lesson-row" data-practice-entry="{escape(r["id"], quote=True)}" data-topic-id="{escape(r["topic_id"], quote=True)}" data-level="{r["level"]}" href="{escape(r["href"], quote=True)}"><span class="lesson-no">{r["lesson"]:02d}</span><span class="lesson-details"><strong>{escape(r["title"])}</strong><small>{escape(r["task"])}</small></span><span class="status">L{r["level"]} · {r["case_count"]} 组 <span data-practice-result></span></span></a>' for r in entries)
        cards.append(f'<section class="module"><h2>{escape(module["title"])}</h2>{links}</section>')
    empty = "<p>当前源码包不包含核心 AI 编程练习。</p>" if not rows else ""
    counts = " · ".join(f"L{level} {sum(r['level']==level for r in rows)} 道" for level in (1,2,3))
    body = f'<main id="main" class="home"><a href="learning-path.html">← 统一学习路线</a><h1>核心编程题库</h1><p>{len(rows)} 道题 · {counts} · 公开自测，非正式认证。</p><p>L1 进入课程后选择编程填空与自测；L2/L3 使用独立练习页面；本地 PyTorch 课的独立自测不执行原始 Notebook。</p><section class="module" data-practice-dashboard><h2>本地学习掌握度</h2><p data-mastery-summary role="status">启用 JavaScript 后查看本地自测进度。</p><p>掌握：同一知识点三级题目最近一次自测均通过。仅为本地学习信号，不是能力认证。</p><div data-mastery-topics></div><section class="slide"><h3>学习记录备份与恢复</h3><p>导出仅包含答题统计，不含代码草稿；恢复仅填补尚无本地记录的题目，不覆盖已有记录。</p><div class="python-actions"><button type="button" class="secondary" data-progress-export>导出学习记录 JSON</button><label>选择备份文件 <input type="file" accept=".json,application/json" data-progress-file></label><button type="button" class="secondary" data-progress-import>恢复缺失记录</button></div><p data-progress-backup-status role="status"></p></section><h3>待复习错题</h3><div data-review-list></div><h3>尚未练习</h3><div data-next-list></div></section>{empty}<div class="catalog">{"".join(cards)}</div></main>'
    (destination / "practice.html").write_text(page("核心编程题库", body, brand="Learning Studio"), encoding="utf-8")
    return len(rows)
