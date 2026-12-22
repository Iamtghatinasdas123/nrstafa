"""Run against an isolated Chromium session with python browser_smoke.py."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from demo import generate
from framemanifest import validate


def main():
    with TemporaryDirectory() as temp, sync_playwright() as driver:
        folder = Path(temp) / "sample"
        generate(folder)
        browser = driver.chromium.launch(channel=os.getenv("FRAME_BROWSER"))
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(Path("FrameManifest.html").resolve().as_uri())
        assert "Missing ranges (3)" in page.locator("#headline").inner_text()
        with page.expect_download() as repair:
            page.click("#save")
        assert repair.value.path().read_text().splitlines() == [
            f"walk_{n:04}.png" for n in (7, 8, 9, 19, 24)]
        page.set_input_files("#files", sorted(folder.glob("*.png")))
        assert "All expected" in page.locator("#headline").inner_text()
        with page.expect_download() as manifest:
            page.click("#manifest")
        assert not validate(json.loads(manifest.value.path().read_text()), folder)
        page.fill("#last", "6")
        assert not page.is_visible("#results")
        page.click("button[type=submit]")
        assert "ball-005.png through ball-006.png" in page.inner_text("#ranges")
        page.click("#demo")
        for width in (375, 1280):
            page.set_viewport_size({"width": width, "height": 800})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        browser.close()
        print("Demo, uploads, both downloads, range edits and viewport checks passed.")


if __name__ == "__main__":
    main()
