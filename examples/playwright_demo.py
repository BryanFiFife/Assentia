from __future__ import annotations

import os
from collections.abc import Iterable

from playwright.sync_api import Locator, Page, sync_playwright

from assentia.tools import consent_choose

URL = os.environ.get("ASSENTIA_DEMO_URL", "https://www.wikipedia.org/")

SELECTORS = {
    "reject_all": (
        "button:has-text('Reject all')",
        "button:has-text('Decline all')",
        "button:has-text('Refuse all')",
    ),
    "essential_only": (
        "button:has-text('Necessary only')",
        "button:has-text('Essential only')",
        "button:has-text('Only necessary')",
    ),
    "accept_all": (
        "button:has-text('Accept all')",
        "button:has-text('Allow all')",
    ),
}


def visible_text(page: Page, limit: int = 16000) -> str:
    return page.locator("body").inner_text(timeout=5000)[:limit]


def first_visible(page: Page, selectors: Iterable[str]) -> tuple[Locator | None, str | None]:
    for selector in selectors:
        locator = page.locator(selector).first
        if locator.count() and locator.is_visible():
            return locator, selector
    return None, None


def enforce(page: Page) -> dict:
    decision = consent_choose(banner_text=visible_text(page), domain=page.url)
    action = decision["permitted_action"]

    if action == "blocked":
        print("Assentia blocked consent interaction.")
        return decision

    locator, selector = first_visible(page, SELECTORS.get(action, ()))
    if locator is None:
        print(f"Permitted action '{action}' has no matching visible control; no click performed.")
        return decision

    locator.click()
    print(f"Assentia permitted '{action}'. Clicked: {selector}")
    return decision


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded")
        decision = enforce(page)
        print("Decision:", decision)
        page.wait_for_timeout(2500)
        browser.close()


if __name__ == "__main__":
    main()
