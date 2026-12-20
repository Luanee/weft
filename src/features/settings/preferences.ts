import { writable } from "svelte/store";
import { readLocal, watchLocal, writeLocal } from "../../platform/local";

const defaults = { enabled: false, showName: true };
type Preference = keyof typeof defaults;

function preference(key: Preference) {
  const fallback = defaults[key];
  const value = writable(fallback, (set) => {
    // Listen first so a delayed initial read cannot overwrite a newer tab change.
    let current = true;
    const stop = watchLocal(key, (next) => {
      current = false;
      set(typeof next === "boolean" ? next : fallback);
    });
    readLocal(key)
      .then((initial) => {
        if (current && typeof initial === "boolean") set(initial);
      })
      .catch(() => {
        if (current) unavailable.set(true);
      });
    return () => {
      current = false;
      stop();
    };
  });

  return {
    subscribe: value.subscribe,
    async set(next: boolean) {
      try {
        await writeLocal(key, next);
        value.set(next);
        unavailable.set(false);
      } catch {
        unavailable.set(true);
      }
    },
  };
}

export const unavailable = writable(false);
export const enabled = preference("enabled");
export const showName = preference("showName");
