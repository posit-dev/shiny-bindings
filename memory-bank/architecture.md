---
title: "Architecture"
description: "The packages, the four binding helper styles, how each one registers with Shiny, and how values flow between the browser and the server. Read before changing any helper in packages/core or packages/react."
---

# Architecture

## Packages

| Package | Path | npm name | Published |
|---|---|---|---|
| core | `packages/core/` | `@posit-dev/shiny-bindings-core` | yes |
| react | `packages/react/` | `@posit-dev/shiny-bindings-react` | yes |
| demo | `packages/demo-pkg/` | `custom-component-pkg-template` | no |

The root `package.json` declares `workspaces: ["packages/*"]`, so
`npm ci` at the root links each package into `node_modules/@posit-dev/`.
react imports `@posit-dev/shiny-bindings-core` through that link, which
resolves to `packages/core/dist/` (`main` / `types` in core's
`package.json`). Build core first.

Both published packages compile with plain `tsc` (`src/` -> `dist/`, ES
modules, `.d.ts` + source maps). There is no bundler for them; the demo
uses esbuild.

## Helper styles

Every helper creates a subclass of `Shiny.InputBinding` or
`Shiny.OutputBinding` and registers one instance of it. They differ in how
the DOM element is found and who owns the value.

| Helper | File | Finds elements by | Registered as |
|---|---|---|---|
| `makeInputBinding()` | `core/src/makeInputBinding.ts` | `selector` (default `.${name}`) | `${name}-Binding` |
| `makeOutputBinding()` | `core/src/makeOutputBinding.ts` | `selector` (default `.${name}`) | `${name}-Binding` |
| `makeInputBindingWebComponent()` | `core/src/makeInputBindingWebComponent.ts` | tag name | `${tagName}-Binding` |
| `makeOutputBindingWebComponent()` | `core/src/makeOutputBindingWebComponent.ts` | tag name | `${tagName}-Binding` |
| `makeReactInput()` | `react/src/makeReactInput.ts` | wraps `makeInputBinding()` | `${name}-Binding` |
| `makeReactOutput()` | `react/src/makeReactOutput.ts` | wraps `makeOutputBinding()` | `${name}-Binding` |
| `makeReactInputWebcomponent()` | `react/src/makeReactInputWebcomponent.ts` | wraps `makeInputBindingWebComponent()` | `${tagName}-Binding` |
| `makeReactOutputWebComponent()` | `react/src/makeReactOutputWebComponent.ts` | wraps `makeOutputBindingWebComponent()` | `${tagName}-Binding` |

Note the file and export casing: `makeReactInputWebcomponent` (lowercase
`c`) vs `makeReactOutputWebComponent`.

### Plain (selector) bindings

- **Input**: `setup(el, updateValue)` runs once per element, from the
  binding's `subscribe()`. The binding keeps the latest value in a
  `WeakMap<HTMLElement, T>`; `getValue()` returns it, or `null` before the
  first `updateValue()`. `updateValue(x, allowDeferred)` stores `x` and
  calls Shiny's subscribe callback. Subscribing to an element twice throws.
  `unsubscribe()` drops the stored value.
- **Output**: `setup(el)` runs lazily on the first `renderValue()` for that
  element and returns `{ onNewValue }`. The callbacks are cached in a
  `WeakMap`, so later values reuse them.

### Web component bindings

The custom element owns the value. The binding only connects it to Shiny.

- **Input**: the element implements `CustomElementInput<T>` (`id`,
  `value`, `notifyBindingOfChange(allowDeferred?)`). `subscribe()` replaces
  `notifyBindingOfChange` with a function that calls Shiny's callback;
  `unsubscribe()` replaces it with a no-op. `getValue()` reads `el.value`.
  `opts.type` becomes the binding's `getType()`, which picks a server-side
  input handler.
- **Output**: the element implements `CustomElementOutput<T>`
  (`onNewValue(x)`); `renderValue()` calls it.
- Both call `customElements.define(tagName, el)` unless
  `opts.registerElement` is `false`. Each option has its own default, so
  passing only `{ type: "x" }` still registers the element.

### React bindings

- `makeReactInput()` calls `updateValue(initialValue)` during `setup`, then
  `createRoot(el).render(renderComp({ initialValue, updateValue }))`.
  `priority: "deferred"` maps to `allowDeferred = true`.
- `makeReactOutput()` creates one React root per element in `setup` and
  calls `root.render(renderComp(payload))` on each value.
- `makeReactInputWebcomponent()` defines an `HTMLElement` subclass that
  renders into itself in its first `connectedCallback()`, and passes it to
  `makeInputBindingWebComponent()`. Its `renderComp` receives
  `{ initialValue, onNewValue }`, not `updateValue`.
- `makeReactOutputWebComponent()` defines an `HTMLElement` subclass that
  creates its React root on the first value, and passes it to
  `makeOutputBindingWebComponent()`.
- Props from the server: all four React helpers copy the element's
  `data-*` attributes into `props` (`readProps()` in `react/src/utils.ts`,
  a copy of `el.dataset`). Values are strings; there is no JSON step, so
  Python authors only write `data_label=...` keyword arguments. Input `renderComp`s get `{ ..., props, el }`; output
  `renderComp`s get `(payload, { props, el })`. Props are read once, when
  the element is set up. Input `initialValue` may be a function of
  `{ el, props }` (`resolveInitialValue()`). A function is always called,
  never used as the value. Shiny input values are JSON, so a value can't
  be a function anyway.
- Children from the server (inputs only): React clears the element on its
  first render, so `takeChildNodes()` (`react/src/children.ts`) removes
  the child nodes before `createRoot()`. `domChildren()` hands them to
  `renderComp` as `children`: a `display: contents` wrapper that moves the
  nodes back in a layout effect, then calls `Shiny.initializeInputs()` and
  `Shiny.bindAll()` on it (`unbindAll()` on cleanup). `children` is `null`
  when the nodes are only whitespace and comments. Whether the two Shiny
  calls do anything depends on when the nodes were taken out:
  - `makeReactInput()`: `setup` runs inside Shiny's bind, after Shiny has
    initialized the children and bound the ones whose bindings come first
    (all built-in ones). The calls pick up the rest and make Shiny check
    again which outputs are hidden.
  - `makeReactInputWebcomponent()` at page load: the element is set up
    before Shiny starts, so the methods are unset and the calls are
    skipped. Shiny finds the nodes when it starts.
  - `makeReactInputWebcomponent()` in dynamic UI: the element takes its
    children out as soon as Shiny inserts the HTML, before Shiny looks
    inside it. The calls are the only thing that initializes and binds
    the children.
- Each element gets exactly one React root. Calling `createRoot()` again on
  the same element is a React error and throws away component state, so
  keep the root and call `root.render()` for later values.

## Running without Shiny

`core/src/utils.ts` exports `Shiny = window.Shiny`, which is `undefined` in
pages without Shiny (for example a static Quarto document). Every core
helper returns early when it is missing, so a bundle that registers
bindings can load anywhere. New helpers should import `Shiny` from
`utils` (or wrap a core helper) rather than use the global `Shiny`, which
throws a `ReferenceError` when Shiny is missing.

## The `null` payload

Shiny sends `null` to `renderValue()` when a render function returns an
empty value (for example `None` in Python). Output callbacks are typed
`T | null` and get `null` as is; they should clear the output. See
`news.md` and posit-dev/shiny-bindings#12.

## Types for Shiny

`@types/rstudio-shiny` is a dev dependency of core and react. It is an npm
alias, `npm:@posit/shiny@^1.11.1`: Shiny publishes its types as
`@posit/shiny`, and the alias keeps them in `node_modules/@types/`. npm may
lag Shiny's GitHub tags (1.11.1 was the newest on npm when 1.15.0 was
tagged); our code only uses the long-stable binding classes, so that's fine.
TypeScript loads every package in `node_modules/@types/` by default, which
types the `window.Shiny`, `JQuery`, and `$` globals while building. Each
package that uses `window.Shiny` must list it; don't rely on another
workspace's copy being hoisted.

Users don't get these types. The published `.d.ts` files must not need them
(`npm run check-pack` checks this with `skipLibCheck` off), so internal
values typed with them, like `Shiny` in `core/src/utils.ts`, are marked
`@internal` and left out by `stripInternal`.
