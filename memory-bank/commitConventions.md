---
title: "Git Commit and PR Conventions"
description: "Commit and PR title style, squash-merge behavior, and news.md expectations. Read before committing, opening, or merging a PR."
---

# Git Commit and PR Conventions

## Commit and PR title format

New PRs use conventional-commit titles. No workflow checks this.

```
<type>[(<scope>)][!]: <description> (#<PR>)
```

- Types: `fix`, `feat`, `docs`, `chore`, `refactor`, `ci`, `build`, `test`.
  Use `!` for a breaking change (`fix!: Pass null to output callbacks ...`).
- Scopes name the package or area: `core`, `react`, `demo`, `agents`.
- Imperative mood, no trailing period.
- Older commits on `main` are plain sentences ("Bump version numbers").
  Don't copy that style.

## Merging

- Only **squash merge** is enabled (`allow_merge_commit` and
  `allow_rebase_merge` are off), with
  `squash_merge_commit_title: COMMIT_OR_PR_TITLE`. A PR with more than one
  commit uses the PR title as the commit subject; a single-commit PR keeps
  its commit message. Make the title final before merging.
- GitHub appends the PR number on merge: `... (#12)`.

## news.md

User-facing changes need a bullet under `# Unreleased` in `news.md`,
ending with the PR number (and the issue number, if any): `(#5, #11)`.
Internal changes (agent docs, CI, demo-only edits) don't need one. See
`memory-bank/releasing.md`.
