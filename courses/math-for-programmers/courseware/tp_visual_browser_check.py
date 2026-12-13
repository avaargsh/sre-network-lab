"""Real Chromium checks for TP partition shapes, recombination and duplicate bias."""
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
                page.goto(origin+"/ai-infra-lesson-08.html")
                lab=page.locator('[data-core-ai="tp"]')
                out=lab.locator("[data-ai-result]")
                s=lab.locator("input[type=range]")
                mode=lab.locator("[data-tp-mode]")
                check=lab.locator("input[type=checkbox]")
                initial=out.inner_text()
                expect(out).to_contain_text("列切分 / concat；局部结果 2×2 和 2×2；归并 2×4")
                expect(out).to_contain_text("最大差 0")
                s.fill("1");expect(out).to_contain_text("局部结果 2×1 和 2×3")
                s.fill("3");expect(out).to_contain_text("局部结果 2×3 和 2×1")
                mode.select_option("row")
                expect(out).to_contain_text("行切分 / sum；局部结果 2×4 和 2×4")
                expect(out).to_contain_text("最大差 0")
                final=lab.get_by_role("table",name="最终输出（bias 只加一次）",exact=True)
                duplicate=lab.get_by_role("table",name="反例：每个部分和都加入完整 bias",exact=True)
                expect(final.locator("td").first).to_have_text("31.000")
                expect(duplicate.locator("td").first).to_have_text("32.000")
                check.uncheck()
                expect(final.locator("td").first).to_have_text("30.000")
                expect(duplicate.locator("td").first).to_have_text("30.000")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                expect(mode).to_have_value("column");expect(check).to_be_checked()
                expect(page.locator("[data-python-run]")).to_have_count(1)
                expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                page.locator("[data-next-step]").click()
                expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                q=page.locator("[data-quiz]").first
                q.locator('input[value="'+q.get_attribute("data-correct")+'"]').check()
                q.locator("[data-check-quiz]").click()
                expect(q.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/ai-infra-lesson-08.html")
                mobile.locator("[data-tp-mode]").select_option("row")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("TP matrix shapes, row/column recombination, bias counterexample, reset, quiz, mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
