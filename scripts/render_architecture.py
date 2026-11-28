"""Render scripts/architecture.html to docs/architecture.png (needs Playwright + Chromium)."""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=2)
    page.goto((ROOT / "scripts" / "architecture.html").as_uri())
    page.locator(".canvas").screenshot(path=str(ROOT / "docs" / "architecture.png"))
    browser.close()
print("saved docs/architecture.png")
