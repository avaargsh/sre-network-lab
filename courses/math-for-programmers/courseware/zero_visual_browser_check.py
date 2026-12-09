"""Real Chromium checks of sharded memory accounting and controls."""
import functools
import http.server
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
DIST=Path(sys.argv[1]).resolve()
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def main():
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(DIST))) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        origin=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(viewport={"width":1280,"height":900})
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(origin+"/ai-infra-lesson-10.html")
                lab=page.locator('[data-core-ai="zero"]');out=lab.locator("[data-ai-result]");s=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(out).to_contain_text("持久 GB [128.000, 44.000, 30.000, 16.000]")
                expect(out).to_contain_text("22.000 GB；理论预算内")
                expect(lab.locator(".memory-track")).to_have_count(4)
                s.nth(1).fill("2")
                expect(out).to_contain_text("持久 GB [128.000, 56.000, 44.000, 32.000]")
                expect(out).to_contain_text("理论预算不足")
                s.nth(1).fill("3");s.nth(2).fill("3")
                expect(out).to_contain_text("26.000 GB；理论预算不足")
                s.nth(0).fill("1")
                expect(s.nth(2)).to_have_value("1")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                s.nth(1).fill("0")
                expect(out).to_contain_text("持久 GB [128.000, 128.000, 128.000, 128.000]")
                expect(out).to_contain_text("132.000 GB")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                expect(page.locator("[data-python-run]")).to_have_count(1)
                expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                page.locator("[data-next-step]").click()
                expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                q=page.locator("[data-quiz]").first
                q.locator('input[value="'+q.get_attribute("data-correct")+'"]').check()
                q.locator("[data-check-quiz]").click()
                expect(q.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/ai-infra-lesson-10.html")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("ZeRO sharding / temporary gather / rank=1 / clamp / reset / quiz / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
