"""Real Chromium tests of grouped INT4, byte accounting and edge conditions."""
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
                page.goto(origin+"/post-training-lesson-04.html")
                lab=page.locator('[data-core-ai="qlora"]');out=lab.locator("[data-ai-result]")
                s=lab.locator("input[type=range]");zero=lab.locator("input[type=checkbox]")
                initial=out.inner_text()
                expect(out).to_contain_text("原始 28 B；packed 4 B；scale 4 B；合计 8 B")
                expect(lab.get_by_text("packed hex:",exact=False)).to_have_count(1)
                s.nth(0).fill("1")
                expect(out).to_contain_text("packed 7 B；scale 28 B；合计 35 B")
                expect(lab.get_by_text("packed hex:",exact=False)).to_have_count(7)
                s.nth(0).fill("7");s.nth(1).fill("5")
                expect(out).to_contain_text("最大误差 0.300")
                zero.check();expect(out).to_contain_text("最大误差 0")
                expect(lab.get_by_text("packed hex: 77 77 77 77",exact=False)).to_have_count(1)
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                expect(zero).not_to_be_checked()
                expect(page.locator("[data-python-run]")).to_have_count(1)
                expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                page.locator("[data-next-step]").click()
                expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                q=page.locator("[data-quiz]").first
                q.locator('input[value="'+q.get_attribute("data-correct")+'"]').check()
                q.locator("[data-check-quiz]").click()
                expect(q.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/post-training-lesson-04.html")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("QLoRA teaching INT4 / metadata / outlier / zero / reset / quiz / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
