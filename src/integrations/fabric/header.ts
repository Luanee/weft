// Keep Fabric DOM assumptions here. Never attach to a report or dialog toolbar.
const headers = [
  "#O365_HeaderRightRegion",
  "#O365_NavHeader",
  "tri-shell-header",
  "#topNavPane",
  ".topNavPane",
  '[role="banner"]',
  "header",
];
const excluded =
  'main, article, section, aside, dialog, [role="main"], [role="dialog"], [hidden], [aria-hidden="true"]';

function findHeader() {
  for (const selector of headers) {
    for (const node of document.querySelectorAll<HTMLElement>(selector)) {
      if (node.closest(excluded)) continue;
      const action = node.querySelector<HTMLElement>(
        '#O365_MainLink_Settings, #O365_MainLink_Help, button[aria-label="Settings"], button[aria-label="Help"], [role="button"][aria-label="Settings"]',
      );
      if (action)
        return { container: action.parentElement ?? node, before: action };
      if (selector !== "header") return { container: node, before: null };
    }
  }
}

export function attachHeader(host: HTMLElement) {
  function reconcile() {
    if (host.isConnected) return;
    const target = findHeader();
    if (target) target.container.insertBefore(host, target.before);
  }

  // Fabric renders asynchronously and can replace the whole bar on navigation.
  const observer = new MutationObserver(reconcile);
  observer.observe(document.documentElement, {
    childList: true,
    subtree: true,
  });
  reconcile();
  return () => {
    observer.disconnect();
    host.remove();
  };
}
