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


# (input id, output id, text before the value, first value)
# The React inputs get their first value from the server, as a `data-value`
# attribute, so a count that starts above 0 shows the props arrived.
CARDS = [
    ("plainInput", "plainOutput", "I am a plain output with value:", 0),
    ("reactInput", "reactOutput", "I am a react output with value:", 10),
    (
        "reactWebcomponentInput",
        "reactWebcomponentOutput",
        "I am a react webcomponent output with value:",
        100,
    ),
    (
        "webcomponentInput",
        "webcomponentOutput",
        "I am a webcomponent output with value:",
        0,
    ),
]


@pytest.mark.parametrize(("input_id", "output_id", "label", "start"), CARDS)
def test_input_updates_output(
    page: Page,
    app: ShinyAppProc,
    console_errors: list[str],
    input_id: str,
    output_id: str,
    label: str,
    start: int,
) -> None:
    page.goto(app.url)

    output = controller.OutputUi(page, output_id)
    # CSS locators reach inside open shadow roots, so this also finds the
    # button inside the lit web component.
    button = page.locator(f"#{input_id} button")
    value = output.loc.locator("strong")

    output.expect.to_contain_text(label)
    expect(value).to_have_text(str(start))

    button.click()
    expect(value).to_have_text(str(start + 1))
    button.click()
    expect(value).to_have_text(str(start + 2))

    assert console_errors == []


@pytest.mark.parametrize(("input_id", "output_id", "label", "start"), CARDS)
def test_output_clears_when_server_returns_none(
    page: Page,
    app: ShinyAppProc,
    console_errors: list[str],
    input_id: str,
    output_id: str,
    label: str,
    start: int,
) -> None:
    """
    Shiny sends `null` when a render function returns `None`. Each output
    must clear itself, then show the value again when one comes back.
    """
    page.goto(app.url)

    output = controller.OutputUi(page, output_id)
    clear = controller.InputSwitch(page, "clear")
    button = page.locator(f"#{input_id} button")
    value = output.loc.locator("strong")

    button.click()
    expect(value).to_have_text(str(start + 1))

    clear.set(True)
    # Not `to_be_empty()`: lit leaves an empty comment node in its shadow root.
    expect(value).to_have_count(0)
    output.expect.not_to_contain_text(label)

    clear.set(False)
    output.expect.to_contain_text(label)
    expect(value).to_have_text(str(start + 1))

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

    output.expect.to_contain_text("(render 1)")
    button.click()
    output.expect.to_contain_text("(render 2)")
    button.click()
    output.expect.to_contain_text("(render 3)")

    # A `null` value in between must not throw the root away.
    clear = controller.InputSwitch(page, "clear")
    clear.set(True)
    expect(output.loc.locator("strong")).to_have_count(0)
    clear.set(False)
    output.expect.to_contain_text("(render 5)")

    assert console_errors == []


def test_react_input_children_are_shown_and_bound(
    page: Page, app: ShinyAppProc, console_errors: list[str]
) -> None:
    """
    React clears the element on its first render. Children from the server
    must be put back, and Shiny inputs and outputs inside them must work.
    """
    page.goto(app.url)

    text = controller.InputText(page, "childText")
    text_out = controller.OutputText(page, "childTextOut")

    # The children sit inside the React input, next to its button.
    expect(page.locator("#reactInput #childText")).to_have_count(1)
    expect(page.locator("#reactInput button")).to_have_count(1)

    text.set("hello")
    text_out.expect_value("You typed: hello")

    expect(page.locator("#reactWebcomponentInput em")).to_have_text(
        "Plain HTML passed as a child"
    )

    assert console_errors == []


def test_children_in_dynamic_ui_are_initialized(
    page: Page, app: ShinyAppProc, console_errors: list[str]
) -> None:
    """
    In dynamic UI, the custom element takes its children out before Shiny
    looks inside it. The slider only gets its handle when the React helper
    runs Shiny's initialize step itself.
    """
    page.goto(app.url)

    expect(page.locator("#dynamicInput button")).to_have_count(1)
    expect(page.locator("#dynamicInput .irs-handle")).to_have_count(1)

    assert console_errors == []
