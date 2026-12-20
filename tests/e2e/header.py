from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright

EXTENSION = Path(".output/chrome-mv3").resolve()
HTML = Path(__file__).with_name("fabric.html").read_text()


def render_header(page: Page) -> None:
    page.evaluate("""() => {
      document.querySelector('#global')?.remove();
      document.body.prepend(document.querySelector('template').content.cloneNode(true));
    }""")


def test_fabric_header(tmp_path: Path) -> None:
    assert (EXTENSION / "manifest.json").is_file(), "Build Chrome with pnpm build first"
    with sync_playwright() as pw:
        context = pw.chromium.launch_persistent_context(
            tmp_path,
            channel="chromium",
            headless=True,
            args=[f"--disable-extensions-except={EXTENSION}", f"--load-extension={EXTENSION}"],
        )
        print(context.browser.version if context.browser else "Chromium")
        context.route("**/*", lambda route: route.fulfill(content_type="text/html", body=HTML))
        page = context.new_page()
        page.set_default_timeout(4000)
        page.goto("https://example.org/")
        render_header(page)
        switch = page.get_by_role("switch", name="Weft")
        expect(switch).to_have_count(0)
        page.goto("https://app.fabric.microsoft.com/")
        expect(switch).to_have_count(0)
        render_header(page)
        expect(switch).to_have_attribute("aria-checked", "false")
        menu = page.get_by_role("button", name="Weft menu", exact=True)
        expect(menu).to_have_count(0)
        switch.press("Space")
        expect(switch).to_have_attribute("aria-checked", "true")
        menu.press("Enter")
        settings = page.locator("weft-header").get_by_role("button", name="Settings")
        expect(settings).to_be_focused()
        settings.click()
        page.get_by_label("Show Weft name").uncheck()
        expect(page.locator("weft-header .name")).to_have_count(0)
        page.keyboard.press("Escape")
        expect(menu).to_be_focused()
        menu.click()
        page.locator("weft-header").get_by_role("button", name="Help").click()
        expect(page.get_by_role("link", name="Report an issue")).to_be_visible()
        page.mouse.click(15, 140)
        expect(page.get_by_role("link", name="Report an issue")).to_be_hidden()
        render_header(page)
        expect(page.locator("#global weft-header")).to_have_count(1)
        expect(switch).to_have_attribute("aria-checked", "true")
        other = context.new_page()
        other.goto("https://app.fabric.microsoft.com/groups/sample")
        render_header(other)
        second = other.get_by_role("switch", name="Weft")
        expect(second).to_have_attribute("aria-checked", "true")
        expect(other.locator("weft-header .name")).to_have_count(0)
        page.reload()
        render_header(page)
        expect(switch).to_have_attribute("aria-checked", "true")
        expect(page.locator("weft-header .name")).to_have_count(0)
        menu.click()
        expect(settings).to_be_visible()
        second.click()
        expect(menu).to_have_count(0)
        expect(settings).to_have_count(0)
        expect(switch).to_have_attribute("aria-checked", "false")
        assert page.evaluate("Object.keys(localStorage)") == []
        context.close()
