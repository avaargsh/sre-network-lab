"""Chromium checks of allocation, atomic refusal and released block reuse."""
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
                page.goto(origin+"/ai-infra-lesson-13.html")
                lab=page.locator('[data-core-ai="paged"]');out=lab.locator("[data-ai-result]");s=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(out).to_contain_text("未接纳")
                expect(out).to_contain_text("尾部未用 15 token 槽")
                expect(lab.locator('[data-owner="a"]')).to_have_count(3)
                expect(lab.locator('[data-owner="b"]')).to_have_count(5)
                expect(lab.locator('[data-owner="c"]')).to_have_count(0)
                s.nth(6).fill("4")
                expect(lab.locator('[data-owner="free"]')).to_have_count(3)
                s.nth(6).fill("5")
                expect(lab.locator('[data-owner="c"]')).to_have_count(3)
                expect(lab.locator('[data-owner="c"]').first).to_contain_text("P0")
                expect(out).to_contain_text("已分配 8 / 8 块")
                s.nth(5).fill("32");s.nth(6).fill("1")
                expect(lab.locator('[data-owner="a"]')).to_have_count(5)
                expect(out).to_contain_text("10.000 MiB")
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
                mobile.goto(origin+"/ai-infra-lesson-13.html")
                mobile.locator('[data-core-ai="paged"] input[type=range]').first.fill("16")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("Paged KV refusal / mapping / release / reuse / reserve / reset / quiz / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
