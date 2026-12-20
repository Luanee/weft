import { defineConfig } from "wxt";

export default defineConfig({
  srcDir: "src",
  modules: ["@wxt-dev/module-svelte"],
  imports: false,
  manifestVersion: 3,
  manifest: ({ browser }) => ({
    ...(browser === "firefox"
      ? {
          browser_specific_settings: {
            gecko: {
              id: "weft@luanee.github.io",
              data_collection_permissions: { required: ["none"] },
            },
          },
        }
      : {}),
    name: "Weft",
    permissions: ["storage"],
    description: "Weft adds development tools to Microsoft Fabric.",
  }),
});
