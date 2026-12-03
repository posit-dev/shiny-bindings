"""
Browser tests for how the helpers register with Shiny and the browser:
binding names, custom elements, input types, moving an element, and loading
the bundle on a page without Shiny.

Some checks read Shiny's private state (`bindingNames`, `$inputValues`).
Shiny can change these in any release; if one of these tests breaks after a
Shiny update, check those names first.
"""

from __future__ import annotations

from pathlib import Path

from playwright.sync_api import Page, expect
from shiny.playwright import controller
from shiny.pytest import create_app_fixture
from shiny.run import ShinyAppProc

app = create_app_fixture(Path(__file__).parent.parent / "example-app" / "app.py")

BUNDLE = (
    Path(__file__).parent.parent / "custom_component" / "distjs" / "index.js"
)


def test_bindings_are_registered_by_name(
    page: Page, app: ShinyAppProc, console_errors: list[str]
) -> None:
    """Every helper registers its binding as `<name or tagName>-Binding`."""
    page.goto(app.url)
    expect(page.locator("#plainInput button")).to_have_count(1)

    def names(registry: str) -> list[str]:
        return page.evaluate(
            f"Object.keys(window.Shiny.{registry}.bindingNames)"
        )

    assert set(names("inputBindings")) >= {
        "custom-component-input-Binding",
        "custom-react-input-Binding",
        "react-webcomponent-input-Binding",
        "webcomponent-input-Binding",
    }
    assert set(names("outputBindings")) >= {
        "custom-component-simple-Binding",
        "custom-react-output-Binding",
        "react-webcomponent-output-Binding",
        "webcomponent-output-Binding",
    }

    assert console_errors == []


def test_web_component_input_is_defined_and_sends_its_type(
    page: Page, app: ShinyAppProc, console_errors: list[str]
) -> None:
    """
    The demo passes `{ type }` without `registerElement`. The element must
    still be defined, and Shiny must send the value with that type.
    """
    page.goto(app.url)

    for tag in [
        "webcomponent-input",
        "webcomponent-output",
        "react-webcomponent-input",
        "react-webcomponent-output",
    ]:
        assert page.evaluate(f"!!customElements.get('{tag}')"), tag

    page.locator("#webcomponentInput button").click()
    output = controller.OutputUi(page, "webcomponentOutput")
    expect(output.loc.locator("strong")).to_have_text("1")

    sent = page.evaluate("Object.keys(window.Shiny.shinyapp.$inputValues)")
    assert "webcomponentInput:custom_component.count" in sent

    assert console_errors == []


def test_moved_react_webcomponent_input_keeps_working(
    page: Page, app: ShinyAppProc, console_errors: list[str]
) -> None:
    """
    Moving a custom element runs its `connectedCallback()` again. The React
    input must not make a second React root, and must keep its state.
    """
    page.goto(app.url)

    button = page.locator("#reactWebcomponentInput button")
    value = controller.OutputUi(page, "reactWebcomponentOutput").loc.locator(
        "strong"
    )

    button.click()
    expect(value).to_have_text("101")

    page.evaluate(
        """() => {
          const el = document.getElementById("reactWebcomponentInput");
          document.body.prepend(el);
        }"""
    )
    expect(page.locator("body > #reactWebcomponentInput")).to_have_count(1)
    expect(button).to_have_count(1)

    button.click()
    expect(value).to_have_text("102")

    assert console_errors == []


def test_bundle_loads_without_shiny(
    page: Page, tmp_path: Path, console_errors: list[str]
) -> None:
    """
    Pages without Shiny (such as a static Quarto document) can load the
    bundle. The helpers must do nothing rather than throw, including the
    custom elements, which still run their `connectedCallback()`.
    """
    html = tmp_path / "index.html"
    html.write_text(
        f'<!doctype html><script src="{BUNDLE.as_uri()}"></script>'
        "<webcomponent-input></webcomponent-input>"
        "<webcomponent-output></webcomponent-output>"
        "<react-webcomponent-input></react-webcomponent-input>"
        "<react-webcomponent-output></react-webcomponent-output>"
        "<p>loaded</p>"
    )
    page.goto(html.as_uri())
    expect(page.locator("p")).to_have_text("loaded")
    assert page.evaluate("typeof window.Shiny") == "undefined"

    assert console_errors == []
