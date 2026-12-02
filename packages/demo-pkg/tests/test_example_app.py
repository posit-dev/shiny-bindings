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
from playwright.sync_api import Page, expect
from shiny.playwright import controller
from shiny.pytest import create_app_fixture
from shiny.run import ShinyAppProc

app = create_app_fixture(Path(__file__).parent.parent / "example-app" / "app.py")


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


# (input id, text after one click). Both start at "5 and 7".
MAX_INPUTS = [
    ("reactInputMax", "6 and 7"),
    ("reactWebcomponentInputMax", "5 and 8"),
]


@pytest.mark.parametrize(("input_id", "after"), MAX_INPUTS)
def test_each_react_input_uses_its_own_props(
    page: Page,
    app: ShinyAppProc,
    console_errors: list[str],
    input_id: str,
    after: str,
) -> None:
    """
    These inputs share a binding with the ones in the cards above but start
    from their own `value`. `data-max-value` arrives as `props.maxValue`, and
    the button stops there.
    """
    page.goto(app.url)

    out = controller.OutputText(page, "moreReactOut")
    button = page.locator(f"#{input_id} button")

    out.expect_value("5 and 7")
    expect(button).to_be_enabled()
    button.click()
    expect(button).to_be_disabled()
    out.expect_value(after)
    # The first cards are unchanged.
    expect(
        controller.OutputUi(page, "reactOutput").loc.locator("strong")
    ).to_have_text("10")

    assert console_errors == []


def test_react_input_without_children_gets_none(
    page: Page, app: ShinyAppProc, console_errors: list[str]
) -> None:
    """
    `children` is `null` when the element has nothing to show, so no
    wrapper is rendered. Inputs with children get one wrapper.
    """
    page.goto(app.url)

    wrapper = "div[style*='display: contents']"
    expect(page.locator("#reactInputMax button")).to_have_count(1)
    expect(page.locator(f"#reactInputMax > {wrapper}")).to_have_count(0)
    expect(page.locator(f"#reactWebcomponentInputMax > {wrapper}")).to_have_count(0)
    expect(page.locator(f"#reactInput > {wrapper}")).to_have_count(1)
    expect(page.locator(f"#reactWebcomponentInput > {wrapper}")).to_have_count(1)

    assert console_errors == []


def test_dynamic_ui_children_are_replaced_cleanly(
    page: Page, app: ShinyAppProc, console_errors: list[str]
) -> None:
    """
    Rendering the dynamic UI again replaces the React input and the slider
    inside it. The old slider must be unbound (or Shiny reports a duplicate
    id) and the new one must be bound and send its value.
    """
    page.goto(app.url)

    slider = controller.InputSlider(page, "childSlider")
    slider_out = controller.OutputText(page, "childSliderOut")
    rerender = controller.InputActionButton(page, "rerender")

    slider_out.expect_value("Slider: 5")
    slider.set("8")
    slider_out.expect_value("Slider: 8")

    for _ in range(2):
        rerender.click()
        # The new slider starts from 5 again.
        slider_out.expect_value("Slider: 5")
        expect(page.locator("#childSlider")).to_have_count(1)
        expect(page.locator("#dynamicInput button")).to_have_count(1)
        expect(page.locator("#dynamicInput .irs-handle")).to_have_count(1)

        slider.set("3")
        slider_out.expect_value("Slider: 3")

    assert console_errors == []
