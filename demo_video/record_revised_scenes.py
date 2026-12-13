"""Record current, real browser interactions for the narrated demo scenes."""

from pathlib import Path
from playwright.sync_api import expect, sync_playwright

HERE = Path(__file__).resolve().parent
CAPTURE = HERE / "capture"
URL = "http://127.0.0.1:5000/"


def record(playwright, scene, expected_frames, actions):
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 1521, "height": 633},
        device_scale_factor=1,
        record_video_dir=str(CAPTURE),
        record_video_size={"width": 1521, "height": 633},
    )
    page = context.new_page()
    page.goto(URL, wait_until="networkidle")
    page.locator("#incident-headline").wait_for()
    page.locator("#reset-incident").click()
    expect(page.locator("#incident-headline")).to_have_text("A caller reports smoke in a building")
    page.locator('a[href="#waiting"]').click()
    page.wait_for_timeout(700)

    frame_index = 0

    def snap_many(count):
        nonlocal frame_index
        for _ in range(count):
            page.wait_for_timeout(220)
            page.screenshot(
                path=str(CAPTURE / scene / f"{frame_index:04d}.jpg"),
                type="jpeg", quality=85,
            )
            frame_index += 1

    actions(page, snap_many)
    assert frame_index == expected_frames, (scene, frame_index, expected_frames)
    page.wait_for_timeout(450)
    context.close()
    recorded = Path(page.video.path())
    browser.close()
    target = CAPTURE / f"{scene}.webm"
    recorded.replace(target)
    print(f"{scene}: {expected_frames} current screenshots and {target.stat().st_size:,}-byte recording")


def electrical(page, snap):
    snap(3)
    button = page.locator('#quick-updates button[data-scene="electrical_hazard"]')
    button.scroll_into_view_if_needed()
    snap(3)
    button.click()
    expect(page.locator("#incident-headline")).to_have_text("Possible electrical hazard reported")
    snap(4)
    page.locator('#safety-steps button[data-step="move"]').click()
    page.locator('#safety-steps button[data-step="move"][data-done="false"]').wait_for()
    snap(3)
    page.locator("#ack-incident").click()
    expect(page.locator("#ack-incident")).to_be_disabled()
    snap(4)


def limits(page, snap):
    page.locator('#quick-updates button[data-scene="electrical_hazard"]').click()
    expect(page.locator("#incident-headline")).to_have_text("Possible electrical hazard reported")
    page.locator(".network-note").scroll_into_view_if_needed()
    snap(3)
    note = page.locator(".network-note").bounding_box()
    page.mouse.move(note["x"] + 45, note["y"] + 25)
    snap(2)
    page.locator('#quick-updates button[data-scene="uncertain"]').click()
    expect(page.locator("#incident-headline")).to_have_text("Unclear new information needs a person")
    snap(3)
    page.locator(".network-note").scroll_into_view_if_needed()
    snap(2)


with sync_playwright() as playwright:
    record(playwright, "electrical", 17, electrical)
    record(playwright, "limits", 10, limits)
