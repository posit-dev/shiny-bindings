from __future__ import annotations

import pytest
from playwright.sync_api import ConsoleMessage, Page


@pytest.fixture
def console_errors(page: Page) -> list[str]:
    """Collect browser console errors and uncaught exceptions."""
    errors: list[str] = []

    def on_console(msg: ConsoleMessage) -> None:
        # Ignore missing files such as favicon.ico; they aren't from our code.
        if msg.type == "error" and not msg.text.startswith(
            "Failed to load resource"
        ):
            errors.append(msg.text)

    page.on("console", on_console)
    page.on("pageerror", lambda err: errors.append(str(err)))
    return errors
