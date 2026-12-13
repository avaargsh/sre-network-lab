"""Run each exercise on the actual self-hosted Python/Wasm runtime."""
import functools
import http.server
import json
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from exercises import EXERCISES
from tiered_exercises import TIERED_EXERCISES
from online_browser_check import Assets

DIST=Path(sys.argv[1]).resolve()

def main():
    assert (DIST/"python-runtime/pyodide.asm.wasm").is_file()
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Assets,directory=str(DIST))) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        origin=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                context=browser.new_context(accept_downloads=True,viewport={"width":1280,"height":900})
                page=context.new_page()
                errors=[];external=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.on("request",lambda r:external.append(r.url) if not r.url.startswith((origin+"/","blob:","data:")) else None)
                entries=[(slug,n,1,e) for (slug,n),e in EXERCISES.items()]+[(slug,n,level,e) for (slug,n,level),e in TIERED_EXERCISES.items()]
                for index,(slug,n,level,e) in enumerate(entries):
                    route=f"{slug}-lesson-{n:02d}.html" if level==1 else f"practice-{slug}-{n:02d}-l{level}.html"
                    page.goto(f"{origin}/{route}")
                    mode=page.locator("[data-python-mode]")
                    editor=page.locator("[data-python-editor]")
                    run=page.locator("[data-python-run]")
                    status=page.locator("[data-python-status]")
                    output=page.locator("[data-python-output]")
                    original=editor.input_value()
                    standalone=mode.input_value()=="practice"
                    if standalone:
                        expect(mode.locator("option")).to_have_count(1)
                        if level==1:
                            expect(page.get_by_text("本地真实 PyTorch CPU 实验",exact=True)).to_be_visible()
                        else:
                            expect(page.locator("[data-exercise-id]")).to_have_attribute("data-exercise-id",f"{slug}:{n:02d}:l{level}")
                    else:
                        editor.fill(original+"\n# example draft")
                        mode.select_option("practice")
                    record=page.locator("[data-practice-record]")
                    expect(record).to_contain_text("尝试 0 次")
                    expect(run).to_have_text("运行自测")
                    expect(editor).to_have_value(e["starter"])
                    run.click();expect(status).to_contain_text("自测未通过",timeout=110000)
                    expect(output).to_contain_text("通过 0/5")
                    expect(record).to_contain_text("尝试 1 次 · 通过 0 次")
                    if index==0:
                        dashboard=context.new_page()
                        dashboard.on("pageerror",lambda e:errors.append(str(e)))
                        dashboard.on("request",lambda r:external.append(r.url) if not r.url.startswith((origin+"/","blob:","data:")) else None)
                        dashboard.goto(f"{origin}/practice.html")
                        expect(dashboard.locator("[data-mastery-summary]")).to_contain_text("已练习 1 题")
                        expect(dashboard.locator("[data-review-list] a")).to_have_count(1)
                        expect(dashboard.locator("[data-next-list] a")).to_have_count(len(entries)-1)
                        dashboard.close()
                    editor.fill(e["wrong"])
                    run.click();expect(status).to_contain_text("自测未通过",timeout=110000)
                    expect(output).to_contain_text("FAIL:")
                    editor.fill(e["solution"])
                    run.click();expect(status).to_have_text("自测执行完成，请查看逐项结果。",timeout=110000)
                    expect(output).to_contain_text("通过 5/5")
                    expect(output).not_to_contain_text("FAIL:")
                    expect(record).to_contain_text("尝试 3 次 · 通过 1 次")
                    with page.expect_download() as download:
                        page.locator("[data-python-download]").click()
                    if level>1:
                        assert download.value.suggested_filename==f"{slug}-{n:02d}-l{level}.py"
                    source=Path(download.value.path()).read_text()
                    assert e["solution"] in source and "_practice_cases" in source
                    if not standalone:
                        mode.select_option("example")
                        expect(editor).to_have_value(original+"\n# example draft")
                        mode.select_option("practice")
                        expect(editor).to_have_value(e["solution"])
                    page.reload()
                    if not standalone:
                        page.locator("[data-python-mode]").select_option("practice")
                    expect(editor).to_have_value(e["solution"])
                    expect(page.locator("[data-practice-record]")).to_contain_text("尝试 3 次 · 通过 1 次")
                    page.locator("[data-python-reset]").click()
                    expect(editor).to_have_value(e["starter"])
                    if not standalone:
                        mode.select_option("example")
                        page.locator("[data-python-reset]").click()
                        expect(editor).to_have_value(original)
                    page.reload()
                    if not standalone:
                        page.locator("[data-python-mode]").select_option("practice")
                    expect(page.locator("[data-practice-record]")).to_contain_text("尝试 3 次 · 通过 1 次")
                    expect(editor).to_have_value(e["starter"])
                    print(f"{slug} {n:02d} L{level}: starter fail / misconception fail / solution 5/5 / download / persistent drafts / persisted outcomes PASS",flush=True)
                page.goto(f"{origin}/practice.html")
                expect(page.locator("[data-mastery-summary]")).to_contain_text(f"最近通过 {len(entries)}/{len(entries)} 题")
                expect(page.locator("[data-mastery-summary]")).to_contain_text("已掌握 24/24 个知识点")
                expect(page.locator("[data-review-list]")).to_contain_text("暂无待复习错题")
                expect(page.locator("[data-next-list]")).to_contain_text("已尝试全部当前题目")
                expect(page.locator("[data-mastery-topics] p")).to_have_count(24)
                with page.expect_download() as downloaded:
                    page.locator("[data-progress-export]").click()
                backup_path=downloaded.value.path()
                backup=json.loads(Path(backup_path).read_text())
                assert backup["schema"]==1 and len(backup["records"])==len(entries)
                assert all("code" not in record and record["attempts"]==3 and record["passed"]==1 for record in backup["records"])
                restored=browser.new_context()
                try:
                    target=restored.new_page()
                    target.on("pageerror",lambda e:errors.append(str(e)))
                    target.on("request",lambda r:external.append(r.url) if not r.url.startswith((origin+"/","blob:","data:")) else None)
                    target.goto(f"{origin}/practice.html")
                    expect(target.locator("[data-mastery-summary]")).to_contain_text("已练习 0 题")
                    target.locator("[data-progress-file]").set_input_files(backup_path)
                    target.locator("[data-progress-import]").click()
                    expect(target.locator("[data-progress-backup-status]")).to_contain_text(f"恢复 {len(entries)} 条 · 保留已有 0 条 · 写入失败 0 条")
                    expect(target.locator("[data-mastery-summary]")).to_contain_text("已掌握 24/24 个知识点")
                    target.locator("[data-progress-import]").click()
                    expect(target.locator("[data-progress-backup-status]")).to_contain_text(f"恢复 0 条 · 保留已有 {len(entries)} 条")
                    target.reload()
                    expect(target.locator("[data-mastery-summary]")).to_contain_text("已掌握 24/24 个知识点")
                finally:
                    restored.close()
                assert not errors,errors
                assert not external,external
                browser.close()
                print(f"{len(entries)} real Wasm coding exercises, {3*len(entries)} grading runs, zero external requests PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
