"""Real browser acceptance for longest-prefix, branching and scoped display."""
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
                page.goto(origin+"/ai-infra-lesson-14.html")
                lab=page.locator('[data-core-ai="prefix"]');out=lab.locator("[data-ai-result]")
                s=lab.locator("input[type=range]");query=lab.locator("[data-ai-stage]");branch=lab.locator("input[type=checkbox]")
                initial=out.inner_text()
                expect(out).to_contain_text("最长前缀命中 3 / 4")
                expect(out).to_contain_text("75.0%")
                expect(lab.locator('[data-prefix-match="true"]')).to_have_count(3)
                expect(lab.locator("[data-prefix-match]")).to_have_count(5)
                query.select_option("1")
                branch.uncheck();expect(out).to_contain_text("最长前缀命中 2 / 4")
                branch.check();expect(out).to_contain_text("最长前缀命中 3 / 4")
                query.select_option("2");expect(out).to_contain_text("100.0%")
                for i in range(3):
                    s.nth(i).fill("1")
                    expect(out).to_contain_text("最长前缀命中 0 / 4")
                    expect(lab.locator("[data-prefix-match]")).to_have_count(0)
                    s.nth(i).fill("0");expect(out).to_contain_text("100.0%")
                query.select_option("3");expect(out).to_contain_text("最长前缀命中 0 / 4")
                expect(lab.locator("[data-prefix-match]")).to_have_count(5)
                query.select_option("4");expect(out).to_contain_text("最长前缀命中 2 / 2")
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
                mobile.goto(origin+"/ai-infra-lesson-14.html")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("Prefix trie / branch / scope / longest match / reset / quiz / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
