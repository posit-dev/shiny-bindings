// Uses every export of both packages, the way a user's extension would.
// `check-pack.sh` type-checks and bundles this file against the packed
// tarballs, not the workspace sources.
import {
  makeInputBinding,
  makeInputBindingWebComponent,
  makeOutputBinding,
  makeOutputBindingWebComponent,
  type CustomElementInput,
  type CustomElementOutput,
} from "@posit-dev/shiny-bindings-core";
import {
  makeReactInput,
  makeReactInputWebcomponent,
  makeReactOutput,
  makeReactOutputWebComponent,
  type InitialValue,
  type Props,
} from "@posit-dev/shiny-bindings-react";
import React from "react";

type Payload = { value: number };

makeInputBinding<number>({
  name: "pack-input",
  setup: (_el, updateValue) => updateValue(0),
});

makeOutputBinding<Payload>({
  name: "pack-output",
  setup: (el) => ({
    onNewValue: (x) => {
      el.textContent = x === null ? "" : String(x.value);
    },
  }),
});

class PackInput extends HTMLElement implements CustomElementInput<number> {
  value = 0;
  notifyBindingOfChange: (allowDeferred?: boolean) => void = () => {};
}
makeInputBindingWebComponent<number>("pack-wc-input", PackInput);

class PackOutput extends HTMLElement implements CustomElementOutput<Payload> {
  onNewValue(x: Payload | null) {
    this.textContent = x === null ? "" : String(x.value);
  }
}
makeOutputBindingWebComponent<Payload>("pack-wc-output", PackOutput);

const start: InitialValue<number, Props> = ({ props }) =>
  Number(props.value ?? 0);

makeReactInput<number>({
  name: "pack-react-input",
  initialValue: start,
  renderComp: ({ initialValue, updateValue, children }) => (
    <button onClick={() => updateValue(initialValue + 1)}>{children}</button>
  ),
});

makeReactInputWebcomponent<number>({
  tagName: "pack-react-wc-input",
  initialValue: 0,
  renderComp: ({ onNewValue }) => <button onClick={() => onNewValue(1)} />,
});

makeReactOutput<Payload>({
  name: "pack-react-output",
  renderComp: (x) => (x === null ? null : <span>{x.value}</span>),
});

makeReactOutputWebComponent<Payload>({
  tagName: "pack-react-wc-output",
  renderComp: (x, { props }) =>
    x === null ? null : <span title={props.label}>{x.value}</span>,
});
