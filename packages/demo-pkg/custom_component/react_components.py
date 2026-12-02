from htmltools import Tag

from shiny.module import resolve_id

from .custom_component import custom_component_deps


def react_input(id: str):
    """
    A shiny input to demo makeReactInput().
    """
    return Tag(
        "div",
        {"class": "custom-react-input"},
        custom_component_deps,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
    )


def react_output(id: str):
    """
    A shiny output to demo makeReactOutput().
    """
    return Tag(
        "div",
        {"class": "custom-react-output"},
        custom_component_deps,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
    )


def react_webcomponent_input(id: str):
    """
    A shiny input to demo makeReactInputWebcomponent().
    """
    return Tag(
        "react-webcomponent-input",
        custom_component_deps,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
    )


def react_webcomponent_output(id: str):
    """
    A shiny output to demo makeReactOutputWebComponent().
    """
    return Tag(
        "react-webcomponent-output",
        custom_component_deps,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
    )
