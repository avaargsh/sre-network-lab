"""Real Chromium checks of integrated teaching timeline and KV capacity."""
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
                page.goto(origin+"/ai-infra-lesson-18.html")
                lab=page.locator('[data-core-ai="serving"]');out=lab.locator("[data-ai-result]")
                s=lab.locator("input[type=range]");cache=lab.locator("input[type=checkbox]");scope=lab.locator("[data-ai-stage]")
                initial=out.inner_text()
                expect(out).to_contain_text("总时长 18 ticks；峰值 5/5 块")
                expect(out).to_contain_text("12 / 26 tokens")
                s.nth(2).fill("1")
                expect(lab.locator('[data-owner="shared"]')).to_have_count(1)
                expect(lab.locator('[data-owner="private"]')).to_have_count(3)
                cache.uncheck();expect(out).to_contain_text("总时长 22 ticks")
                expect(lab.locator('[data-owner="shared"]')).to_have_count(0)
                cache.check();scope.select_option("1");expect(out).to_contain_text("16 / 26 tokens")
                scope.select_option("0");s.nth(0).fill("2")
                expect(out).to_contain_text("完成 2 / 4")
                expect(lab.get_by_role("table",name="各请求最终指标").get_by_text("拒绝",exact=True)).to_have_count(2)
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                expect(s.nth(2)).to_have_value("18")
                expect(page.locator("[data-python-run]")).to_have_count(1)
                expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                page.locator("[data-next-step]").click()
                expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                quiz=page.locator("[data-quiz]").first
                quiz.locator('input[value="'+quiz.get_attribute("data-correct")+'"]').check()
                quiz.locator("[data-check-quiz]").click()
                expect(quiz.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/ai-infra-lesson-18.html")
                ml=mobile.locator('[data-core-ai="serving"] input[type=range]')
                ml.nth(0).fill("12");ml.nth(1).fill("1")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("Serving capacity / prefix / rejection / timeline / reset / quiz / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
