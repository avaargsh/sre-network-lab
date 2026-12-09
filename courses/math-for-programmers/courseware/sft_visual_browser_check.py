"""Chromium checks for shifted supervision, mask, score and truncated examples."""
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
                page.goto(origin+"/post-training-lesson-01.html")
                lab=page.locator('[data-core-ai="sft"]');out=lab.locator("[data-ai-result]")
                s=lab.locator("input[type=range]");mask=lab.locator("input[type=checkbox]")
                initial=out.inner_text()
                expect(out).to_contain_text("有效标签 5 / 16")
                expect(out).to_contain_text("平均 CE 1.386")
                expect(lab.locator("tr[data-supervised=true]")).to_have_count(5)
                expect(out).to_contain_text("[3, 4, 92, 8, 92]")
                s.nth(2).fill("2");expect(out).to_contain_text("平均 CE 0.341")
                mask.uncheck();expect(out).to_contain_text("有效标签 13 / 16")
                mask.check();s.nth(1).fill("12")
                expect(out).to_contain_text("拒绝截断")
                expect(out).to_contain_text("loss 未定义")
                expect(lab.locator("tr[data-supervised]")).to_have_count(0)
                s.nth(0).fill("0");expect(out).to_contain_text("有效标签 3 / 12")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                expect(page.locator("[data-python-run]")).to_have_count(1)
                expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                page.locator("[data-next-step]").click()
                expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                quiz=page.locator("[data-quiz]").first
                quiz.locator('input[value="'+quiz.get_attribute("data-correct")+'"]').check()
                quiz.locator("[data-check-quiz]").click()
                expect(quiz.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/post-training-lesson-01.html")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("SFT shift / mask / CE / reject / reset / quiz / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
