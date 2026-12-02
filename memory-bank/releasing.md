---
title: "Releasing"
description: "Version numbers, dependency ranges between the packages, news.md, and publishing core and react to npm. Read before bumping a version or publishing."
---

# Releasing

## Versions

core and react share a version number and are released together. Check
the current versions with:

```bash
npm view @posit-dev/shiny-bindings-core versions
npm view @posit-dev/shiny-bindings-react versions
```

The root `package.json` (`@posit-dev/shiny-bindings-monorepo`) and the demo
package are marked `"private": true` and are not published; their versions
don't track the others.

## Dependency ranges

react depends on core, and the demo depends on both. Use a caret range on
the current release (for example `^0.1.1`), not `*`. With `*`, npm can keep
an old core in `node_modules` that is missing newer exports
(posit-dev/shiny-bindings#3 moved the ranges off `*`). After changing
a range, run `npm install` at the root and commit `package-lock.json`.

Before 1.0, a caret range only allows patch updates (`^0.1.1` matches
`0.1.x`), so a minor bump of core needs a matching range bump in react.

## news.md

`news.md` at the repo root covers both packages. Add user-facing changes
under `# Unreleased`, ending with the PR number, e.g. `(#12)`. At release,
rename that heading to the version (`# 0.1.1`).

## Publishing

Each package publishes on its own:

```bash
npm run build -w packages/core && npm publish -w packages/core
npm run build -w packages/react && npm publish -w packages/react
```

`prepublishOnly` runs `tsc`, and `files: ["dist"]` limits the tarball to
`dist/` plus `package.json` and `README.md`. Publish core first so react's
range can resolve. Check what will ship with `npm pack --dry-run -w
packages/core`.
