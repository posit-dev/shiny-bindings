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

CI publishes both packages (`.github/workflows/release.yaml`):

1. In a PR, bump `version` in `packages/core/package.json` and
   `packages/react/package.json` (same number), bump react's range on core
   if needed, run `npm install`, and rename `# Unreleased` in `news.md` to
   `# <version>`. Merge it.
2. Publish a GitHub release on `main` with tag `v<version>` (e.g. `v0.1.1`).
   One tag covers both packages because they share a version. If they
   ever get their own versions, switch to per-package tags (`core/v*`,
   `react/v*`) and have the workflow publish only the package whose prefix
   matches, like posit-dev/shinychat does with `py/v*` and `r/v*`.
3. The workflow checks that the tag, both package versions, and `news.md`
   agree, builds, and publishes core then react. A version already on npm
   is skipped, so a failed run can be re-run.

The workflow uses npm trusted publishing (OIDC), so no npm token is stored
in the repo. Each package needs a trusted publisher on npmjs.com pointing at
`posit-dev/shiny-bindings`, workflow `release.yaml`, environment `npm`.
Run the workflow by hand (Actions > Release > Run workflow) with `dry-run`
checked to test it without publishing.

To publish by hand instead:

```bash
npm run build -w packages/core && npm publish -w packages/core
npm run build -w packages/react && npm publish -w packages/react
```

`prepublishOnly` runs `tsc`, and `files: ["dist"]` limits the tarball to
`dist/` plus `package.json` and `README.md`. Publish core first so react's
range can resolve. Check what will ship with `npm pack --dry-run -w
packages/core`.
