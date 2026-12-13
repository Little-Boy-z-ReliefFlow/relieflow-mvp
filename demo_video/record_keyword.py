"""Record the real English keyword flow in the local prototype."""

from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
CAPTURE = HERE / "capture"
CAPTURE.mkdir(parents=True, exist_ok=True)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 1521, "height": 633},
        device_scale_factor=1,
        record_video_dir=str(CAPTURE),
        record_video_size={"width": 1521, "height": 633},
    )
    page = context.new_page()
    page.goto("http://127.0.0.1:5003/", wait_until="networkidle")
    page.locator("#reset-incident").click()
    page.locator("#incident-keywords").scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    field = page.locator("#incident-keywords")
    field.click()
    field.type("electrical sparks", delay=105)
    page.wait_for_timeout(350)
    page.locator("#find-keyword").click()
    page.locator("button[data-confirm-scene='electrical_hazard']").wait_for()
    page.wait_for_timeout(800)
    screenshot = HERE.parent / "output" / "images" / "keyword.jpg"
    screenshot.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(screenshot), type="jpeg", quality=85)
    page.locator("button[data-confirm-scene='electrical_hazard']").click()
    page.wait_for_timeout(800)
    context.close()
    recorded = Path(page.video.path())
    browser.close()

target = CAPTURE / "keyword.webm"
recorded.replace(target)
print(target)
