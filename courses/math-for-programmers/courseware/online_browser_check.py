"""Real Chromium + real self-hosted Pyodide; no CDN in student runtime."""
import functools
import http.server
import socketserver
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

DIST=Path(sys.argv[1]).resolve()
class Assets(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def end_headers(self):
        if self.path.startswith("/python-runtime/") or self.path=="/python-worker.js":
            self.send_header("Access-Control-Allow-Origin","*")
        super().end_headers()

def main():
    assert (DIST/"python-runtime/pyodide.asm.wasm").is_file()
    handler=functools.partial(Assets,directory=str(DIST))
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),handler) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        origin=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(accept_downloads=True,viewport={"width":1280,"height":900})
                errors=[];external=[];diagnostics=[]
                page.on("console",lambda msg: diagnostics.append(msg.text) if msg.type=="error" else None)
                page.on("requestfailed",lambda req: diagnostics.append(f"{req.url}: {req.failure}"))
                page.on("pageerror",lambda err:errors.append(str(err)))
                page.on("request",lambda req:external.append(req.url) if not req.url.startswith((origin+"/","blob:","data:")) else None)
                for n in range(1,19):
                    page.goto(f"{origin}/lesson-{n:02d}.html")
                    run=page.locator("[data-python-run]")
                    output=page.locator("[data-python-output]")
                    run.click()
                    expect(run).to_be_enabled(timeout=110000)
                    assert page.locator("[data-python-status]").inner_text()=="执行完成。",f"lesson {n}: {page.locator('[data-python-status]').inner_text()} | {output.inner_text()} | {diagnostics[-15:]}"
                    expect(output).to_contain_text(f"MATH-STUDIO-{n:02d} PASS")
                    if n in (1,3,5,8,9,10,13,15,16,17,18):
                        expect(page.locator("[data-python-plots] svg polyline")).to_have_count(1)
                    print(f"real browser Python lesson {n:02d} PASS",flush=True)
                page.goto(f"{origin}/lesson-01.html")
                editor=page.locator("[data-python-editor]");run=page.locator("[data-python-run]")
                status=page.locator("[data-python-status]");output=page.locator("[data-python-output]")
                editor.fill("print(2+3)\nshow_plot([0,1,2],[0,1,4],'editable')")
                run.click();expect(status).to_have_text("执行完成。",timeout=110000)
                expect(output).to_contain_text("5")
                original=page.locator("[data-python-plots] polyline").get_attribute("points")
                editor.fill("print(2+4)\nshow_plot([0,1,2],[0,2,4],'editable')")
                run.click();expect(status).to_have_text("执行完成。",timeout=110000)
                expect(output).to_contain_text("6")
                assert page.locator("[data-python-plots] polyline").get_attribute("points")!=original
                editor.fill("raise ValueError('teaching error')")
                run.click();expect(status).to_contain_text("执行失败",timeout=110000)
                expect(output).to_contain_text("teaching error")
                editor.fill("while True: pass")
                run.click();expect(status).to_have_text("Python 正在执行…",timeout=90000)
                page.locator("[data-python-stop]").click();expect(status).to_contain_text("已停止")
                editor.fill("print('recovered')")
                run.click();expect(status).to_have_text("执行完成。",timeout=110000)
                expect(output).to_contain_text("recovered")
                with page.expect_download() as download:
                    page.locator("[data-python-download]").click()
                assert download.value.suggested_filename=="lesson-01.py"
                assert "recovered" in Path(download.value.path()).read_text()
                page.locator("[data-python-reset]").click()
                assert "MATH-STUDIO-01 PASS" in editor.input_value()
                page.goto(f"{origin}/index.html")
                assert page.request.get(f"{origin}/math-studio-local.zip").ok
                assert not errors,errors
                assert not external,external
                browser.close()
                print("18 real Wasm Python runs, 11 plots, edit/error/stop/recovery/download, zero external runtime requests PASS")
        finally:
            server.shutdown();thread.join(timeout=5)
if __name__=="__main__": main()
