"""Real browser interactions for the two mathematical models, not Torch training."""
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
                page.goto(origin+"/llm-studio-lesson-10.html")
                lab=page.locator('[data-core-ai="kv-cache"]');out=lab.locator("[data-ai-result]")
                sliders=lab.locator("input[type=range]")
                expect(out).to_contain_text("7168 B")
                expect(out).to_contain_text("可见元素 18")
                expect(lab.locator("table").first.locator("td")).to_have_count(21)
                sliders.nth(1).fill("1");expect(out).to_contain_text("可见元素 7")
                lab.locator("[data-kv-heads]").select_option("2")
                lab.locator("[data-kv-bytes]").select_option("2");expect(out).to_contain_text("1792 B")
                sliders.nth(0).fill("1");expect(out).to_contain_text("当前分数矩阵 1×1")
                lab.locator("[data-ai-reset]").click();expect(out).to_contain_text("7168 B");expect(out).to_contain_text("可见元素 18")
                print("KV payload / mask / clamp / reset PASS",flush=True)
                page.goto(origin+"/post-training-lesson-03.html")
                lab=page.locator('[data-core-ai="lora"]');out=lab.locator("[data-ai-result]")
                sliders=lab.locator("input[type=range]")
                expect(out).to_contain_text("44 / 120")
                expect(out).to_contain_text("前向最大差 0")
                sliders.nth(0).fill("1");expect(out).to_contain_text("22 / 120")
                sliders.nth(2).fill("0")
                assert lab.locator("table").nth(3).locator("td").all_inner_texts()==["1.000","0","0","1.000"]
                lab.locator("[data-ai-reset]").click();expect(out).to_contain_text("44 / 120")
                for route in ("llm-studio-lesson-10.html","post-training-lesson-03.html"):
                    page.goto(origin+"/"+route)
                    expect(page.locator("[data-python-run]")).to_have_count(1)
                    expect(page.locator("[data-python-mode]")).to_have_value("practice")
                    expect(page.locator("[data-python-mode] option")).to_have_count(1)
                    expect(page.locator("#practice")).to_contain_text("本地真实 PyTorch CPU")
                    expect(page.locator("[data-derive-step]").nth(1)).to_be_hidden()
                    page.locator("[data-next-step]").click()
                    expect(page.locator("[data-derive-step]").nth(1)).to_be_visible()
                mobile=browser.new_page(viewport={"width":390,"height":844})
                mobile.goto(origin+"/llm-studio-lesson-10.html")
                lab=mobile.locator('[data-core-ai="kv-cache"]')
                lab.locator("input[type=range]").nth(0).fill("32")
                lab.locator("input[type=range]").nth(1).fill("32")
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                assert not errors,errors
                browser.close()
                print("LoRA matrix / rank / zero-init / reveal / mobile / local Torch boundary PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__":main()
