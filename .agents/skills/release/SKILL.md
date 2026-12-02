---
name: release
description: |
  Walk a maintainer through releasing @posit-dev/shiny-bindings-core and
  @posit-dev/shiny-bindings-react to npm: version bump PR, GitHub release,
  the staging workflow, and approving the staged versions with 2FA. Use when
  the user says "release", "publish to npm", "cut a release", or "bump the
  version".
---

# Releasing to npm

core and react share one version and ship together. GitHub Actions only
*stages* them on npm (`npm stage publish`); a maintainer approves them with
2FA. Nothing goes live without that approval. Background and setup:
`memory-bank/releasing.md`.

Work through the steps in order. Stop and ask the maintainer whenever a
check fails or a step needs their decision. Never approve, reject, or
publish on npm yourself; those need the maintainer's 2FA.

## 1. Check the starting point

```bash
git fetch origin
git status                                  # clean
gh run list --branch main --workflow build.yaml --limit 1   # green
npm view @posit-dev/shiny-bindings-core version
npm view @posit-dev/shiny-bindings-react version
node -p "require('./packages/core/package.json').version"
node -p "require('./packages/react/package.json').version"
sed -n '/^# Unreleased/,/^# /p' news.md
```

- If `# Unreleased` is empty, there is nothing to release. Stop.
- Ask the maintainer to confirm the npm trusted publisher is active on both
  packages (npmjs.com > package > Settings > Trusted Publisher, permission
  `npm stage publish`). A new one shows "Pending validation" and expires
  2 days after it was added. If it expired, they delete and re-add it before
  step 4.

## 2. Choose the version

Read the `# Unreleased` bullets and propose a version. Before 1.0:

- Breaking change (`!` in a commit title, or a bullet that says code must
  change): bump the minor, `0.1.x` -> `0.2.0`.
- Anything else: bump the patch, `0.1.0` -> `0.1.1`.

Show the bullets and your proposal, and wait for the maintainer to confirm.

## 3. Open the release PR

Branch from `origin/main`, then:

1. Set `version` to the new number in `packages/core/package.json` and
   `packages/react/package.json`.
2. Set the core range in `packages/react/package.json` and the core and
   react ranges in `packages/demo-pkg/package.json` to `^<version>`. Do
   this on every release, so react always requires the core it ships with.
3. Run `npm install` at the root so `package-lock.json` picks up the change.
4. In `news.md`, rename `# Unreleased` to `# <version>`. Check that
   `packages/core/README.md` and `packages/react/README.md` cover each
   bullet; they ship in the tarball and are the npm page. If not, fix
   them in a separate docs PR first.
5. Run the checks CI runs:

   ```bash
   npm run build
   npm run type-check
   npm run build -w packages/demo-pkg
   git diff --exit-code -- packages/demo-pkg/custom_component/distjs/
   ```

6. Commit `chore: Release v<version>`, push, and open the PR with that
   title. Wait for CI and the maintainer to merge it (squash).

## 4. Publish the GitHub release

After the PR is merged, make the release from `main`. Use the version's
`news.md` section as the notes:

```bash
git fetch origin
awk '/^# <version>$/{f=1;next} /^# /{f=0} f' <(git show origin/main:news.md) > /tmp/notes.md
gh release create v<version> --target main --title "v<version>" --notes-file /tmp/notes.md
```

Show the maintainer the notes and command first. Publishing the release
starts `.github/workflows/release.yaml`.

## 5. Watch the workflow

```bash
gh run list --workflow release.yaml --limit 1
gh run watch <run-id> --exit-status
```

If it fails:

- "does not match package version" or "must share a version": the tag or a
  `package.json` is wrong. Delete the release and tag
  (`gh release delete v<version> --cleanup-tag`), fix `main`, and go back
  to step 4.
- "Unreleased" heading error: `news.md` on `main` wasn't renamed. Same fix.
- `npm stage publish` auth errors (401/403/ENEEDAUTH): the trusted
  publisher is missing, expired, or doesn't match (repo
  `posit-dev/shiny-bindings`, workflow `release.yaml`, environment `npm`).
  After the maintainer fixes it, re-run the failed job.
- Re-running after core was staged but react failed: the run stops on
  core, because a version can only be staged once. Have the maintainer
  approve or reject the staged core first, then re-run.

## 6. Approve the staged versions

Hand this to the maintainer. **Approve core first, then react** (react
needs the new core to be live).

On npmjs.com: account settings > **Staged Packages** > approve.

Or from a terminal (npm 11.15.0 or later):

```bash
npm stage list @posit-dev/shiny-bindings-core
npm stage approve <core-stage-id>
npm stage list @posit-dev/shiny-bindings-react
npm stage approve <react-stage-id>
```

`npm stage view <stage-id>` and `npm stage download <stage-id>` show what
will ship before approving.

## 7. Check and wrap up

```bash
npm view @posit-dev/shiny-bindings-core@<version> version dist.attestations
npm view @posit-dev/shiny-bindings-react@<version> version dist.attestations
```

Both should print the version. Then open a small PR that adds an empty
`# Unreleased` heading back to the top of `news.md`.

## 8. File follow-ups in other repos

Other repos pin these packages or document their API. Before 1.0 a caret
range only allows patch updates, so a minor release (`0.1.x` -> `0.2.0`)
is not picked up until someone raises the range. Check each place and file
an issue in that repo for the ones that need work:

| Repo | Path | What to check |
|---|---|---|
| posit-dev/py-shiny | `shiny/templates/package/js-input/package.json` | core range |
| posit-dev/py-shiny | `shiny/templates/package/js-output/package.json` | core range |
| posit-dev/py-shiny | `shiny/templates/package/js-react/package.json` | react range, and the React versions it pins |
| posit-dev/py-shiny | `shiny/templates/package/*/srcts/` | code still matches the API |
| posit-dev/py-shiny-site | `docs/custom-components-pkg.qmd` | examples and text match the API; new features worth a mention |
| posit-dev/py-shiny-validate | `package.json` | core range |

```bash
gh api repos/posit-dev/py-shiny/contents/shiny/templates/package/js-react/package.json \
  -q .content | base64 -d | grep shiny-bindings
```

To catch places added since this list was written:

```bash
gh search code "shiny-bindings" --owner posit-dev --limit 50 \
  --json repository,path -q '.[] | "\(.repository.nameWithOwner) \(.path)"' |
  sort -u | grep -v '^posit-dev/shiny-bindings ' | grep -v '^posit-dev/devrel-io '
```

Add any new place to the table above.

If there is a release issue in this repo, attach each new issue to it as
a sub-issue (the API wants the issue's `id`, not its number):

```bash
id=$(gh api repos/posit-dev/<repo>/issues/<n> -q .id)
gh api -X POST repos/posit-dev/shiny-bindings/issues/<release-issue>/sub_issues \
  -F sub_issue_id="$id"
```

Show the maintainer the issue text before filing.
