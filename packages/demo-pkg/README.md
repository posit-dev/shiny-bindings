This repo is an example of a python package that utilizes the helper functions in the `@posit-dev/shiny-bindings-core` and `@posit-dev/shiny-bindings-react` packages.

## Developing using this package

From the repo root, install and build core and react:

```bash
npm ci
npm run build
```

In the `packages/core` folder (to rebuild core on change):

```bash
npm run watch
```

In the `packages/demo-pkg` folder:

```bash
npm run install-pkg

npm run watch
```

Run `example-app/app.py` with the VS Code extension play button, or `shiny run --reload example-app/app.py`.

Changes to the core package will be automatically picked up by the example app and reloaded.
