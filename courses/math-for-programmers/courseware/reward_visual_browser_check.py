"""Chromium verification of reward shift, ties and held-out length reversal."""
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
                page.goto(origin+"/post-training-lesson-05.html")
                lab=page.locator('[data-core-ai="reward"]');out=lab.locator("[data-ai-result]")
                s=lab.locator("input[type=range]")
                initial=out.inner_text()
                expect(out).to_contain_text("训练排序 4/4；留出排序 2/2")
                expect(out).to_contain_text("留出 NLL 0.127")
                held=lab.get_by_role("table",name="独立留出偏好对")
                first=held.locator("tbody tr").first
                expect(first.locator("td").nth(2)).to_have_text("2")
                s.nth(2).fill("5")
                expect(out).to_have_text(initial)
                expect(first.locator("td").nth(2)).to_have_text("7")
                s.nth(1).fill("1")
                expect(out).to_contain_text("留出排序 1/2")
                expect(held.locator("tr[data-order=wrong]")).to_have_count(1)
                expect(first.locator("td").nth(4)).to_have_text("8")
                s.nth(1).fill("-1");expect(first.locator("td").nth(4)).to_have_text("-4")
                s.nth(0).fill("0");s.nth(1).fill("0")
                expect(out).to_contain_text("留出排序 0/2；留出平局 2")
                lab.locator("[data-ai-reset]").click();expect(out).to_have_text(initial)
                expect(page.locator("[data-python-run]")).to_have_count(1)
                expect(page.locator("[data-python-mode]")).to_have_value("practice")
                expect(page.locator("[data-python-mode] option")).to_have_count(1)
                expect(page.locator("#practice")).to_contain_text("本地真实 PyTorch CPU")
                expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                page.locator("[data-next-step]").click()
                expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                q=page.locator("[data-quiz]").first
                q.locator('input[value="'+q.get_attribute("data-correct")+'"]').check()
                q.locator("[data-check-quiz]").click()
                expect(q.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/post-training-lesson-05.html")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("Reward shift / held-out reversal / ties / reset / quiz / mobile PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
