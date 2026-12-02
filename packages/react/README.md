# `@posit-dev/shiny-bindings-react`

This package contains helpers for creating custom input and output bindings using React components. Under the hood it renders the react components into the bound element (or, for the webcomponent helpers, into a custom element) and handles the communication between the two.

## Want to use plain webcomponents instead of React? See `@posit-dev/shiny-bindings-core`

## Installing

```bash
npm install @posit-dev/shiny-bindings-react
```

`react` and `react-dom` are peer dependencies, so install them yourself. React 18.2 and later and React 19 are supported.

## Importing/Using

```typescript
import { makeReactInput } from "@posit-dev/shiny-bindings-react";
```

## Props from the server

Every helper can read props from the server. They are the element's `data-*` attributes, named like `el.dataset` (`data-max-value` becomes `maxValue`). Values are always strings. In Python, htmltools writes `data_label="Hi"` as `data-label="Hi"`.

Input helpers pass them to `renderComp()` as `props`, next to `el`, the element itself. Output helpers pass `{ props, el }` as the second argument to `renderComp()`. The second type parameter, `P`, types the props; it defaults to `Record<string, string | undefined>`.

## Functions

### `makeReactInput()`

Convenience function for creating a custom input binding for a React component. Takes care of registering the input binding to Shiny.

Arguments:

- `name`: The name of the input binding to register with Shiny.
- `initialValue`: The initial value of the input. Either a value, or a function of `{ el, props }` that returns the starting value for one element.
- `renderComp`: A function that sets up the react component. It receives an object with:
  - `initialValue`: The initial value of the input.
  - `updateValue`: A function that should be called whenever the value of the input binding changes. The value should be passed as the first argument to the function.
  - `props`: The element's `data-*` attributes. See [Props from the server](#props-from-the-server).
  - `el`: The element the component renders into.
  - `children`: The element's server-rendered contents, or `null` when it has none. React would otherwise clear them, so place `children` in the component to show them. They are moved in as-is (not turned into React elements), and Shiny inputs and outputs inside them are bound.
- `priority`: Should the value be sent right away (`"immediate"`) or wait for the next event loop (`"deferred"`)? Typically left at the default of `"immediate"`.
- `selector` (Optional) A css selector for finding the element to render the input into in the UI. Defaults to selecting an element with the class of `name`. I.e. `.${name}`.

Example:

```typescript
makeReactInput<number>({
  name: "custom-react-input",
  initialValue: 0,
  renderComp: ({ initialValue, updateValue }) => (
    <MyInput value={initialValue} updateValue={updateValue} />
  ),
});
```

With props and children. The server sends `<div class="custom-react-input" data-label="Count" data-start="5">...</div>`:

```typescript
makeReactInput<number, { label?: string; start?: string }>({
  name: "custom-react-input",
  initialValue: ({ props }) => Number(props.start ?? 0),
  renderComp: ({ initialValue, updateValue, props, children }) => (
    <MyInput label={props.label} value={initialValue} updateValue={updateValue}>
      {children}
    </MyInput>
  ),
});
```

### `makeReactOutput()`

Make a custom Shiny output binding using a react component. Takes care of registering the output binding to Shiny.

Arguments:

- `name`: The name of the output binding to register with Shiny.
- `renderComp`: Function to render the react component given a provided value. This function will be re-rendered every time the value of the output binding changes. Arguments:
  - `payload`: The value of the output binding, or `null` when the server sends an empty value. Return `null` to clear the output.
  - `{ props, el }`: The element's `data-*` attributes (see [Props from the server](#props-from-the-server)) and the element itself.
- `selector` (Optional) A css selector for finding the element to render the output into in the UI. Defaults to selecting an element with the class of `name`. I.e. `.${name}`.

```typescript
makeReactOutput<{ value: string }>({
  name: "custom-react-output",
  renderComp: (payload) =>
    payload === null ? null : (
      <div>
        I am a react output with value: <strong>{payload.value}</strong>
      </div>
    ),
});
```

## Webcomponent helpers

### `makeReactInputWebcomponent()`

Convenience function for creating a custom input binding for a React component that lives in a custom element. Takes care of registering the custom element and the input binding to Shiny.

Arguments:

- `tagName`: The name of the custom element that will be used to render the React component.
- `initialValue`: The initial value of the input. Either a value, or a function of `{ el, props }` that returns the starting value for one element.
- `renderComp`: A function that sets up the react component. It receives an object with:
  - `initialValue`: The initial value of the input.
  - `onNewValue`: A function that should be called whenever the value of the input changes.
  - `props`, `el`, and `children`: The same as for [`makeReactInput()`](#makereactinput).
- `priority`: Should the value be sent right away (`"immediate"`) or wait for the next event loop (`"deferred"`)? Typically left at the default of `"immediate"`.

Example:

```typescript
// Generates a new input binding that renders the supplied react component
// into the root of the webcomponent.
makeReactInputWebcomponent({
  tagName: "react-demo",
  initialValue: "#fff",
  renderComp: ({ onNewValue }) => (
    <ColorPickerReact
      initialValue="#fff"
      onNewValue={(color) => onNewValue(color)}
    />
  ),
});
```

### `makeReactOutputWebComponent()`

Make a custom Shiny output binding using a react component. Takes care of registering the custom element and the output binding to Shiny. Renders the React component into a custom element, so the UI function just needs to return an htmltools `Tag` with the name of the custom element.

Arguments:

- `tagName`: The name of the custom element that will be used to render the React component.
- `renderComp`: A function that sets up the react component. Is a function that takes as an argument the payload sent over from the server. This is set by the user and can/should be typed to match the payload sent from the server on the TS side with the generic argument. The payload is `null` when the server sends an empty value. The second argument is `{ props, el }`, as for [`makeReactOutput()`](#makereactoutput). Ex.

```typescript
makeReactOutputWebComponent<{ value: number }>({
  tagName: "testing-output-comp",
  renderComp: (payload) => {
    if (payload === null) return null;
    return <div>My value is: {payload.value}</div>;
  },
});
```

## Development

To build the package locally run

```bash
npm run build
```

This runs `tsc` and generates the production code in the `dist` folder.

## Releasing

core and react are released together from GitHub Actions. See [`memory-bank/releasing.md`](https://github.com/posit-dev/shiny-bindings/blob/main/memory-bank/releasing.md).
