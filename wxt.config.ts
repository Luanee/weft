import { defineConfig } from "wxt";

export default defineConfig({
  srcDir: "src",
  modules: ["@wxt-dev/module-svelte"],
  imports: false,
  manifestVersion: 3,
  manifest: {
    name: "Weft",
    description: "Weft adds development tools to Microsoft Fabric.",
  },
});
