from htmltools import Tag

from shiny.module import resolve_id

from .custom_component import custom_component_deps


def react_input(id: str, label: str = "React", value: int = 0):
    """
    A shiny input to demo makeReactInput().

    `label` and `value` reach the React component as `props.label` and
    `props.value`, through `data-*` attributes. Like all attributes, they
    arrive as strings.
    """
    return Tag(
        "div",
        {"class": "custom-react-input"},
        custom_component_deps,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
        data_label=label,
        data_value=value,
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

    `label` and `value` reach the React component as `props.label` and
    `props.value`, through `data-*` attributes. Like all attributes, they
    arrive as strings.
    """
    return Tag(
        "react-webcomponent-input",
        custom_component_deps,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
        data_label=label,
        data_value=value,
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
