import {
  CustomElementInput,
  makeInputBindingWebComponent,
} from "@posit-dev/shiny-bindings-core";
import type { ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";
import {
  readProps,
  resolveInitialValue,
  type InitialValue,
  type Props,
} from "./utils";

/**
 * Make a custom Shiny input binding using a react component.
 * @param tagName The name of the custom element to create
 * @param initialValue The initial value of the input. Either a value, or a
 * function of `{ el, props }` that returns the initial value for one element.
 * @param renderComp A function that renders the react component into the custom element.
 * It receives `props`, parsed from the JSON in the element's `data-props`
 * attribute (`{}` when missing), and `el`, the element itself.
 * @param priority Should the value be sent right away (`"immediate"`) or wait
 * for the next event loop (`"deferred"`)? Typically left at `"immediate"`.
 */
export function makeReactInputWebcomponent<T, P extends object = Props>({
  tagName,
  initialValue,
  renderComp,
  priority = "immediate",
}: {
  tagName: string;
  initialValue: InitialValue<T, P>;
  renderComp: (args: {
    initialValue: T;
    onNewValue: (x: T) => void;
    props: P;
    el: HTMLElement;
  }) => ReactNode;
  priority?: "immediate" | "deferred";
}) {
  class InputComponent extends HTMLElement implements CustomElementInput<T> {
    /**
     * The current value of the input. Set from `initialValue` when the
     * element is first connected.
     */
    value!: T;

    notifyBindingOfChange: (allowDeferred?: boolean) => void = () => null;

    /**
     * Function to run when there is a new value. First updates the value and
     * then tells Shiny that there is an updated value
     */
    onNewValue(x: T) {
      this.value = x;
      this.notifyBindingOfChange(priority === "deferred");
    }

    private root: Root | null = null;

    connectedCallback() {
      // `connectedCallback()` runs again when the element is moved, so only
      // render once. A second `createRoot()` on the same element is an error.
      if (this.root) {
        return;
      }
      const props = readProps<P>(this);
      this.value = resolveInitialValue(initialValue, { el: this, props });

      // Render the react component into the root
      // Note the use of arrow functions. This makes sure the `this` stays the
      // webcomponent and doesn't get bound away by react.
      this.root = createRoot(this);
      this.root.render(
        renderComp({
          initialValue: this.value,
          onNewValue: (x) => this.onNewValue(x),
          props,
          el: this,
        })
      );
    }
  }

  // Setup the input binding for the custom input
  makeInputBindingWebComponent<T>(tagName, InputComponent, {
    registerElement: true,
  });
}
