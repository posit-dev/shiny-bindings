from custom_component import (
    plain_output,
    webcomponent_input,
    webcomponent_output,
    render_custom_output,
    plain_input,
    react_output,
    react_input,
    react_webcomponent_output,
    react_webcomponent_input,
)

from shiny import App, Inputs, render, ui

app_ui = ui.page_fluid(
    # Shiny sends `null` to an output when its render function returns `None`.
    # Turn this on to check that each output clears itself.
    ui.input_switch("clear", "Return None from every output"),
    ui.card(
        ui.card_header("Plain"),
        plain_input("plainInput"),
        plain_output("plainOutput"),
    ),
    ui.card(
        ui.card_header("React"),
        react_input(
            "reactInput",
            ui.input_text("childText", "A Shiny input passed as a child"),
            ui.output_text("childTextOut"),
            label="Count from 10",
            value=10,
        ),
        react_output("reactOutput"),
    ),
    ui.card(
        ui.card_header("React webcomponents"),
        react_webcomponent_input(
            "reactWebcomponentInput",
            ui.tags.em("Plain HTML passed as a child"),
            label="Count from 100",
            value=100,
        ),
        react_webcomponent_output("reactWebcomponentOutput"),
    ),
    ui.card(
        # A second input for each React helper, with no children. Each one
        # starts from its own `value`, and stops at `max_value`.
        ui.card_header("More React inputs, each with its own props"),
        react_input("reactInputMax", label="Count from 5 to 6", value=5, max_value=6),
        react_webcomponent_input(
            "reactWebcomponentInputMax",
            label="Count from 7 to 8",
            value=7,
            max_value=8,
        ),
        ui.output_text("moreReactOut"),
    ),
    ui.card(
        ui.card_header("React webcomponent in dynamic UI"),
        ui.input_action_button("rerender", "Render the dynamic UI again"),
        ui.output_ui("dynamicUi"),
        ui.output_text("childSliderOut"),
    ),
    ui.card(
        ui.card_header("Webcomponents"),
        webcomponent_input("webcomponentInput"),
        webcomponent_output("webcomponentOutput"),
    ),
)


def server(input: Inputs):
    @render_custom_output
    def plainOutput():
        if input.clear():
            return None
        return input.plainInput()

    @render_custom_output
    def reactOutput():
        if input.clear():
            return None
        return input.reactInput()

    @render.text
    def moreReactOut():
        return (
            f"{input.reactInputMax()} and {input.reactWebcomponentInputMax()}"
        )

    @render.text
    def childTextOut():
        return f"You typed: {input.childText()}"

    # A slider needs Shiny's initialize step. Inside dynamic UI, the React
    # helper is the only thing that runs it for children.
    @render.ui
    def dynamicUi():
        # Clicking "rerender" replaces this UI. Shiny must unbind the old
        # slider and bind the new one.
        input.rerender()
        return react_webcomponent_input(
            "dynamicInput",
            ui.input_slider("childSlider", "A slider passed as a child", 0, 10, 5),
            label="Count from 0",
        )

    @render.text
    def childSliderOut():
        return f"Slider: {input.childSlider()}"

    @render_custom_output
    def reactWebcomponentOutput():
        if input.clear():
            return None
        return input.reactWebcomponentInput()

    @render_custom_output
    def webcomponentOutput():
        if input.clear():
            return None
        return input.webcomponentInput()


app = App(app_ui, server)
