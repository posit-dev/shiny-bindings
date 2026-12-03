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

Bump the ranges to `^<version>` on every release, patch releases too.
Otherwise react `0.1.1` would still accept core `0.1.0`, and a user who
upgrades only react could be left with a core that is missing what the new
react uses. (Before 1.0, a caret range only allows patch updates: `^0.1.1`
matches `0.1.x` from `0.1.1` up.)

`npm run check-pack` (run in CI) packs both packages, installs the tarballs
in a new project, and fails if react's range on core doesn't match core's
version. It also type-checks and bundles `scripts/check-pack/consumer.tsx`,
which uses every export, against the tarballs.

## news.md

`news.md` at the repo root covers both packages. Add user-facing changes
under `# Unreleased`, ending with the PR number, e.g. `(#12)`. At release,
rename that heading to the version (`# 0.1.1`).

## Publishing

Releases go through `.github/workflows/release.yaml` and npm staged
publishing. The workflow only *stages* versions; a maintainer approves them
with 2FA. The `release` skill (`.agents/skills/release/`) walks through it.

1. In a PR, bump `version` in `packages/core/package.json` and
   `packages/react/package.json` (same number), set react's range on core
   and the demo's ranges on both to `^<version>`, run `npm install`, and
   rename `# Unreleased` in `news.md` to `# <version>`. Merge it.
2. Publish a GitHub release on `main` with tag `v<version>` (e.g. `v0.1.1`).
   One tag covers both packages because they share a version. If they
   ever get their own versions, switch to per-package tags (`core/v*`,
   `react/v*`) and have the workflow stage only the package whose prefix
   matches, like posit-dev/shinychat does with `py/v*` and `r/v*`.
3. The workflow checks that the tag, both package versions, and `news.md`
   agree, builds, and runs `npm stage publish` for core then react. A
   version already live on npm is skipped.
4. Approve the staged versions, **core first**, then react (react's range
   on core needs core live). On npmjs.com use the Staged Packages tab, or:

   ```bash
   npm stage list @posit-dev/shiny-bindings-core
   npm stage approve <stage-id>
   ```

   `npm stage` needs npm 11.15.0 or later.

5. Check that each package README covers the release's `news.md` bullets
   before tagging. The README ships in the tarball and is the npm page, so
   a doc fix after release waits for the next version.
6. After both versions are live, file issues in the repos that pin these
   packages or document them: the py-shiny package templates, the
   py-shiny-site custom components guide, and py-shiny-validate. The
   `release` skill lists the exact files (step 8).

## npm and GitHub setup

- Each package has a trusted publisher on npmjs.com: repo
  `posit-dev/shiny-bindings`, workflow `release.yaml`, environment `npm`,
  permission `npm stage publish` only. No npm token is stored in the repo.
  A new trusted publisher must be used within 2 days or it expires; if it
  expires, delete and re-add it right before the next release.
- The `npm` GitHub environment only allows the `main` branch and `v*`
  tags.
- Actions > Release > Run workflow with `dry-run` checked tests the build
  and pack steps without staging. `npm stage` refuses a version that is
  already live, even as a dry run, so for those the workflow runs
  `npm pack --dry-run` instead.
- A manual run with `dry-run` unchecked does stage. It runs the same
  `news.md` check as a release, and the tag check too when started from a
  `v*` tag. Start it from the release tag, not `main`.
- A version can only be staged once. To re-run a release, approve or
  reject (`npm stage reject <stage-id>`) what is already staged first.

`prepublishOnly` runs `tsc`, and `files: ["dist"]` limits the tarball to
`dist/` plus `package.json` and `README.md`. Check what will ship with
`npm pack --dry-run -w packages/core`.
