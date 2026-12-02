import { makeInputBinding } from "@posit-dev/shiny-bindings-core";
import type { ReactNode } from "react";
import { createRoot } from "react-dom/client";
import {
  readProps,
  resolveInitialValue,
  type InitialValue,
  type Props,
} from "./utils";

/**
 * Make a custom Shiny input binding using a react component.
 * @param name The name of the binding. Used to register it with Shiny and, by
 * default, to find elements with `class="{name}"`. No custom element is
 * created; use the web component helpers for that.
 * @param selector The selector to use to find the element to bind to. Defaults to looking for
 * a class with the same name as the binding.
 * @param initialValue The initial value of the input. Either a value, or a
 * function of `{ el, props }` that returns the initial value for one element.
 * @param renderComp A function that renders the react component into the custom element.
 * It receives `props`, parsed from the JSON in the element's `data-props`
 * attribute (`{}` when missing), and `el`, the element itself.
 * @param priority Should the value be sent right away (`"immediate"`) or wait
 * for the next event loop (`"deferred"`)? Typically left at `"immediate"`.
 */
export function makeReactInput<T, P extends object = Props>({
  name,
  selector,
  initialValue,
  renderComp,
  priority = "immediate",
}: {
  name: string;
  selector?: string;
  initialValue: InitialValue<T, P>;
  renderComp: (args: {
    initialValue: T;
    updateValue: (x: T) => void;
    props: P;
    el: HTMLElement;
  }) => ReactNode;
  priority?: "immediate" | "deferred";
}) {
  makeInputBinding<T>({
    name,
    selector,
    setup: (el, updateValue) => {
      const props = readProps<P>(el);
      const value = resolveInitialValue(initialValue, { el, props });

      // Send the initial value
      updateValue(value);

      createRoot(el).render(
        renderComp({
          initialValue: value,
          updateValue: (x) => updateValue(x, priority === "deferred"),
          props,
          el,
        })
      );
    },
  });
}
