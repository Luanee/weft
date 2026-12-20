import { defineContentScript } from "wxt/utils/define-content-script";
import { mountHeader } from "../features/header/mount";
import { attachHeader } from "../integrations/fabric/header";
import { fabricHome } from "../integrations/fabric/site";

export default defineContentScript({
  matches: [`${fabricHome}*`],
  main(ctx) {
    const host = document.createElement("weft-header");
    const dispose = mountHeader(host);
    const detach = attachHeader(host);
    ctx.onInvalidated(() => {
      detach();
      dispose();
    });
  },
});
