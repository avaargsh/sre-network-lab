"""Real Chromium: all 24 interactive replay paths, progress and portable download."""
import functools
import http.server
import json
import os
from pathlib import Path
import sys
import threading
from playwright.sync_api import sync_playwright, expect

def main(dist):
    dist=Path(dist).resolve()
    manifest=json.loads((dist/"agent-engineering-manifest.json").read_text(encoding="utf-8"))
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(dist))) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        origin=f"http://127.0.0.1:{server.server_port}"
        try:
            with sync_playwright() as playwright:
                executable=os.environ.get("CHROMIUM_EXECUTABLE")
                browser=playwright.chromium.launch(**({"executable_path":executable} if executable else {}))
                page=browser.new_page(viewport={"width":1280,"height":900},accept_downloads=True)
                errors=[];external=[];failed=[]
                def monitor(p):
                    p.on("pageerror",lambda err:errors.append(str(err)))
                    p.on("request",lambda req:external.append(req.url) if not req.url.startswith((origin+"/","blob:","data:")) else None)
                    p.on("requestfailed",lambda req:failed.append((req.url,req.failure)) if req.failure!="net::ERR_ABORTED" else None)
                monitor(page)
                page.goto(origin+"/learning-path.html")
                page.get_by_role("link",name="进入 Agent 工程课程 →").click()
                expect(page.locator("h1")).to_have_text(manifest["title"])
                expect(page.locator("#progress-text")).to_have_text("0 / 12 已完成")
                with page.expect_download() as download:
                    page.get_by_role("link",name="完整源码包 ↓").click()
                assert download.value.suggested_filename==manifest["bundle"]
                for row in manifest["lessons"]:
                    page.goto(origin+"/"+row["page"])
                    expect(page.locator("h1")).to_have_text(row["title"])
                    expect(page.locator("[data-python-editor]")).to_have_count(0)
                    panel=page.locator("[data-agent-flow]")
                    data=json.loads(panel.get_attribute("data-agent-flow"))
                    stage=panel.locator("[data-agent-stage]")
                    prediction=panel.locator("[data-agent-prediction]")
                    next_=panel.locator("[data-agent-next]")
                    prev=panel.locator("[data-agent-prev]")
                    reset=panel.locator("[data-agent-reset]")
                    status=panel.locator("[data-agent-status]")
                    evidence=panel.locator("[data-agent-evidence]")
                    for kind in ("incident","recovery"):
                        stage.select_option(kind)
                        expect(next_).to_be_disabled()
                        expect(evidence).to_be_hidden()
                        expect(panel.locator("[data-agent-condition]")).to_have_text(data["flow"][kind]["condition"])
                        # A deliberately wrong prediction is useful feedback, not a pass.
                        picked=kind if kind=="incident" else "incident"
                        prediction.select_option(picked)
                        for i,label in enumerate(data["flow"][kind]["steps"]):
                            next_.click()
                            expect(panel.locator('[aria-current="step"]')).to_have_text(label)
                            if i<len(data["flow"][kind]["steps"])-1:
                                expect(evidence).to_be_hidden()
                        expect(next_).to_be_disabled()
                        expect(evidence).to_be_visible()
                        assert json.loads(evidence.inner_text())==data["observations"][kind]
                        expect(status).to_contain_text("预测一致。" if picked==kind else "预测不一致")
                        prev.click()
                        expect(evidence).to_be_hidden()
                        next_.click()
                        expect(evidence).to_be_visible()
                        reset.click()
                        expect(prediction).to_have_value("")
                        expect(evidence).to_be_hidden()
                        expect(next_).to_be_disabled()
                    print(f"Agent lesson {row['number']:02d}: two replay paths, feedback, reset PASS",flush=True)
                page.goto(origin+"/"+manifest["lessons"][0]["page"])
                page.locator("#complete").click()
                expect(page.locator("#complete")).to_have_attribute("aria-pressed","true")
                page.reload()
                expect(page.locator("#complete")).to_have_attribute("aria-pressed","true")
                page.goto(origin+"/lesson-01.html")
                expect(page.locator("#complete")).to_have_attribute("aria-pressed","false")
                page.goto(origin+"/"+manifest["page"])
                expect(page.locator("#progress-text")).to_have_text("1 / 12 已完成")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                monitor(mobile)
                mobile.goto(origin+"/"+manifest["page"])
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),"mobile catalog overflow"
                mobile.goto(origin+"/"+manifest["lessons"][0]["page"])
                mobile.locator("[data-agent-prediction]").select_option("recovery")
                mobile.locator("[data-agent-next]").click()
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),"mobile lesson overflow"
                # Optional screenshot for human visual inspection, not committed.
                screenshot=os.environ.get("AGENT_SCREENSHOT")
                if screenshot:
                    page.goto(origin+"/"+manifest["page"])
                    page.screenshot(path=screenshot)
                    mobile.locator("#flow").screenshot(path=str(Path(screenshot).with_name("agent-mobile-flow.png")))
                assert not errors,errors
                assert not external,external
                assert not failed,failed
                browser.close()
                print("24 browser replay paths; download, namespaced progress, mobile, zero external requests PASS")
        finally:
            server.shutdown()
            thread.join(timeout=5)

if __name__=="__main__":
    main(sys.argv[1])
