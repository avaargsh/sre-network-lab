"""Real browser controls and responsive visuals, without any GPU execution."""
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
                page.goto(origin+"/ai-infra-lesson-04.html")
                lab=page.locator('[data-core-ai="roofline"]');out=lab.locator("[data-ai-result]");s=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(out).to_contain_text("AI 341.333")
                expect(out).to_contain_text("计算受限")
                expect(lab.locator("svg")).to_be_visible()
                s.nth(0).fill("1");expect(out).to_contain_text("带宽受限")
                s.nth(0).fill("1024");s.nth(3).fill("4")
                expect(out).to_contain_text("AI 170.667")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                print("Roofline log chart / GEMV / dtype / reset PASS",flush=True)
                page.goto(origin+"/ai-infra-lesson-06.html")
                lab=page.locator('[data-core-ai="training-memory"]');out=lab.locator("[data-ai-result]");s=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(out).to_contain_text("持久账本 104.31 GiB")
                expect(out).to_contain_text("理论预算不足")
                lab.locator("input[type=checkbox]").uncheck();expect(out).to_contain_text("78.23 GiB")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                s.nth(1).fill("4");expect(out).to_contain_text("117.35 GiB")
                lab.locator("[data-ai-reset]").click()
                s.nth(0).fill("1");s.nth(2).fill("2");s.nth(3).fill("1");s.nth(4).fill("24")
                expect(out).to_contain_text("总预算 17.90 GiB")
                expect(out).to_contain_text("理论预算内")
                expect(lab.locator(".memory-parts dd")).to_have_count(7)
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                for n in (4,6):
                    page.goto(origin+f"/ai-infra-lesson-{n:02d}.html")
                    expect(page.locator("[data-python-run]")).to_have_count(1)
                    expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                    page.locator("[data-next-step]").click()
                    expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                    q=page.locator("[data-quiz]").first
                    q.locator('input[value="'+q.get_attribute("data-correct")+'"]').check()
                    q.locator("[data-check-quiz]").click()
                    expect(q.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                for n in (4,6):
                    mobile.goto(origin+f"/ai-infra-lesson-{n:02d}.html")
                    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("Memory ledger / capacity / master / FP32 gradients / quiz / reveal / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
