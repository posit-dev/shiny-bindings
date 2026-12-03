// Type tests for @posit-dev/shiny-bindings-core. `npm run type-tests` passes
// when every line compiles, and every `@ts-expect-error` line has an error.
import {
  makeInputBinding,
  makeInputBindingWebComponent,
  makeOutputBinding,
  makeOutputBindingWebComponent,
  type CustomElementInput,
  type CustomElementOutput,
} from "@posit-dev/shiny-bindings-core";

type Payload = { value: number };

// Output callbacks get `T | null`: Shiny sends `null` for an empty value.
makeOutputBinding<Payload>({
  name: "null-checked",
  setup: (el) => ({
    onNewValue: (x) => {
      el.textContent = x === null ? "" : String(x.value);
    },
  }),
});

makeOutputBinding<Payload>({
  name: "not-null-checked",
  setup: (el) => ({
    onNewValue: (x) => {
      // @ts-expect-error `x` can be null.
      el.textContent = String(x.value);
    },
  }),
});

// An element whose `onNewValue()` doesn't accept `null` is not an output.
class NoNullOutput extends HTMLElement {
  onNewValue(x: Payload) {
    this.textContent = String(x.value);
  }
}
// @ts-expect-error `onNewValue()` must accept null.
makeOutputBindingWebComponent<Payload>("no-null-output", NoNullOutput);

class GoodOutput extends HTMLElement implements CustomElementOutput<Payload> {
  onNewValue(x: Payload | null) {
    this.textContent = x === null ? "" : String(x.value);
  }
}
makeOutputBindingWebComponent<Payload>("good-output", GoodOutput);
// `opts` without `registerElement` is allowed.
makeOutputBindingWebComponent<Payload>("good-output-2", GoodOutput, {});

// Inputs send values of type `T`.
makeInputBinding<number>({
  name: "number-input",
  setup: (_el, updateValue) => {
    updateValue(1);
    updateValue(1, true);
    // @ts-expect-error The value must be a number.
    updateValue("1");
  },
});

class GoodInput extends HTMLElement implements CustomElementInput<number> {
  value = 0;
  notifyBindingOfChange: (allowDeferred?: boolean) => void = () => {};
}
makeInputBindingWebComponent<number>("good-input", GoodInput, {
  type: "my.type",
});

class StringInput extends HTMLElement implements CustomElementInput<string> {
  value = "";
  notifyBindingOfChange: (allowDeferred?: boolean) => void = () => {};
}
// @ts-expect-error A string input is not a number input.
makeInputBindingWebComponent<number>("string-input", StringInput);
