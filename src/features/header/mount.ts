import { mount, unmount } from "svelte";
import Header from "./Header.svelte";
import css from "./header.css?inline";

export function mountHeader(host: HTMLElement) {
  const root = host.attachShadow({ mode: "open" });
  const style = document.createElement("style");
  style.textContent = css;
  root.append(style);
  const component = mount(Header, { target: root });
  return () => unmount(component);
}
