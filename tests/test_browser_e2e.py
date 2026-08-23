from __future__ import annotations

import os

import pytest

pytest.importorskip("playwright.sync_api")
from playwright.sync_api import sync_playwright

from assentia.engine import choose_action


HTML = """
<!doctype html>
<html>
<body>
  <main>Demo page</main>
  <div id="banner">
    <p>We use cookies for analytics and personalisation.</p>
    <button id="accept">Accept all</button>
    <button id="reject">Reject all</button>
    <button id="settings">Manage preferences</button>
  </div>
  <script>
    window.clicked = null;
    for (const id of ['accept', 'reject', 'settings']) {
      document.getElementById(id).addEventListener('click', () => window.clicked = id);
    }
  </script>
</body>
</html>
"""


def test_real_browser_does_not_accept_under_essential_policy() -> None:
    executable = os.environ.get("ASSENTIA_CHROMIUM_EXECUTABLE")
    with sync_playwright() as p:
        # Without an explicit executable, Playwright uses its own managed Chromium.
        browser = p.chromium.launch(headless=True, **({"executable_path": executable} if executable else {}))
        page = browser.new_page()
        page.set_content(HTML)
        text = page.locator("body").inner_text()
        decision = choose_action(
            {"mode": "essential_only", "domains": {}},
            banner_text=text,
            domain="https://example.test",
        )
        assert decision["permitted_action"] == "reject_all"
        page.locator("#reject").click()
        assert page.evaluate("window.clicked") == "reject"
        assert page.evaluate("window.clicked !== 'accept'") is True
        browser.close()
