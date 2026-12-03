from shiny.module import resolve_id
from .custom_component import custom_component_deps
from htmltools import Tag
from shiny.input_handler import input_handlers


# The web component input sends its value with this type (see the `type`
# option in srcts/webcomponents.ts). Shiny errors on a type with no handler.
@input_handlers.add("custom_component.count")
def _(value: int, name: str, session: object) -> int:
    return int(value)


def webcomponent_input(id: str):
    """
    A shiny input.
    """
    return Tag(
        "webcomponent-input",
        custom_component_deps,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
    )


def webcomponent_output(id: str):
    """
    A shiny output.
    """
    return Tag(
        "webcomponent-output",
        custom_component_deps,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
    )
