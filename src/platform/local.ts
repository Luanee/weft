import { browser } from "wxt/browser";

export async function readLocal(key: string): Promise<unknown> {
  const values = await browser.storage.local.get(key);
  return values[key];
}

export async function writeLocal(key: string, value: boolean) {
  await browser.storage.local.set({ [key]: value });
}

export function watchLocal(key: string, receive: (value: unknown) => void) {
  function changed(
    changes: Record<string, { newValue?: unknown }>,
    area: string,
  ) {
    if (area === "local" && Object.hasOwn(changes, key)) {
      receive(changes[key]?.newValue);
    }
  }
  browser.storage.onChanged.addListener(changed);
  return () => browser.storage.onChanged.removeListener(changed);
}
