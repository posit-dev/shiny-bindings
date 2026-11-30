# Unreleased

- Breaking: output callbacks (`onNewValue()` and `renderComp()`) are now typed to receive `T | null`. Shiny sends `null` when a render function returns an empty value (for example, `None`), and code that reads the payload without a check throws. `makeOutputBinding()` now passes `null` through instead of replacing it with `{}`. Handle `null` by clearing the output. (#5, #11)

# 0.0.3

- Updated the syntax for `makeOutputBinding()` to match that of `makeInputBinding()`. Now both can register the custom element directly making the usage more compact than before.
