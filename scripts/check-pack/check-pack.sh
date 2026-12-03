#!/usr/bin/env bash
# Check the packages as users get them from npm: pack core and react, install
# the tarballs in a new project outside the workspace, then type-check and
# bundle `consumer.tsx` against them.
#
# This catches files missing from a tarball, broken `.d.ts` files, and a
# react range on core that doesn't match core's version (which would make npm
# install a second, older core for react).
#
# Run from the repo root after `npm run build`. Uses the React version
# installed in the workspace, so it follows the CI React matrix.
set -euo pipefail

root="$(pwd)"
here="$root/scripts/check-pack"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

npm pack --loglevel=error -w packages/core -w packages/react --pack-destination "$tmp" >/dev/null

version_of() {
  node -p "require('$root/node_modules/$1/package.json').version"
}

cd "$tmp"
npm init -y >/dev/null
npm install --no-audit --no-fund --loglevel=error \
  ./posit-dev-shiny-bindings-core-*.tgz \
  ./posit-dev-shiny-bindings-react-*.tgz \
  "react@$(version_of react)" \
  "react-dom@$(version_of react-dom)" \
  "@types/react@$(version_of @types/react)" \
  "@types/react-dom@$(version_of @types/react-dom)" \
  "typescript@$(version_of typescript)" \
  "esbuild@$(version_of esbuild)"

# react must use the core installed next to it, not its own copy.
nested="node_modules/@posit-dev/shiny-bindings-react/node_modules/@posit-dev/shiny-bindings-core"
if [ -e "$nested" ]; then
  echo "react installed its own core: its range on core doesn't match core's version." >&2
  npm ls @posit-dev/shiny-bindings-core >&2 || true
  exit 1
fi

cp "$here/consumer.tsx" .
# With skipLibCheck, like most projects. Without it, core's utils.d.ts fails:
# it uses `window.Shiny`, whose type comes from the `@types/rstudio-shiny`
# dev dependency that users don't install.
npx tsc --noEmit --strict --skipLibCheck \
  --jsx react --esModuleInterop \
  --target es2021 --module es2020 --moduleResolution node \
  --lib es2021,DOM,DOM.Iterable \
  consumer.tsx
npx esbuild consumer.tsx --bundle --log-level=warning --outfile=out.js

echo "Packed tarballs install, type-check, and bundle."
