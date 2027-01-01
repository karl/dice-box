"""Check direct links and actual WebGL loads for all wrapped patterns."""
from pathlib import Path
from shutil import which
import os
import sys

from playwright.sync_api import sync_playwright


def check(browser, url):
    errors = []
    page = browser.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    drawings = sorted(Path("cad").glob("*/*-wrap.svg"), reverse=True)
    assert len(drawings) == 33
    reliefs = sorted(Path("cad/relief").glob("*.png"))
    assert len(reliefs) == 2
    for i, art in enumerate(reliefs + drawings):
        kind = art.stem.removesuffix("-wrap")
        page.set_viewport_size({"width": 390 if i % 2 == 0 else 1280, "height": 844})
        page.goto(url + "?pattern=" + kind + "&text=Karl")
        page.wait_for_function("document.querySelector('#status')?.textContent === ''", timeout=90000)
        selected = page.locator('#patterns button[aria-pressed=true]')
        assert selected.get_attribute("value") == kind
        assert page.locator(".wrap-art").count() == len(drawings)
        assert not page.locator("#error").text_content()
        selected.scroll_into_view_if_needed()
        files = page.evaluate("performance.getEntriesByType('resource').map(r => r.name)")
        assert any(f.endswith(kind + art.suffix) for f in files), (kind, files)
        assert not errors, errors
        print(kind, selected.inner_text(), "loaded", flush=True)
        if os.getenv("PREVIEW_DIR"):
            page.screenshot(path=os.path.join(os.environ["PREVIEW_DIR"], kind + ".png"))
    page.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.getenv("CHROMIUM") or which("chromium"),
            args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"])
        check(browser, sys.argv[1])
        browser.close()
