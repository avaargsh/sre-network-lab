"""Execute each additional standard-library lesson in real Chromium/Wasm."""
import functools
import http.server
import json
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from exercises import get_exercise

DIST=Path(sys.argv[1]).resolve()
class Assets(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def end_headers(self):
        if self.path.startswith("/python-runtime/") or self.path=="/python-worker.js":
            self.send_header("Access-Control-Allow-Origin","*")
        super().end_headers()

def main():
    manifest=json.loads((DIST/"course-manifest.json").read_text())
    assert manifest["lessons"]==88 and manifest["browser_lessons"]==77
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Assets,directory=str(DIST))) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        origin=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(viewport={"width":1280,"height":900},accept_downloads=True)
                errors=[];external=[];diagnostics=[]
                page.on("pageerror",lambda err:errors.append(str(err)))
                page.on("console",lambda msg:diagnostics.append(msg.text) if msg.type=="error" else None)
                page.on("requestfailed",lambda req:diagnostics.append(f"{req.url}: {req.failure}"))
                page.on("request",lambda req:external.append(req.url) if not req.url.startswith((origin+"/","blob:","data:")) else None)
                page.goto(origin+"/learning-path.html")
                expect(page.locator("h1")).to_have_text("从数学到 AI 工程")
                browser_runs=0;local=0
                for module in manifest["modules"]:
                    if module["id"]=="math-for-programmers": continue
                    page.goto(origin+"/"+module["page"])
                    expect(page.locator("#progress-text")).to_have_text(f'0 / {len(module["lessons"])} 已完成')
                    for row in module["lessons"]:
                        page.goto(origin+"/"+row["page"])
                        expect(page.locator("h1")).to_have_text(row["title"])
                        assert page.request.get(origin+"/"+row["download"]).ok
                        if row["runtime"]=="local":
                            exercise=get_exercise(module["id"],row["number"])
                            expect(page.locator("[data-python-run]")).to_have_count(1 if exercise else 0)
                            if exercise:
                                expect(page.locator("[data-python-mode]")).to_have_value("practice")
                                expect(page.locator("[data-python-editor]")).to_have_value(exercise["starter"])
                            expect(page.locator("#practice")).to_contain_text("本地真实 PyTorch CPU")
                            local+=1
                            continue
                        run=page.locator("[data-python-run]")
                        run.click()
                        expect(run).to_be_enabled(timeout=110000)
                        status=page.locator("[data-python-status]").inner_text()
                        output=page.locator("[data-python-output]").inner_text()
                        assert status=="执行完成。",f'{row["page"]}: {status} | {output} | {diagnostics[-10:]}'
                        assert output.strip(),row["page"]
                        browser_runs+=1
                        print(f'{module["id"]} lesson {row["number"]:02d} Wasm PASS',flush=True)
                assert (browser_runs,local)==(59,11)
                # Same lesson number must not share progress between modules or math.
                first=manifest["modules"][1]
                second=manifest["modules"][2]
                page.goto(origin+"/"+first["lessons"][0]["page"])
                page.locator("#complete").click()
                expect(page.locator("#complete")).to_have_attribute("aria-pressed","true")
                page.goto(origin+"/"+second["lessons"][0]["page"])
                expect(page.locator("#complete")).to_have_attribute("aria-pressed","false")
                page.goto(origin+"/lesson-01.html")
                expect(page.locator("#complete")).to_have_attribute("aria-pressed","false")
                page.goto(origin+"/"+first["page"])
                expect(page.locator("#progress-text")).to_have_text("1 / 11 已完成")
                page.goto(origin+"/"+first["lessons"][0]["page"])
                expect(page.locator("#complete")).to_have_attribute("aria-pressed","true")
                with page.expect_download() as download:
                    page.locator("[data-python-download]").click()
                assert download.value.suggested_filename=="ai-foundations-lesson-01.py"
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/"+second["lessons"][0]["page"])
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                assert not external,external
                browser.close()
                print("59 additional browser Python runs; 11 explicit local lessons; namespaced progress/download; mobile; zero external requests PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__": main()
