import {
  CustomElementInput,
  makeInputBindingWebComponent,
} from "@posit-dev/shiny-bindings-core";
import type { ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";
import { domChildren, takeChildNodes } from "./children";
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
 * It receives `props`, the element's `data-*` attributes as strings (like
 * `el.dataset`), `el`, the element itself, and `children`, the element's
 * server-rendered contents (or `null` when it has none). Place `children` in
 * the component to show them; Shiny inputs and outputs inside them are bound.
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
    children: ReactNode;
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

      // React clears the element on its first render, so take its
      // server-rendered contents out first and hand them back as `children`.
      const children = domChildren(takeChildNodes(this));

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
          children,
        })
      );
    }
  }

  // Setup the input binding for the custom input
  makeInputBindingWebComponent<T>(tagName, InputComponent, {
    registerElement: true,
  });
}
