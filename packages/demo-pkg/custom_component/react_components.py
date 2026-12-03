from __future__ import annotations

from htmltools import Tag, TagChild

from shiny.module import resolve_id

from .custom_component import custom_component_deps


def react_input(
    id: str,
    *children: TagChild,
    label: str = "React",
    value: int = 0,
    max_value: int | None = None,
):
    """
    A shiny input to demo makeReactInput().

    `label`, `value`, and `max_value` reach the React component as
    `props.label`, `props.value`, and `props.maxValue`, through `data-*`
    attributes. Like all attributes, they arrive as strings. When
    `max_value` is set, the button stops at that count. `children` are
    placed inside the tag; the React component receives them as `children`.
    """
    return Tag(
        "div",
        {"class": "custom-react-input"},
        custom_component_deps,
        *children,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
        data_label=label,
        data_value=value,
        data_max_value=max_value,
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


def react_webcomponent_input(
    id: str,
    *children: TagChild,
    label: str = "React",
    value: int = 0,
    max_value: int | None = None,
):
    """
    A shiny input to demo makeReactInputWebcomponent().

    `label`, `value`, and `max_value` reach the React component as
    `props.label`, `props.value`, and `props.maxValue`, through `data-*`
    attributes. Like all attributes, they arrive as strings. When
    `max_value` is set, the button stops at that count. `children` are
    placed inside the tag; the React component receives them as `children`.
    """
    return Tag(
        "react-webcomponent-input",
        custom_component_deps,
        *children,
        # Use resolve_id so that our component will work in a module
        id=resolve_id(id),
        data_label=label,
        data_value=value,
        data_max_value=max_value,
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
