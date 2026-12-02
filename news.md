# Unreleased

- Output callbacks (`onNewValue()` and `renderComp()`) are now typed to receive `T | null`. Shiny sends `null` when a render function returns an empty value (for example, `None`), and code that reads the payload without a check throws. This was already true at runtime; the types now say so, so TypeScript flags the missing check. Handle `null` by clearing the output. (#5, #11)
- `@posit-dev/shiny-bindings-react` now requires `@posit-dev/shiny-bindings-core` `^0.1.0` instead of any version, so an old core left in `node_modules` is no longer reused. (#3)

# 0.0.3

- Updated the syntax for `makeOutputBinding()` to match that of `makeInputBinding()`. Now both can register the custom element directly making the usage more compact than before.
