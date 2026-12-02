# AGENTS.md

This file provides guidance to coding agents when working with code in this repository.

## Overview

shiny-bindings is an npm workspaces monorepo of TypeScript helpers for writing custom Shiny input and output bindings:

- `packages/core/` - `@posit-dev/shiny-bindings-core`: plain, class-selector, and web component bindings.
- `packages/react/` - `@posit-dev/shiny-bindings-react`: React wrappers built on core.
- `packages/demo-pkg/` - a private Shiny for Python package and example app that uses both. It is not published.

## Development Commands

```bash
npm ci                                  # Install all workspaces from the root
npm run build -w packages/core          # tsc -> packages/core/dist/
npm run build -w packages/react         # tsc -> packages/react/dist/ (needs core built first)
npm run build -w packages/demo-pkg      # esbuild -> packages/demo-pkg/custom_component/distjs/index.js
npm run type-check -w packages/core     # tsc --noEmit
```

There are no automated tests or CI yet. Check a change by building every
package and running the demo app in `packages/demo-pkg/`.

## Memory Bank

The `memory-bank/` directory holds contributor documentation with YAML
frontmatter (`title`, `description`). **Before exploring the codebase**, invoke
the `memory-bank` skill to find and read the relevant docs. Update or add docs
when you learn something future contributors will need (see the skill for
conventions).

Contributor skills live in `.agents/skills/`; `.claude/skills` is a symlink to
it. Only allowlisted skills are tracked, so when adding or removing one, update
the `!/.agents/skills/<name>/` lines in `.gitignore` to match.

Start with:

- `memory-bank/architecture.md` - the packages, the binding helper styles, and how each registers with Shiny
- `memory-bank/demoPkg.md` - the demo Python package and how to check a change by hand
- `memory-bank/releasing.md` - versions, dependency ranges, `news.md`, and npm publishing
- `memory-bank/commitConventions.md` - commit messages, PR titles, merging

## Sibling Repos

- [rstudio/shiny](https://github.com/rstudio/shiny) owns the client-side
  `Shiny.InputBinding` / `Shiny.OutputBinding` classes these helpers extend.
  Their types come from the `@types/rstudio-shiny` dev dependency in
  `packages/core/package.json`.
- [posit-dev/py-shiny](https://github.com/posit-dev/py-shiny) is the main
  server-side user (see `packages/demo-pkg/`). Agent infrastructure here
  (`AGENTS.md`, `.agents/skills/memory-bank/`) follows the layout used in
  both repos.

## Common Pitfalls

- **Build order**: react imports core through the workspace symlink and reads `packages/core/dist/`. Rebuild core before react or the demo.
- **Generated files**: Don't hand-edit `dist/` or `packages/demo-pkg/custom_component/distjs/index.js`; edit `src/` or `srcts/` and rebuild.
- **news.md**: User-facing changes need a bullet under `# Unreleased`.
