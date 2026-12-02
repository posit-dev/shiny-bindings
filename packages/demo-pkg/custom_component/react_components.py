import json

from htmltools import Tag

from shiny.module import resolve_id

from .custom_component import custom_component_deps


def react_input(id: str, label: str = "React", value: int = 0):
    """
    A shiny input to demo makeReactInput().

    `label` and `value` are sent to the React component as props, through the
    JSON in the `data-props` attribute.
    """
    return Tag(
        "div",
        {
            "class": "custom-react-input",
            "data-props": json.dumps({"label": label, "value": value}),
        },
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


def react_webcomponent_input(id: str, label: str = "React", value: int = 0):
    """
    A shiny input to demo makeReactInputWebcomponent().

    `label` and `value` are sent to the React component as props, through the
    JSON in the `data-props` attribute.
    """
    return Tag(
        "react-webcomponent-input",
        {"data-props": json.dumps({"label": label, "value": value})},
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
