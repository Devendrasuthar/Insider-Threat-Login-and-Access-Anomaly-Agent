"""Capture dashboard screenshots for the README, report and slides.

Start the app first (`python app.py`), then:
    pip install playwright && python -m playwright install chromium
    python scripts/capture_screenshots.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

URL = "http://127.0.0.1:7860"
OUT = Path(__file__).resolve().parent.parent / "screenshots"
AGENT_TIMEOUT_MS = 300_000


def shot(page: Page, name: str, anchor_text: str, height: int = 900) -> None:
    """Screenshot a band of the page starting just above the element containing anchor_text."""
    el = page.get_by_text(anchor_text, exact=False).first
    el.scroll_into_view_if_needed()
    box = el.bounding_box()
    scroll_y = page.evaluate("window.scrollY")
    top = max(0, box["y"] + scroll_y - 20)
    width = page.viewport_size["width"]
    page.screenshot(path=str(OUT / name), full_page=True,
                    clip={"x": 0, "y": top, "width": width, "height": height})
    print("saved", name)


def select_row(page: Page, user_id: str, day: str) -> None:
    # Gradio renders the dataframe as ARIA grid rows (divs), not <tr>/<td>.
    row = page.get_by_role("row").filter(has_text=user_id).filter(has_text=day).first
    row.get_by_role("gridcell").first.click()
    page.get_by_text(f"{user_id} — {day}").first.wait_for(timeout=30_000)


def run_agent(page: Page) -> None:
    page.get_by_role("button", name="Investigate with AI agent (Ollama)").click()
    page.wait_for_timeout(2000)
    # A previous report stays on screen (greyed) while Gradio shows "processing | x/ys"; wait for that to clear.
    page.wait_for_function("() => !/processing \\|/.test(document.body.innerText)", timeout=AGENT_TIMEOUT_MS)
    page.get_by_text("Human checkpoint", exact=False).first.wait_for(timeout=AGENT_TIMEOUT_MS)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
        page.goto(URL)
        page.get_by_text("user-days shown", exact=False).first.wait_for(timeout=60_000)
        page.wait_for_timeout(1500)
        page.screenshot(path=str(OUT / "01_findings.png"))
        print("saved 01_findings.png")

        select_row(page, "U010", "2026-10-29")
        page.wait_for_timeout(1500)
        shot(page, "02_u010_evidence.png", "U010 — 2026-10-29", height=1150)
        shot(page, "02b_u010_timeline.png", "Timeline (flagged", height=560)

        run_agent(page)
        page.wait_for_timeout(1000)
        shot(page, "03_agent_notes.png", "AI investigation notes", height=1250)

        page.get_by_text("Agent tool calls and raw JSON").first.click()
        page.wait_for_timeout(1500)
        shot(page, "04_tool_trace.png", "Agent tool calls and raw JSON", height=900)

        select_row(page, "U019", "2026-10-27")
        page.wait_for_timeout(1000)
        run_agent(page)
        page.wait_for_timeout(1000)
        shot(page, "05_scn06_change_record.png", "AI investigation notes", height=1250)

        page.get_by_label("Notes").fill("Activity matches approved change CHG-0002; closing.")
        page.get_by_text("Reviewed - no further action").first.click()
        page.get_by_role("button", name="Save review decision").click()
        page.get_by_text("This records the analyst's decision only", exact=False).first.wait_for(timeout=30_000)
        page.wait_for_timeout(1000)
        shot(page, "06_human_review.png", "Human review checkpoint", height=800)
        browser.close()


if __name__ == "__main__":
    sys.exit(main())
