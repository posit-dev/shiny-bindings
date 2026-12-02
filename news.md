# Unreleased

- The React helpers can now get props from the server. `renderComp()` receives the element's `data-*` attributes as `props` (strings, named like `el.dataset`), along with `el`, the element itself. In Python, htmltools writes `data_label="Hi"` as `data-label="Hi"`. Inputs get them in their argument object; outputs get `{ props, el }` as a second argument. A second type parameter, `P`, types the props. `initialValue` can also be a function of `{ el, props }`, so each input can start from its own value. (#8, #21)
- The React helpers can now get props from the server. Put a JSON object in the element's `data-props` attribute (in Python, `json.dumps(...)`), and `renderComp()` receives it as `props`, along with `el`, the element itself. Inputs get them in their argument object; outputs get `{ props, el }` as a second argument. A second type parameter, `P`, types the props. `initialValue` can also be a function of `{ el, props }`, so each input can start from its own value. (#8, #21)
- The React helpers can now get props from the server. Put a JSON object in the element's `data-props` attribute (in Python, `json.dumps(...)`), and `renderComp()` receives it as `props`, along with `el`, the element itself. Inputs get them in their argument object; outputs get `{ props, el }` as a second argument. A second type parameter, `P`, types the props. `initialValue` can also be a function of `{ el, props }`, so each input can start from its own value. (#8)
- `@posit-dev/shiny-bindings-react` now supports React 19. Its `react`, `react-dom`, and `@types/react` peer dependencies accept `^18.2.0 || ^19.0.0`. (#10, #24)
- Output callbacks (`onNewValue()` and `renderComp()`) are now typed to receive `T | null`. Shiny sends `null` when a render function returns an empty value (for example, `None`), and code that reads the payload without a check throws. This was already true at runtime; the types now say so, so TypeScript flags the missing check. Handle `null` by clearing the output. (#5, #11)
- `@posit-dev/shiny-bindings-react` now requires `@posit-dev/shiny-bindings-core` `^0.1.0` instead of any version, so an old core left in `node_modules` is no longer reused. (#3)
- `makeReactOutputWebComponent()` no longer throws when Shiny isn't on the page, keeps one React root per element (so component state survives new values), and registers its binding as `${tagName}-Binding` like the other helpers. (#14, #17)
- `makeReactInputWebcomponent()` no longer creates a second React root when its element is moved. (#14, #17)
- `makeInputBindingWebComponent()` and `makeOutputBindingWebComponent()` now register the custom element when `opts` is passed without `registerElement`. (#14, #17)
- `@posit-dev/shiny-bindings-react` no longer installs its own copy of React or TypeScript. `react` and `react-dom` are peer dependencies only, and `@types/react` is an optional peer dependency. (#14, #17)

# 0.0.3

- Updated the syntax for `makeOutputBinding()` to match that of `makeInputBinding()`. Now both can register the custom element directly making the usage more compact than before.
