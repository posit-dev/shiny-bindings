import { Constructor } from "./utils";
import { Shiny } from "./utils";

/**
 * A custom element that extends this interface will be treated as an output
 * binding by Shiny when paired with `makeOutputBindingWebComponent()`.
 * @template T The type of the data that will be passed to the element
 * @property onNewValue A function that will be called when there is new data
 * to render. It receives `null` when the server sends an empty value (for
 * example, when the render function returns `None`). Clear the output then.
 */
export interface CustomElementOutput<T> extends HTMLElement {
  onNewValue: (x: T | null) => void;
}

/**
 * Given a tag name for a custom element that extends CustomElementOutput<T>,
 * this will hook up the proper output binding and register it with Shiny.
 * @param tagName Name of the tag that corresponds to the output binding
 * @param el The custom element that extends CustomElementOutput<T>
 * @param opts Options for the output binding
 * @param opts.registerElement Whether to register the webcomponent used for the
 * output. Defaults to true.
 */
export function makeOutputBindingWebComponent<
  T,
  El extends CustomElementOutput<T> = CustomElementOutput<T>
>(
  tagName: string,
  el: Constructor<El>,
  opts: {
    registerElement?: boolean;
  } = {}
) {
  if (!Shiny) {
    return;
  }

  const { registerElement = true } = opts;

  class NewCustomBinding extends Shiny.OutputBinding {
    override find(scope: HTMLElement): JQuery<El> {
      return $(scope).find(tagName) as JQuery<El>;
    }

    override renderValue(el: El, data: T | null): void {
      el.onNewValue(data);
    }
  }

  if (registerElement) {
    customElements.define(tagName, el);
  }

  Shiny.outputBindings.register(new NewCustomBinding(), `${tagName}-Binding`);
}
