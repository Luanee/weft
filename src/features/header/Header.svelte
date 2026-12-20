<script lang="ts">
import { tick } from "svelte";

import { enabled, showName, unavailable } from "../settings/preferences";

let view = $state<"menu" | "settings" | "help">("menu");
let trigger = $state<HTMLButtonElement>();
let panel = $state<HTMLDivElement>();

function position() {
  if (!trigger || !panel) return;
  const rect = trigger.getBoundingClientRect();
  panel.style.top = `${rect.bottom + 8}px`;
  panel.style.left = `${Math.max(8, Math.min(rect.right, innerWidth - 8) - panel.offsetWidth)}px`;
}

async function navigate(next: typeof view) {
  view = next;
  await tick();
  panel?.querySelector("button")?.focus();
}

function onToggle() {
  if (panel?.matches(":popover-open")) {
    position();
    void navigate("menu");
  }
}
</script>

<svelte:window
  onkeydown={(event) => {
    if (event.key === "Escape" && panel?.matches(":popover-open")) {
      event.preventDefault();
      panel.hidePopover();
      trigger?.focus();
    }
  }}
  onresize={() => { if (panel?.matches(":popover-open")) position(); }} />

<div class="control">
  <button
    type="button"
    role="switch"
    aria-label="Weft"
    aria-checked={$enabled}
    title={$enabled ? "Turn off Weft" : "Turn on Weft"}
    onclick={() => enabled.set(!$enabled)}
  >
    {#if $showName}<span class="name">Weft</span>{/if}
    <span class="track"></span>
  </button>
  {#if $unavailable}<span role="alert">Settings unavailable</span>{/if}
  {#if $enabled}
    <button type="button" class="arrow" aria-label="Weft menu" title="Weft menu"
      bind:this={trigger} popovertarget="weft-panel">
      <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
        <path d="m3 6 5 5 5-5" />
      </svg>
    </button>
    <div id="weft-panel" popover="auto" bind:this={panel} ontoggle={onToggle}>
      {#if view === "menu"}
        <button type="button" onclick={() => navigate("settings")}><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
            <path d="M2 5h2m4 0h6M2 11h6m4 0h2"/><circle cx="6" cy="5" r="2"/><circle cx="10" cy="11" r="2"/>
          </svg> Settings</button>
        <button type="button" onclick={() => navigate("help")}><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
            <circle cx="8" cy="8" r="6.5"/><path d="M6 6a2 2 0 1 1 3 1.7Q8 8.3 8 9.2M8 11.4v.1"/>
          </svg> Help</button>
      {:else}
        <button type="button" class="back" onclick={() => navigate("menu")}>
          <span aria-hidden="true">←</span> Weft menu
        </button>
        {#if view === "settings"}
          <label><input type="checkbox" checked={$showName}
            onchange={async (event) => {
              const input = event.currentTarget;
              await showName.set(input.checked);
              input.checked = $showName;
            }} /> Show Weft name</label>
        {:else}
          <p>Use the switch in the Fabric header to turn Weft on or off. Your choice applies to Fabric tabs in this browser profile.</p>
          <a href="https://github.com/Luanee/weft/issues/new/choose" rel="noopener noreferrer" target="_blank">Report an issue ↗</a>
        {/if}
      {/if}
    </div>
  {/if}
</div>
