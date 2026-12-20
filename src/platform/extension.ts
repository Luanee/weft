import { browser } from "wxt/browser";

export function extensionInfo() {
  const { name, version } = browser.runtime.getManifest();
  return { name, version };
}
