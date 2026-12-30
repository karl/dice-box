"""Exercise the built viewer with Chromium touch input. Run with the site URL."""

import io
import sys
from shutil import which

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright


def check(page, url):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    page.wait_for_function("document.querySelector('#status')?.textContent === ''")
    canvas = page.locator("canvas")
    session = page.context.new_cdp_session(page)

    def touch(kind, *points):
        session.send(
            "Input.dispatchTouchEvent",
            {
                "type": kind,
                "touchPoints": [
                    {"x": x, "y": y, "id": i} for i, (x, y) in enumerate(points)
                ],
            },
        )

    def frame():
        # Wait for camera inertia to finish before comparing renders.
        previous = None
        for _ in range(15):
            image = Image.open(io.BytesIO(canvas.screenshot())).convert("RGB")
            if previous and not ImageChops.difference(previous, image).getbbox():
                return image
            previous = image
        raise AssertionError("The camera did not settle")

    def area(image):
        # Count terracotta pixels, excluding the controls and page background.
        return sum(
            ImageChops.subtract(
                image.getchannel("R"), image.getchannel("G")
            ).histogram()[33:]
        )

    original = frame()
    assert area(original) > 5000
    touch("touchStart", (145, 205))
    for x in range(155, 216, 15):
        touch("touchMove", (x, 220))
    touch("touchEnd")
    rotated = frame()
    assert (
        ImageChops.difference(original, rotated).convert("L").histogram()[0]
        < original.width * original.height * 0.95
    )
    print("Rotated", flush=True)

    touch("touchStart", (145, 235), (245, 235))
    for dx in (6, 12, 18, 24):
        touch("touchMove", (145 - dx, 235), (245 + dx, 235))
    touch("touchEnd")
    zoomed = frame()
    assert area(zoomed) > area(rotated) * 1.2
    assert page.evaluate("window.scrollY === 0 && visualViewport.scale === 1")
    print("Pinched without moving or zooming the page", flush=True)

    touch("touchStart", (170, 758))
    for y in (730, 690, 640, 575, 520):
        touch("touchMove", (170, y))
    touch("touchEnd")
    page.wait_for_function("scrollY > 50")
    assert not ImageChops.difference(zoomed, frame()).getbbox()
    for height in (760, 844):
        page.set_viewport_size({"width": 390, "height": height})
        resized = frame()
        assert abs(area(resized) / area(zoomed) - 1) < 0.08
    assert not ImageChops.difference(zoomed, resized).getbbox()
    print("Preserved camera after scrolling and resizing", flush=True)
    page.locator("#expand").tap()
    frame()
    page.locator("#expand").tap()
    assert not ImageChops.difference(zoomed, frame()).getbbox()
    page.locator("#home").tap()
    # Exclude the touch highlight on the reset button below the model.
    home = frame()
    bounds = (0, 55, original.width, original.height - 75)
    assert not ImageChops.difference(original.crop(bounds), home.crop(bounds)).getbbox()
    assert not errors, errors
    print("Expanded, restored and reset the camera", flush=True)


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=which("chromium"),
            args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
        )
        check(
            browser.new_page(
                viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True
            ),
            sys.argv[1],
        )
        browser.close()
