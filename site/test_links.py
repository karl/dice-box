"""Check query links against a served production build."""

import sys
from shutil import which
from urllib.parse import parse_qsl, urlsplit

from playwright.sync_api import sync_playwright


def check(page, base):
    def query():
        assert not urlsplit(page.evaluate("location.href")).fragment
        return dict(
            parse_qsl(
                urlsplit(page.evaluate("location.href")).query, keep_blank_values=True
            )
        )

    def ready():
        page.wait_for_function("document.querySelector('#status')?.textContent === ''")
        assert not page.locator("#error").inner_text()

    page.goto(base)
    ready()
    choices = page.locator("#colors button")
    assert choices.count() == 8
    assert not page.get_by_text("PETG", exact=False).count()
    assert not page.locator('[value="TranslucentRed"]').count()
    for button in choices.all():
        key = button.get_attribute("value")
        button.click()
        assert query().get("color", "BambuGreen") == key
        assert button.get_attribute("aria-pressed") == "true"
    for key in ("DraconicArmour", "ArcaneLattice", "Chainmail", "WoodlandWeave"):
        page.goto(base + "?pattern=" + key + "&text=Rowan")
        ready()
        assert page.locator(f'#patterns [value="{key}"]').get_attribute("aria-pressed") == "true"
        assert query() == {"pattern": key, "text": "Rowan"}
    page.click("#reset")
    assert page.locator("#contrast").count() == 0
    history = page.evaluate("history.length")
    page.click('#patterns [value="Rhombi"]')
    assert query() == {"pattern": "Rhombi"}
    page.click('#colors [value="NeonCity"]')
    page.select_option("#font", "Uncial")
    page.click("#grip")
    assert query() == dict(pattern="Rhombi", color="NeonCity", font="Uncial", view="grip")
    page.click("#lid")
    assert query()["view"] == "lid"
    assert page.locator("#lid").get_attribute("aria-pressed") == "true"
    text = "A + B & #1?"
    page.fill("#text", text)
    assert query()["text"] == text
    assert page.evaluate("history.length") == history
    page.click("#share")
    link = page.locator("dialog input").input_value()
    assert link == page.evaluate("location.href")
    page.keyboard.press("Escape")
    page.click("#reset")
    assert page.evaluate("location.href") == base
    assert page.locator("#contrast").count() == 0

    page.goto(link)
    ready()
    assert page.input_value("#text") == text
    assert page.input_value("#font") == "Uncial"
    assert page.locator("#contrast").count() == 0
    assert "contrast" not in query()
    for selector in ["#lid", '[value="Rhombi"]', '[value="NeonCity"]']:
        assert page.locator(selector).get_attribute("aria-pressed") == "true"
    page.click("#clear")
    assert "text" not in query()

    page.goto(base + "?view=lid&contrast=on")
    ready()
    assert query() == {"view": "lid"}
    assert page.locator("#lid").get_attribute("aria-pressed") == "true"
    assert page.locator("#contrast").count() == 0
    for button in ("closed", "open", "grip", "lid"):
        page.click("#" + button)
        assert page.locator("#" + button).get_attribute("aria-pressed") == "true"
        assert query().get("view", "closed") == button

    page.goto(base + "?pattern=invalid&font=bad&view=bad&color=bad&text=Fran%C3%A7ois")
    assert page.input_value("#text") == "François"
    assert query() == {"text": "François"}
    for retired in ("MatteWhite", "TranslucentRed"):
        page.goto(base + "?color=" + retired)
        ready()
        assert query() == {}
        assert page.locator('[value="BambuGreen"]').get_attribute("aria-pressed") == "true"
    print("Query updates, sharing, reload, reset, invalid and retired colour parameters passed")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=which("chromium"),
            args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
        )
        check(browser.new_page(reduced_motion="reduce"), sys.argv[1])
        browser.close()
