import { mount } from "svelte";
import Launcher from "../../features/launcher/Launcher.svelte";
import { fabricHome } from "../../integrations/fabric/site";
import { extensionInfo } from "../../platform/extension";

mount(Launcher, {
  target: document.body,
  props: { ...extensionInfo(), home: fabricHome },
});
