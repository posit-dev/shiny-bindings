import {
  makeReactInput,
  makeReactInputWebcomponent,
  makeReactOutput,
  makeReactOutputWebComponent,
} from "@posit-dev/shiny-bindings-react";
import React from "react";

type Payload = { value: number };

makeReactOutput<Payload>({
  name: "custom-react-output",
  renderComp: (payload) => {
    if (payload === null) return null;
    return (
      <div
        style={{
          border: "1px solid black",
          padding: "1rem",
        }}
      >
        I am a react output with value: <strong>{payload.value}</strong>
      </div>
    );
  },
});

/** Props sent from Python as `data-*` attributes. Values are strings. */
/** `maxValue` comes from `data-max-value`, named like `el.dataset`. */
type InputProps = { label?: string; value?: string; maxValue?: string };

/** The highest count, or `undefined` when there is none. */
function maxOf(props: InputProps): number | undefined {
  return props.maxValue === undefined ? undefined : Number(props.maxValue);
}

makeReactInput<number, InputProps>({
  name: "custom-react-input",
  initialValue: ({ props }) => Number(props.value ?? 0),
  renderComp: ({ initialValue, updateValue, props, children }) => (
    <MyInput
      label={props.label ?? "React"}
      value={initialValue}
      max={maxOf(props)}
      updateValue={updateValue}
    >
      {children}
    </MyInput>
  ),
});

function MyInput({
  label,
  value,
  max,
  updateValue,
  children,
}: {
  label: string;
  value: number;
  max?: number;
  updateValue: (val: number) => void;
  children?: React.ReactNode;
}) {
  const [val, setVal] = React.useState(value);

  return (
    <>
      <button
        disabled={max !== undefined && val >= max}
        onClick={() => {
          const newVal = val + 1;
          setVal(newVal);
          updateValue(newVal);
        }}
      >
        {label}
      </button>
      {children}
    </>
  );
}

makeReactInputWebcomponent<number, InputProps>({
  tagName: "react-webcomponent-input",
  initialValue: ({ props }) => Number(props.value ?? 0),
  renderComp: ({ initialValue, onNewValue, props, children }) => (
    <MyInput
      label={props.label ?? "React"}
      value={initialValue}
      max={maxOf(props)}
      updateValue={onNewValue}
    >
      {children}
    </MyInput>
  ),
});

makeReactOutputWebComponent<Payload>({
  tagName: "react-webcomponent-output",
  renderComp: (payload) => <MyWebComponentOutput payload={payload} />,
});

/**
 * Counts its own renders in a ref. The count only keeps going up if the
 * output reuses one React root; a new root for each value resets it to 1.
 */
function MyWebComponentOutput({ payload }: { payload: Payload | null }) {
  const renderCount = React.useRef(0);
  renderCount.current += 1;

  if (payload === null) return null;
  return (
    <div
      style={{
        border: "1px solid black",
        padding: "1rem",
      }}
    >
      I am a react webcomponent output with value:{" "}
      <strong>{payload.value}</strong> (render {renderCount.current})
    </div>
  );
}
