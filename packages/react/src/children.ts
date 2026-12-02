import { createElement, useLayoutEffect, useRef, type ReactNode } from "react";

/**
 * Remove the element's child nodes and return them. Call this before
 * `createRoot()`, because React clears the element on its first render.
 *
 * @param el The element the component renders into.
 */
export function takeChildNodes(el: HTMLElement): Node[] {
  const nodes = Array.from(el.childNodes);
  el.replaceChildren();
  return nodes;
}

/**
 * Put server-rendered DOM nodes back inside a React tree.
 *
 * Renders a `display: contents` wrapper and moves the nodes into it. Shiny
 * inputs and outputs inside the nodes are bound when they are added and
 * unbound when the wrapper goes away.
 */
function DomChildren({ nodes }: { nodes: Node[] }) {
  const ref = useRef<HTMLDivElement>(null);

  useLayoutEffect(() => {
    const wrapper = ref.current;
    if (!wrapper) return;

    wrapper.append(...nodes);
    // `bindAll()` is missing until Shiny starts. Shiny binds the whole page
    // when it starts, which then includes these nodes.
    void window.Shiny?.bindAll?.(wrapper);

    return () => {
      window.Shiny?.unbindAll?.(wrapper);
      wrapper.replaceChildren();
    };
  }, [nodes]);

  return createElement("div", { ref, style: { display: "contents" } });
}

/**
 * Wrap the nodes from `takeChildNodes()` in a React element, or return
 * `null` when there are none.
 */
export function domChildren(nodes: Node[]): ReactNode {
  return nodes.length === 0 ? null : createElement(DomChildren, { nodes });
}
