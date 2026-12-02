import {
  CustomElementOutput,
  makeOutputBindingWebComponent,
} from "@posit-dev/shiny-bindings-core";
import type { ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";
import { readProps, type Props } from "./utils";

/**
 * Make a custom Shiny output binding using a react component.
 *
 * This function works by rendering the react component into a webcomponent
 * with the given tag name. The UI function only needs to return a tag with
 * that name.
 *
 * @param tagName The name of the custom element to create
 * @param renderComp A function that renders the react component into the custom element.
 * It receives `null` when the server sends an empty value; return `null` to clear the output.
 * The second argument holds `props`, parsed from the JSON in the element's
 * `data-props` attribute (`{}` when missing), and `el`, the element itself.
 */
export function makeReactOutputWebComponent<T, P extends object = Props>({
  tagName,
  renderComp,
}: {
  tagName: string;
  renderComp: (
    payload: T | null,
    args: { props: P; el: HTMLElement }
  ) => ReactNode;
}) {
  class OutputComponent extends HTMLElement implements CustomElementOutput<T> {
    private root: Root | null = null;
    private args: { props: P; el: HTMLElement } | null = null;

    /**
     * Render the latest value from the server. The React root is created once
     * and reused, so component state is kept between values.
     */
    onNewValue(x: T | null) {
      this.root ??= createRoot(this);
      this.args ??= { props: readProps<P>(this), el: this };
      this.root.render(renderComp(x, this.args));
    }
  }

  makeOutputBindingWebComponent<T>(tagName, OutputComponent, {
    registerElement: true,
  });
}
