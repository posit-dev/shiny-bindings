from __future__ import annotations

import json
from typing import Any

from htmltools import Tag

from shiny.module import resolve_id

from .custom_component import custom_component_deps


def _props_attr(props: dict[str, Any] | None) -> dict[str, str]:
    """
    Turn a props dict into the `data-props` attribute the React helpers read.
    """
    if not props:
        return {}
    return {"data-props": json.dumps(props)}


def react_input(id: str, props: dict[str, Any] | None = None):
    """
    A shiny input to demo makeReactInput().

    `props` is sent to the React component as its `props`. This demo reads
    `label` and `value` from it.
    """
    return Tag(
        "div",
        {"class": "custom-react-input", **_props_attr(props)},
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


def react_webcomponent_input(id: str, props: dict[str, Any] | None = None):
    """
    A shiny input to demo makeReactInputWebcomponent().

    `props` is sent to the React component as its `props`. This demo reads
    `label` and `value` from it.
    """
    return Tag(
        "react-webcomponent-input",
        _props_attr(props),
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
