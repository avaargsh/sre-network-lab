"""Generate the hash-router entry and check the integrated site's static assets.

The separately deployable source entry retains its history router. Both builds
use the same authored lesson markdown and generated diagrams.
"""
import argparse
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT.parent / "dist"
UNIFIED = ROOT / "slides.unified.md"


def prepare():
    entry = (ROOT / "slides.md").read_text(encoding="utf-8")
    assert entry.startswith("---\n")
    entry = entry.replace("---\n", "---\nrouterMode: hash\n", 1)
    UNIFIED.write_text(entry, encoding="utf-8")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for key in ("href", "src"):
            if a.get(key, "").startswith("/slides/"):
                self.urls.append(a[key])


def verify():
    slides = DIST / "slides"
    html = (slides / "index.html").read_text(encoding="utf-8")
    parser = Links()
    parser.feed(html)
    assert parser.urls, "Missing Slidev base path"
    for url in parser.urls:
        assert (DIST / url.lstrip("/")).is_file(), f"Missing asset: {url}"
    # SPA history fallbacks are not needed for hash routing. Do not let Slidev
    # write a global catch-all that would affect the reading site or downloads.
    (slides / "_redirects").unlink(missing_ok=True)
    for nb in sorted((ROOT.parent / "notebooks").glob("*.ipynb")):
        n = nb.name[:2]
        page = (DIST / f"lesson-{n}.html").read_text(encoding="utf-8")
        assert f'slides/#/lesson-{n}"' in page
        assert f'slides/#/presenter/lesson-{n}"' in page
        assert f'slides/#/derive-{n}"' in page
        derivation=(ROOT/"derivations"/f"{n}.md").read_text(encoding="utf-8")
        assert f"routeAlias: derive-{n}" in derivation
        assert derivation.count("v-click>")==4
        assert (DIST / "notebooks" / nb.name).read_bytes() == nb.read_bytes()
    assert "slides/#/contents" in (DIST / "index.html").read_text(encoding="utf-8")
    print("Verified integrated site assets and all 18 lesson links")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    verify() if ap.parse_args().verify else prepare()
