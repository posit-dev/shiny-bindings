---
title: "Demo Package and Testing"
description: "How packages/demo-pkg wires every helper into a Shiny for Python app, its Playwright browser tests, and how to check a change by hand. Read before changing a helper or the demo."
---

# Demo Package and Testing

`packages/demo-pkg/` is the way to see a change work in a real Shiny app.
Its browser tests in `tests/` are the repo's main automated tests.

## Layout

```
packages/demo-pkg/
  srcts/
    index.ts               # imports the three files below
    plain-bindings.ts      # makeInputBinding / makeOutputBinding
    react-components.tsx   # makeReactInput / makeReactOutput, and the
                           # React webcomponent helpers
    webcomponents.ts       # lit elements + makeInput/OutputBindingWebComponent
  custom_component/        # Python package (pyproject.toml at demo-pkg root)
    custom_component.py    # HTMLDependency pointing at distjs/index.js
    plain_components.py    # div.custom-component-* UI functions
    react_components.py    # div.custom-react-* and
                           # <react-webcomponent-*> UI functions
    webcomponents.py       # <webcomponent-input> / <webcomponent-output>
    render_custom_output.py# Renderer that sends {"value": int}
    distjs/index.js        # esbuild output, committed to git
  example-app/app.py       # one card per style, each input feeds its output;
                           # a switch makes every output return None
  tests/test_example_app.py# Playwright browser tests for example-app
  tests/test_registration.py# binding names, custom elements, moved
                           # elements, and a page without Shiny
  tests/conftest.py        # `console_errors` fixture shared by the tests
```

The class names and tag names in the Python UI functions must match the
`name` / `tagName` passed to the TypeScript helpers. The payload sent by
`render_custom_output` (`{"value": int}`) must match the `T` in the
TypeScript output helpers.

`distjs/index.js` is committed. Rebuild it when a helper or `srcts/`
changes, so the Python package works without a JS build.

## Running the demo

```bash
# from the repo root
npm ci
npm run build             # core, then react

cd packages/demo-pkg
npm run install-pkg        # pip install -e . (use a virtualenv)
npm run watch              # esbuild --watch into distjs/
shiny run --reload example-app/app.py
```

In another terminal, `npm run watch -w packages/core` rebuilds core on
change; esbuild then picks up the new `dist/`.

## Browser tests

```bash
# from the repo root, after building the demo bundle
uv venv                    # .venv at the repo root
uv pip install -e "packages/demo-pkg[test]"
uv run playwright install chromium
uv run pytest packages/demo-pkg
```

CI sets up Python the same way posit-dev/py-shiny's
`.github/py-shiny/setup` action does: `astral-sh/setup-uv` installs Python
and creates and activates a venv. That action can't be reused directly,
because it runs py-shiny's own `make` targets.

The tests use pytest-playwright and Shiny's test helpers:
`shiny.pytest.create_app_fixture` starts `example-app/app.py`, and
`shiny.playwright.controller.OutputUi` finds each output by id. Shiny has
no controllers for custom inputs, so the tests find buttons with
`page.locator("#<id> button")`, which also reaches into a web component's
shadow root. The tests check:

- For each card (Plain, React, React webcomponents, Webcomponents),
  clicking the input changes the output's count.
- The React webcomponent render count keeps going up, which shows the
  output reuses one React root.
- Each output clears when its render function returns `None`, and shows
  the value again afterwards. The "Return None from every output" switch
  at the top of the app turns this on (`controller.InputSwitch`). The
  React webcomponent render count keeps going up across it.
- A second input for each React helper starts from its own `value`, and
  `data-max-value` arrives as `props.maxValue` (the button stops there).
  These inputs have no children, so no `display: contents` wrapper is
  rendered; the inputs with children get one.
- Children passed to the React inputs are shown, and a Shiny input and
  output among them work.
- A slider passed as a child of a React webcomponent input inside
  `ui.output_ui()` gets its handle. Only the React helper runs Shiny's
  initialize step in that case.
- Every helper registers its binding as `<name or tagName>-Binding`, and
  every custom element is defined.
- The web component input passes `{ type }` without `registerElement`. The
  element is still defined, and its value reaches the server with that
  type (Shiny's input name becomes `id:type`). The Python side reads it
  with an input handler in `custom_component/webcomponents.py`.
- Moving the React webcomponent input in the page (which runs
  `connectedCallback()` again) keeps one React root and its count.
- The bundle loads on a plain HTML page without Shiny with no errors.
- Clicking "Render the dynamic UI again" replaces the React input and its
  slider. There is one `#childSlider` afterwards (the old one was unbound),
  and the new slider sends its value.
- The browser console has no errors or uncaught exceptions. This catches
  React failures such as "Invalid hook call".

The app loads the committed `custom_component/distjs/index.js`, so rebuild
it before running the tests. In CI, each React job rebuilds it first, so
the tests run against that job's React version.

## Type checking

`npm run build` in the demo runs esbuild, which strips types without
checking them. To type-check, run `npm run type-check` from the root
(`tsc --noEmit -p packages/demo-pkg`). It covers `srcts/**/*.ts` and
`srcts/**/*.tsx`. CI runs it, and also fails if the committed
`distjs/index.js` doesn't match a fresh esbuild build.

`type-tests/` at the repo root checks the public types of both packages
(`npm run type-tests`). Lines that must not compile are marked with
`// @ts-expect-error`; tsc fails if such a line has no error. For example,
an output callback that reads its payload without a `null` check must fail.

## React versions

The react package supports React 18 and 19 (see its `peerDependencies`).
The lockfile and the committed bundle use React 19. CI builds,
type-checks, and bundles the demo once per React major, but only the
React 19 job checks that the committed bundle is current. The React 19
job uses the lockfile. The other jobs set the React versions in
`packages/react` and `packages/demo-pkg`, delete `package-lock.json` and
`node_modules`, and run `npm install`. To try React 18 locally, run the
"Use React" step from `.github/workflows/build.yaml` with `REACT=^18.0.0`,
then restore with `git checkout package-lock.json packages/*/package.json`
and `npm ci`.

When changing React versions, set them in both workspaces before running
one `npm install`, and check `npm ls react` shows a single copy. Don't
install React with `npm install react@<version> -w <workspace>` one
workspace at a time. npm then puts a separate copy of React in each
workspace's `node_modules`, the demo bundles both, and the page fails with
"Invalid hook call".
