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
    // Shiny may have looked for inputs while the nodes were out of the page
    // (a custom element in dynamic UI is set up before Shiny looks inside
    // it), so do both of Shiny's steps here. Both skip what is already done.
    // The methods are missing until Shiny starts. Shiny handles the whole
    // page when it starts, which then includes these nodes.
    window.Shiny?.initializeInputs?.(wrapper);
    void window.Shiny?.bindAll?.(wrapper);

    return () => {
      window.Shiny?.unbindAll?.(wrapper);
      wrapper.replaceChildren();
    };
  }, [nodes]);

  return createElement("div", { ref, style: { display: "contents" } });
}

/**
 * Does the node show anything? Comments and whitespace-only text do not.
 */
function hasContent(node: Node): boolean {
  if (node.nodeType === Node.COMMENT_NODE) return false;
  if (node.nodeType === Node.TEXT_NODE) return node.textContent?.trim() !== "";
  return true;
}

/**
 * Wrap the nodes from `takeChildNodes()` in a React element, or return
 * `null` when there is nothing to show (no nodes, or only whitespace and
 * comments).
 */
export function domChildren(nodes: Node[]): ReactNode {
  return nodes.some(hasContent) ? createElement(DomChildren, { nodes }) : null;
}
