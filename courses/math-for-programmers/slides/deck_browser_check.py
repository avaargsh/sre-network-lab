"""Verify every additional lecture hash route in real Chromium."""
import functools
import http.server
import json
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

DIST=Path(sys.argv[1]).resolve()

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    catalog=json.loads((DIST/"course-manifest.json").read_text())
    decks=json.loads((DIST/"deck-manifest.json").read_text())
    assert len(decks)==5
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(DIST))) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        origin=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(viewport={"width":1440,"height":900})
                errors=[];missing=[]
                page.on("pageerror",lambda err:errors.append(str(err)))
                page.on("response",lambda res:missing.append(res.url) if res.url.startswith(origin+"/decks/") and res.status>=400 else None)
                lessons=0;derived=0
                for module in catalog["modules"]:
                    slug=module["id"]
                    if slug not in decks: continue
                    entry=decks[slug]
                    assert page.goto(origin+"/"+module["page"]).ok
                    page.locator(f'a[href="{entry["entry"]}"]').click()
                    expect(page.get_by_role("heading",name="课程地图",exact=False).first).to_be_visible(timeout=20000)
                    for row in module["lessons"]:
                        n=row["number"]
                        heading=entry["headings"][str(n)]
                        url=f"{origin}/decks/{slug}/#/lesson-{n:02d}"
                        response=page.goto(url)
                        # Hash-only navigation does not issue an HTTP request.
                        if response is not None:
                            assert response.ok
                        expect(page).to_have_url(url)
                        expect(page.get_by_role("heading",name=heading,exact=True).first).to_be_visible(timeout=20000)
                        lessons+=1
                        print(f"{slug} lesson {n:02d} lecture route PASS",flush=True)
                    for num,count in entry.get("derivations",{}).items():
                        tag=f"{int(num):02d}"
                        row=next(r for r in module["lessons"] if r["number"]==int(num))
                        page.goto(origin+"/"+row["page"])
                        page.locator(f'a[href="decks/{slug}/#/derive-{tag}"]').click()
                        block=page.locator(f'[data-core-ai-derivation="{tag}"]')
                        expect(block).to_be_visible(timeout=20000)
                        expect(block.locator("li")).to_have_count(count)
                        expect(block.locator(".slidev-vclick-hidden")).to_have_count(count)
                        for i in range(count):
                            page.keyboard.press("ArrowRight")
                            expect(block.locator(".slidev-vclick-hidden")).to_have_count(count-i-1)
                        # Check the actual lesson slide viewport, not just the existence of text.
                        assert block.evaluate("e => e.getBoundingClientRect().bottom <= e.closest('.slidev-layout').getBoundingClientRect().bottom+1")
                        page.get_by_role("link",name="手算与检测 →",exact=True).first.click()
                        worked=page.locator(f'[data-core-ai-worked="{tag}"]')
                        expect(worked).to_be_visible(timeout=20000)
                        answer=worked.locator("[data-core-ai-answer]")
                        expect(answer).to_have_class(__import__("re").compile("slidev-vclick-hidden"))
                        page.keyboard.press("ArrowRight")
                        expect(answer).not_to_have_class(__import__("re").compile("slidev-vclick-hidden"))
                        assert worked.evaluate("e => e.getBoundingClientRect().bottom <= e.closest('.slidev-layout').getBoundingClientRect().bottom+1")
                        page.get_by_role("link",name="阅读与运行实验",exact=True).first.click()
                        expect(page.locator("#practice")).to_be_visible()
                        page.locator(f'a[href="decks/{slug}/#/presenter/derive-{tag}"]').click()
                        expect(page.get_by_role("heading",name=f"{tag}｜逐步推导",exact=True).first).to_be_visible(timeout=20000)
                        assert "#/presenter/" in page.url
                        derived+=1
                        print(f"{slug} {tag} reveal {count} steps / worked quiz / presenter / reading PASS",flush=True)
                    first=module["lessons"][0]
                    page.goto(origin+"/"+first["page"])
                    page.locator(f'a[href="decks/{slug}/#/lesson-01"]').click()
                    expect(page.get_by_role("heading",name=entry["headings"]["1"],exact=True).first).to_be_visible(timeout=20000)
                    page.keyboard.press("ArrowRight")
                    practice=page.get_by_role("link",name="阅读与运行实验",exact=True).first
                    expect(practice).to_be_visible(timeout=15000)
                    expect(practice).to_have_attribute("href",f'/{first["page"]}#practice')
                    download=page.get_by_role("link",name="下载 Notebook",exact=True).first
                    expect(download).to_have_attribute("href",f'/{first["download"]}')
                    practice.click()
                    expect(page.locator("#practice")).to_be_visible()
                    page.locator(f'a[href="decks/{slug}/#/presenter/lesson-01"]').click()
                    expect(page.get_by_role("heading",name=entry["headings"]["1"],exact=True).first).to_be_visible(timeout=20000)
                    assert "#/presenter/" in page.url
                    print(f"{slug} reading / exercise / presenter navigation PASS",flush=True)
                assert lessons==70,lessons
                assert derived==sum(len(d.get("derivations",{})) for d in decks.values()),derived
                print(f"{derived} core AI derivation and worked routes PASS",flush=True)
                assert not errors,errors
                assert not missing,missing
                browser.close()
                print("70 lesson aliases, 5 contents, 5 presenter routes and practice roundtrips PASS")
        finally:
            server.shutdown()
            thread.join(timeout=5)

if __name__=="__main__": main()
