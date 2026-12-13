"""Chromium acceptance of timeline cells, parameter changes and responsive layout."""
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
                page.goto(origin+"/llm-studio-lesson-12.html")
                lab=page.locator('[data-core-ai="batching"]');out=lab.locator("[data-ai-result]");s=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(out).to_contain_text("静态 12 ticks；连续 9 ticks")
                expect(out).to_contain_text("TTFT 10 → 3")
                expect(lab.locator(".batch-timeline")).to_have_count(2)
                expect(lab.locator(".batch-timeline").nth(1).locator("td[data-state=prefill]")).to_have_count(7)
                expect(lab.locator(".batch-timeline").nth(1).locator("td[data-state=decode]")).to_have_count(9)
                expect(lab.locator(".batch-metrics").nth(1).get_by_text("未定义",exact=True)).to_have_count(2)
                s.nth(0).fill("1");expect(out).to_contain_text("静态 16 ticks；连续 16 ticks")
                s.nth(0).fill("4");expect(out).to_contain_text("连续 9 ticks")
                s.nth(2).fill("10");expect(out).not_to_have_text(initial)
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
                mobile.goto(origin+"/llm-studio-lesson-12.html")
                m=mobile.locator('[data-core-ai="batching"] input[type=range]')
                m.nth(0).fill("1");m.nth(1).fill("8");m.nth(2).fill("10")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("Continuous batching timeline / metrics / controls / quiz / reveal / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
