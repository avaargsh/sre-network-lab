"""Run each exercise on the actual self-hosted Python/Wasm runtime."""
import functools
import http.server
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from exercises import EXERCISES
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
                page=browser.new_page(accept_downloads=True,viewport={"width":1280,"height":900})
                errors=[];external=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.on("request",lambda r:external.append(r.url) if not r.url.startswith((origin+"/","blob:","data:")) else None)
                for (slug,n),e in EXERCISES.items():
                    page.goto(f"{origin}/{slug}-lesson-{n:02d}.html")
                    mode=page.locator("[data-python-mode]")
                    editor=page.locator("[data-python-editor]")
                    run=page.locator("[data-python-run]")
                    status=page.locator("[data-python-status]")
                    output=page.locator("[data-python-output]")
                    original=editor.input_value()
                    standalone=mode.input_value()=="practice"
                    if standalone:
                        expect(mode.locator("option")).to_have_count(1)
                        expect(page.get_by_text("本地真实 PyTorch CPU 实验",exact=True)).to_be_visible()
                    else:
                        editor.fill(original+"\n# example draft")
                        mode.select_option("practice")
                    expect(run).to_have_text("运行自测")
                    expect(editor).to_have_value(e["starter"])
                    run.click();expect(status).to_contain_text("自测未通过",timeout=110000)
                    expect(output).to_contain_text("通过 0/5")
                    editor.fill(e["wrong"])
                    run.click();expect(status).to_contain_text("自测未通过",timeout=110000)
                    expect(output).to_contain_text("FAIL:")
                    editor.fill(e["solution"])
                    run.click();expect(status).to_have_text("自测执行完成，请查看逐项结果。",timeout=110000)
                    expect(output).to_contain_text("通过 5/5")
                    expect(output).not_to_contain_text("FAIL:")
                    with page.expect_download() as download:
                        page.locator("[data-python-download]").click()
                    source=Path(download.value.path()).read_text()
                    assert e["solution"] in source and "_practice_cases" in source
                    if not standalone:
                        mode.select_option("example")
                        expect(editor).to_have_value(original+"\n# example draft")
                        mode.select_option("practice")
                        expect(editor).to_have_value(e["solution"])
                    page.locator("[data-python-reset]").click()
                    expect(editor).to_have_value(e["starter"])
                    if not standalone:
                        mode.select_option("example")
                        page.locator("[data-python-reset]").click()
                        expect(editor).to_have_value(original)
                    print(f"{slug} {n:02d}: starter fail / misconception fail / solution 5/5 / download / drafts PASS",flush=True)
                assert not errors,errors
                assert not external,external
                browser.close()
                print(f"{len(EXERCISES)} real Wasm coding exercises, {3*len(EXERCISES)} grading runs, zero external requests PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
