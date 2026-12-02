/**
 * Props sent from the server for one element.
 */
export type Props = Record<string, unknown>;

/**
 * Read the props stored as JSON in the element's `data-props` attribute.
 * Returns an empty object when the attribute is missing.
 *
 * @param el The element the component renders into.
 */
export function readProps<P extends object = Props>(el: HTMLElement): P {
  const json = el.dataset.props;
  if (json === undefined || json === "") {
    return {} as P;
  }

  let props: unknown;
  try {
    props = JSON.parse(json);
  } catch (e) {
    throw new Error(
      `Could not parse the \`data-props\` attribute of #${el.id} as JSON: ${e}`
    );
  }

  if (props === null || typeof props !== "object" || Array.isArray(props)) {
    throw new Error(
      `The \`data-props\` attribute of #${el.id} must be a JSON object.`
    );
  }
  return props as P;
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
