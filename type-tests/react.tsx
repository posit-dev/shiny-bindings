// Type tests for @posit-dev/shiny-bindings-react. `npm run type-tests` passes
// when every line compiles, and every `@ts-expect-error` line has an error.
import {
  makeReactInput,
  makeReactInputWebcomponent,
  makeReactOutput,
  makeReactOutputWebComponent,
  type InitialValue,
  type Props,
} from "@posit-dev/shiny-bindings-react";
import React, { type ReactNode } from "react";

type Payload = { value: number };

// Output payloads can be null.
makeReactOutput<Payload>({
  name: "null-checked",
  renderComp: (x) => (x === null ? null : <span>{x.value}</span>),
});

makeReactOutput<Payload>({
  name: "not-null-checked",
  // @ts-expect-error `x` can be null.
  renderComp: (x) => <span>{x.value}</span>,
});

makeReactOutputWebComponent<Payload>({
  tagName: "not-null-checked-wc",
  // @ts-expect-error `x` can be null.
  renderComp: (x) => <span>{x.value}</span>,
});

// Props default to strings that may be missing.
makeReactOutput<Payload>({
  name: "default-props",
  renderComp: (x, { props, el }) => {
    const label: string | undefined = props.anything;
    const node: HTMLElement = el;
    // @ts-expect-error A prop may be missing.
    const sure: string = props.anything;
    void [label, node, sure];
    return x === null ? null : <span>{x.value}</span>;
  },
});

// A second type parameter types the props.
type MyProps = { label?: string };

makeReactOutputWebComponent<Payload, MyProps>({
  tagName: "typed-props",
  renderComp: (x, { props }) => {
    const label: string | undefined = props.label;
    // @ts-expect-error `other` is not one of MyProps.
    void props.other;
    return x === null ? null : <span title={label}>{x.value}</span>;
  },
});

// `initialValue` is either a value or a function of `{ el, props }`.
makeReactInput<number>({
  name: "fixed-start",
  initialValue: 0,
  renderComp: () => null,
});

makeReactInput<number, MyProps>({
  name: "start-from-props",
  initialValue: ({ el, props }) => Number(props.label ?? el.id.length),
  renderComp: ({ initialValue, updateValue, props, el, children }) => {
    const start: number = initialValue;
    const label: string | undefined = props.label;
    const node: HTMLElement = el;
    const kids: ReactNode = children;
    void [start, label, node];
    return <button onClick={() => updateValue(start + 1)}>{kids}</button>;
  },
});

makeReactInput<number>({
  name: "wrong-start",
  // @ts-expect-error The start value must be a number.
  initialValue: "0",
  renderComp: () => null,
});

makeReactInputWebcomponent<number>({
  tagName: "wrong-update",
  initialValue: 0,
  renderComp: ({ onNewValue }) => (
    // @ts-expect-error The new value must be a number.
    <button onClick={() => onNewValue("1")} />
  ),
});

makeReactInputWebcomponent<number>({
  tagName: "deferred",
  initialValue: 0,
  priority: "deferred",
  renderComp: () => null,
});

makeReactInputWebcomponent<number>({
  tagName: "bad-priority",
  initialValue: 0,
  // @ts-expect-error Only "immediate" and "deferred" are allowed.
  priority: "later",
  renderComp: () => null,
});

// The exported helper types.
const start: InitialValue<number, Props> = ({ props }) =>
  Number(props.value ?? 0);
void start;
