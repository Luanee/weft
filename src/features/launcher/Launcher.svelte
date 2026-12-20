<script lang="ts">
import { enabled, unavailable } from "../settings/preferences";

let { name, version, home }: { name: string; version: string; home: string } =
  $props();
</script>

<main>
  <header><img src="/icon/48.png" width="32" height="32" alt="" /> {name} <small>v{version}</small></header>
  <label>
    <input type="checkbox" checked={$enabled} onchange={async (event) => {
      const input = event.currentTarget;
      await enabled.set(input.checked);
      input.checked = $enabled;
    }} />
    Enable Weft in Fabric
  </label>
  {#if $unavailable}<p role="alert">Settings unavailable</p>{/if}
  <a href={home} target="_blank" rel="noopener noreferrer">
    Open Microsoft Fabric <span aria-hidden="true">↗</span>
  </a>
</main>

<style>
  main {
    color-scheme: light dark;
    background: Canvas;
    color: CanvasText;
    font: 14px/1.5 "Segoe UI", system-ui, sans-serif;
    width: 240px;
    padding: 18px;
  }
  label { display: flex; gap: 6px; margin-bottom: 16px; }
  input { accent-color: #007464; }
  header, a { display: flex; align-items: center; gap: 10px; }
  header { font-size: 20px; font-weight: 600; margin-bottom: 16px; }
  small { font-size: 12px; font-weight: 400; margin-inline-start: auto; }
  a {
    justify-content: space-between;
    color: white;
    background: #007464;
    border-radius: 6px;
    padding: 9px 12px;
    text-decoration: none;
  }
  a:hover { background: #005e52; }
</style>
