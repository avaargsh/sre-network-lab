"""Real Chromium smoke of static site, in an isolated local test browser."""
import functools
import http.server
import socketserver
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

DIST=Path(sys.argv[1]).resolve()
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    handler=functools.partial(Quiet,directory=str(DIST))
    with socketserver.TCPServer(("127.0.0.1",0),handler) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        origin=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(viewport={"width":1280,"height":900})
                errors=[]
                page.on("pageerror",lambda err:errors.append(str(err)))
                for n in range(1,19):
                    assert page.goto(f"{origin}/lesson-{n:02d}.html").ok
                    steps=page.locator("[data-derive-step]")
                    expect(steps.first).to_be_visible()
                    expect(steps.nth(1)).to_be_hidden()
                    next_=page.locator("[data-next-step]")
                    next_.click();expect(steps.nth(1)).to_be_visible()
                    page.locator("[data-reset-step]").click();expect(steps.nth(1)).to_be_hidden()
                    quiz=page.locator("[data-quiz]").first
                    quiz.locator("[data-check-quiz]").click()
                    expect(quiz.locator("[data-quiz-feedback]")).to_contain_text("请先选择")
                    quiz.locator('input[value="'+quiz.get_attribute("data-correct")+'"]').check()
                    quiz.locator("[data-check-quiz]").click()
                    expect(quiz.locator("[data-quiz-feedback]")).to_contain_text("回答正确")
                    assert page.locator("[data-concept-map]").count()==1
                    assert page.locator(".chart svg").count()>=1
                for n,kind,value,expected in [(1,"fare","5","14.00"),(8,"derivative","0.5","6.5000"),(10,"euler","2","等幅振荡"),(13,"bayes","10","67.86%"),(15,"descent","0.5","一步到最优"),(17,"poles","8","临界")]:
                    page.goto(f"{origin}/lesson-{n:02d}.html")
                    lab=page.locator(f'[data-math-lab="{kind}"]')
                    slider=lab.locator("[data-lab-input]")
                    slider.fill(value)
                    expect(lab.locator("[data-lab-result]")).to_contain_text(expected)
                    assert lab.locator("svg circle").count()>=1
                    lab.locator("[data-reset-lab]").click()
                    expect(slider).to_have_value(slider.get_attribute("value"))
                # Browser keyboard, mobile viewport, motion preference, local downloads.
                mobile=browser.new_page(viewport={"width":390,"height":844},reduced_motion="reduce")
                mobile.on("pageerror",lambda err:errors.append(str(err)))
                mobile.goto(f"{origin}/lesson-08.html")
                slider=mobile.locator("[data-lab-input]")
                slider.focus();before=slider.input_value();slider.press("ArrowRight")
                assert slider.input_value()!=before
                assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                assert mobile.request.get(f"{origin}/guides/lesson-08.md").ok
                assert mobile.request.get(f"{origin}/notebooks/08-derivatives.ipynb").ok
                # No JS: full derivation and native details remain readable.
                fallback=browser.new_page(java_script_enabled=False)
                fallback.goto(f"{origin}/lesson-08.html")
                expect(fallback.locator("[data-derive-step]").last).to_be_visible()
                fallback.locator("[data-quiz] details summary").first.click()
                expect(fallback.locator("[data-quiz] details p").first).to_be_visible()
                assert page.goto(f"{origin}/projects.html").ok
                assert page.goto(f"{origin}/learning-path.html").ok
                assert not errors,errors
                browser.close()
                print("18 pages; 6 parameter labs; quiz/reveal/mobile/keyboard/no-JS/browser checks PASS")
        finally:
            server.shutdown()
            thread.join(timeout=5)

if __name__=="__main__": main()
