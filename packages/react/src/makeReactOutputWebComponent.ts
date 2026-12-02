import {
  CustomElementOutput,
  makeOutputBindingWebComponent,
} from "@posit-dev/shiny-bindings-core";
import type { ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";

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
 */
export function makeReactOutputWebComponent<T>({
  tagName,
  renderComp,
}: {
  tagName: string;
  renderComp: (payload: T | null) => ReactNode;
}) {
  class OutputComponent extends HTMLElement implements CustomElementOutput<T> {
    private root: Root | null = null;

    /**
     * Render the latest value from the server. The React root is created once
     * and reused, so component state is kept between values.
     */
    onNewValue(x: T | null) {
      this.root ??= createRoot(this);
      this.root.render(renderComp(x));
    }
  }

  makeOutputBindingWebComponent<T>(tagName, OutputComponent, {
    registerElement: true,
  });
}
