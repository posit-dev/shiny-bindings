/**
 * Props sent from the server for one element: its `data-*` attributes.
 * Values are always strings, as in HTML.
 */
export type Props = Record<string, string | undefined>;

/**
 * Read the element's `data-*` attributes as props. Names are camel-cased like
 * `el.dataset` (`data-max-value` becomes `maxValue`), and values are strings.
 *
 * In Python, htmltools writes `data_label="Hi"` as `data-label="Hi"`.
 *
 * @param el The element the component renders into.
 */
export function readProps<P extends object = Props>(el: HTMLElement): P {
  return { ...el.dataset } as P;
}

/**
 * A fixed initial value, or a function that returns the initial value for one
 * element from its props.
 */
export type InitialValue<T, P> = T | ((args: { el: HTMLElement; props: P }) => T);

/**
 * Turn an `InitialValue` into the value for one element.
 */
export function resolveInitialValue<T, P>(
  initialValue: InitialValue<T, P>,
  args: { el: HTMLElement; props: P }
): T {
  if (typeof initialValue === "function") {
    return (initialValue as (args: { el: HTMLElement; props: P }) => T)(args);
  }
  return initialValue;
}
