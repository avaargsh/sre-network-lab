"""Real browser checks of numerical controls, progressive reveal and quizzes."""
import functools
import http.server
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

DIST=Path(sys.argv[1]).resolve()
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(DIST))) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        origin=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(viewport={"width":1280,"height":900})
                errors=[]
                page.on("pageerror",lambda err:errors.append(str(err)))
                for path,kind in [("deep-learning-lesson-13.html","attention"),("deep-learning-lesson-14.html","transformer"),("post-training-lesson-09.html","grpo")]:
                    page.goto(origin+"/"+path)
                    lab=page.locator(f'[data-core-ai="{kind}"]')
                    steps=page.locator("[data-derive-step]")
                    expect(steps.nth(1)).to_be_hidden()
                    page.locator("[data-next-step]").click()
                    expect(steps.nth(1)).to_be_visible()
                    quiz=page.locator("[data-quiz]").first
                    quiz.locator('input[value="'+quiz.get_attribute("data-correct")+'"]').check()
                    quiz.locator("[data-check-quiz]").click()
                    expect(quiz.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                    initial=lab.locator("[data-ai-result]").inner_text()
                    ranges=lab.locator("input[type=range]")
                    if kind=="attention":
                        expect(lab.locator("table")).to_have_count(3)
                        ranges.first.fill("10")
                        expect(lab.locator("[data-ai-result]")).not_to_have_text(initial)
                        lab.locator("input[type=checkbox]").uncheck()
                        assert float(lab.locator("table").nth(1).locator("tr").nth(1).locator("td").nth(2).inner_text())>0
                    elif kind=="transformer":
                        lab.locator("select").select_option("8")
                        expect(lab.locator("figcaption")).to_contain_text("最终")
                        ranges.first.fill("0")
                        zero=lab.locator("table").inner_text()
                        lab.locator("select").select_option("5")
                        assert lab.locator("table").inner_text()==zero
                    else:
                        for i in range(4): ranges.nth(i).fill("0.5")
                        expect(lab.locator("[data-ai-result]")).to_contain_text("组内无相对奖励信号")
                        assert all(float(v)==0 for v in lab.locator("table").nth(1).locator("td").all_inner_texts())
                    lab.locator("[data-ai-reset]").click()
                    expect(lab.locator("[data-ai-result]")).to_have_text(initial)
                    print(kind,"interaction / reset / derivation / quiz PASS",flush=True)
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/deep-learning-lesson-13.html")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                fallback=browser.new_page(java_script_enabled=False)
                fallback.goto(origin+"/post-training-lesson-09.html")
                expect(fallback.locator("[data-derive-step]").last).to_be_visible()
                assert not errors,errors
                browser.close()
                print("Three core AI labs + mobile + no-JS fallback PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__": main()
