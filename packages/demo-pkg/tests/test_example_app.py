"""
Browser tests for the demo app.

Each card pairs an input with an output. Clicking the input sends a new count
to the server, which sends it back to the output. A passing card shows that
the input binding, the output binding, and Shiny are wired together.

The app serves the committed `custom_component/distjs/index.js`, so these
tests run against whatever React version was last bundled.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from playwright.sync_api import ConsoleMessage, Page, expect
from shiny.playwright import controller
from shiny.pytest import create_app_fixture
from shiny.run import ShinyAppProc

app = create_app_fixture(Path(__file__).parent.parent / "example-app" / "app.py")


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


# (input id, output id, text before the value)
CARDS = [
    ("plainInput", "plainOutput", "I am a plain output with value:"),
    ("reactInput", "reactOutput", "I am a react output with value:"),
    (
        "reactWebcomponentInput",
        "reactWebcomponentOutput",
        "I am a react webcomponent output with value:",
    ),
    (
        "webcomponentInput",
        "webcomponentOutput",
        "I am a webcomponent output with value:",
    ),
]


@pytest.mark.parametrize(("input_id", "output_id", "label"), CARDS)
def test_input_updates_output(
    page: Page,
    app: ShinyAppProc,
    console_errors: list[str],
    input_id: str,
    output_id: str,
    label: str,
) -> None:
    page.goto(app.url)

    output = controller.OutputUi(page, output_id)
    # CSS locators reach inside open shadow roots, so this also finds the
    # button inside the lit web component.
    button = page.locator(f"#{input_id} button")
    value = output.loc.locator("strong")

    expect(output.loc).to_contain_text(label)
    expect(value).to_have_text("0")

    button.click()
    expect(value).to_have_text("1")
    button.click()
    expect(value).to_have_text("2")

    assert console_errors == []


def test_react_webcomponent_output_reuses_root(
    page: Page, app: ShinyAppProc, console_errors: list[str]
) -> None:
    """
    The output counts its own renders. The count only keeps going up when one
    React root is reused; a new root for each value would reset it to 1.
    """
    page.goto(app.url)

    output = controller.OutputUi(page, "reactWebcomponentOutput")
    button = page.locator("#reactWebcomponentInput button")

    expect(output.loc).to_contain_text("(render 1)")
    button.click()
    expect(output.loc).to_contain_text("(render 2)")
    button.click()
    expect(output.loc).to_contain_text("(render 3)")

    assert console_errors == []
