"""Exercise DPO and PPO controls in real Chromium; no model training."""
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
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        origin=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(viewport={"width":1280,"height":900})
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(origin+"/post-training-lesson-06.html")
                lab=page.locator('[data-core-ai="dpo"]');out=lab.locator("[data-ai-result]")
                sliders=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(out).to_contain_text("DPO loss 0.693")
                sliders.nth(0).fill("2");expect(out).to_contain_text("margin 4.000")
                expect(out).to_contain_text("DPO loss 0.184")
                sliders.nth(1).fill("0");expect(out).to_contain_text("DPO loss 0.693")
                sliders.nth(0).fill("-2");expect(out).to_contain_text("margin -4.000")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                expect(page.locator("[data-python-run]")).to_have_count(1)
                expect(page.locator("[data-python-mode]")).to_have_value("practice")
                expect(page.locator("[data-python-mode] option")).to_have_count(1)
                expect(page.locator("#practice")).to_contain_text("本地真实 PyTorch CPU")
                print("DPO logits / frozen reference / beta=0 / reset PASS",flush=True)
                page.goto(origin+"/post-training-lesson-08.html")
                lab=page.locator('[data-core-ai="ppo"]');out=lab.locator("[data-ai-result]")
                sliders=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(out).to_contain_text("代理目标 2.400")
                expect(out).to_contain_text("GAE [0.592, 0.600]")
                expect(lab.locator("svg")).to_be_visible()
                sliders.nth(0).fill("0.5");sliders.nth(1).fill("-2")
                expect(out).to_contain_text("代理目标 -1.600")
                sliders.nth(0).fill("1.5");expect(out).to_contain_text("代理目标 -3.000")
                sliders.nth(4).fill("0");expect(out).to_contain_text("GAE [0.160, 0.600]")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                expect(page.locator("[data-python-run]")).to_have_count(1)
                for n in (6,8):
                    page.goto(origin+f"/post-training-lesson-{n:02d}.html")
                    expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                    page.locator("[data-next-step]").click()
                    expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                    quiz=page.locator("[data-quiz]").first
                    quiz.locator('input[value="'+quiz.get_attribute("data-correct")+'"]').check()
                    quiz.locator("[data-check-quiz]").click()
                    expect(quiz.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                for n in (6,8):
                    mobile.goto(origin+f"/post-training-lesson-{n:02d}.html")
                    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("PPO signed clip / GAE / runtime boundary / reveal / quiz / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
