"""Run BPE and RoPE controls in a real browser."""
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
                errors=[];page.on("pageerror",lambda err:errors.append(str(err)))
                page.goto(origin+"/llm-studio-lesson-02.html")
                lab=page.locator('[data-core-ai="bpe"]')
                out=lab.locator("[data-ai-result]")
                slider=lab.locator("input[type=range]")
                sample=lab.locator("[data-bpe-sample]")
                initial=out.inner_text()
                expect(lab.locator("table")).to_have_count(1)
                slider.fill("0")
                expect(out).to_contain_text("编码 token 9")
                expect(lab.locator(".bpe-tokens span")).to_have_count(9)
                slider.fill("8")
                expect(out).to_have_text(initial)
                sample.select_option(label="低🧠")
                expect(out).to_contain_text("解码：低🧠")
                sample.select_option(value="")
                expect(lab.locator(".bpe-tokens span")).to_have_count(0)
                expect(out).to_contain_text("编码 token 0")
                lab.locator("[data-ai-reset]").click()
                expect(out).to_have_text(initial)
                print("BPE merge slider, UTF-8 and empty roundtrip, reset PASS",flush=True)
                page.goto(origin+"/llm-studio-lesson-05.html")
                lab=page.locator('[data-core-ai="rope"]')
                out=lab.locator("[data-ai-result]")
                sliders=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(lab.locator("svg")).to_be_visible()
                sliders.nth(0).fill("100");sliders.nth(1).fill("105")
                expect(out).to_have_text(initial)
                sliders.nth(0).fill("5");sliders.nth(1).fill("0")
                expect(out).to_contain_text("位差 n−m=-5")
                assert out.inner_text()!=initial
                lab.locator("[data-ai-reset]").click()
                expect(out).to_have_text(initial)
                for n in (2,5):
                    page.goto(origin+f"/llm-studio-lesson-{n:02d}.html")
                    expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                    page.locator("[data-next-step]").click()
                    expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                    q=page.locator("[data-quiz]").first
                    q.locator('input[value="'+q.get_attribute("data-correct")+'"]').check()
                    q.locator("[data-check-quiz]").click()
                    expect(q.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                for n in (2,5):
                    mobile.goto(origin+f"/llm-studio-lesson-{n:02d}.html")
                    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("RoPE relative-position, vector drawing, quiz/reveal/mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__": main()
