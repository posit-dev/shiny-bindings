import { ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { makeOutputBinding } from "@posit-dev/shiny-bindings-core";
import { readProps, type Props } from "./utils";

/**
 * Make a custom Shiny output binding using a react component.
 * @param name The name of the binding. Used to register it with Shiny and, by
 * default, to find elements with `class="{name}"`. No custom element is
 * created; use the web component helpers for that.
 * @param selector The selector to use to find the element to bind to. Defaults to looking for
 * a class with the same name as the binding.
 * @param renderComp A function that renders the react component into the custom element.
 * It receives `null` when the server sends an empty value; return `null` to clear the output.
 * The second argument holds `props`, parsed from the JSON in the element's
 * `data-props` attribute (`{}` when missing), and `el`, the element itself.
 */
export function makeReactOutput<T, P extends object = Props>({
  name,
  selector,
  renderComp,
}: {
  name: string;
  selector?: string;
  renderComp: (
    payload: T | null,
    args: { props: P; el: HTMLElement }
  ) => ReactNode;
}) {
  makeOutputBinding<T>({
    name,
    selector,
    setup: (el) => {
      const root = createRoot(el);
      const args = { props: readProps<P>(el), el };

      return {
        onNewValue: (payload) => {
          root.render(renderComp(payload, args));
        },
      };
    },
  });
}
