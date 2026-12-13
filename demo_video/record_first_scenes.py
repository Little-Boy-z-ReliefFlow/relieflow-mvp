"""Record the current site as a person navigates and reviews real demo data."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

HERE = Path(__file__).resolve().parent
CAPTURE = HERE / "capture"
URL = "http://127.0.0.1:5003/"


def pause(page, ms=950):
    page.wait_for_timeout(ms)


def record(playwright, name, action):
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 1521, "height": 633},
        device_scale_factor=1,
        record_video_dir=str(CAPTURE),
        record_video_size={"width": 1521, "height": 633},
    )
    page = context.new_page()
    page.goto(URL, wait_until="networkidle")
    expect(page.locator(".brand-logo")).to_be_visible()
    pause(page)
    action(page)
    pause(page)
    context.close()
    Path(page.video.path()).replace(CAPTURE / f"{name}.webm")
    browser.close()
    print(name, (CAPTURE / f"{name}.webm").stat().st_size)


def overview(page):
    page.mouse.move(670, 285)
    pause(page, 1200)
    page.locator("#metric-priority").scroll_into_view_if_needed()
    pause(page, 1600)
    page.locator("#metric-review").scroll_into_view_if_needed()
    pause(page, 1100)
    page.locator('a[href="#dispatch"]').first.click()
    pause(page, 1500)


def reports(page):
    page.locator('a[href="#reports"]').first.click()
    pause(page, 1300)
    page.locator('button[data-review="R02"]').click()
    expect(page.locator("#review-dialog")).to_be_visible()
    pause(page, 1700)
    page.locator("#review-unique").check()
    pause(page, 900)
    page.locator('#review-form button[type="submit"]').click()
    expect(page.locator("#review-dialog")).not_to_be_visible()
    pause(page, 1300)
    page.locator('button[data-review="R03"]').scroll_into_view_if_needed()
    page.locator('button[data-review="R03"]').click()
    pause(page, 1700)
    page.locator("#close-review").click()


def dispatch(page):
    page.locator('a[href="#dispatch"]').first.click()
    pause(page, 1600)
    page.locator("#comparison").scroll_into_view_if_needed()
    pause(page, 1900)
    page.locator("#road-select").scroll_into_view_if_needed()
    page.locator("#road-select").select_option(index=1)
    pause(page, 1000)
    page.locator("#close-road").click()
    pause(page, 1700)
    page.locator("#roads button[data-a]").last.click()
    pause(page, 900)


with sync_playwright() as playwright:
    for name, action in (("overview", overview), ("reports", reports), ("dispatch", dispatch)):
        record(playwright, name, action)
