---
title: Installation and compatibility
description: Load a development build of Weft and test the switch in the Microsoft Fabric header.
---

# Try Weft in Microsoft Fabric

Weft starts **off**. After installation, reload [Microsoft Fabric](https://app.fabric.microsoft.com/)
and look for **Weft** in the top bar. Turn it on and select the arrow to open
**Settings** or **Help**.

## Get a build

Choose the ZIP for your browser from a [GitHub Release](https://github.com/Luanee/weft/releases)
when available. To try a change before release, download **weft-packages** from
a successful [Quality run](https://github.com/Luanee/weft/actions/workflows/quality.yml)
and extract the outer archive. Only load builds from a revision you trust.

You can also build from source. Start in a [worktree](git.md) with Node.js 22,
pnpm 10.20.0 and uv.

```sh title="Build all four browsers"
pnpm install --frozen-lockfile
uv run --locked python -m scripts.package_extension
```

The unpacked folders are in `.output/`. The four ZIPs are in `.output/packages/`.

## Load your browser's build

If you downloaded a ZIP, extract it first. Select the folder that contains
`manifest.json` directly. On macOS, press `⌘` + `Shift` + `.` in Finder
to show hidden folders such as `.output`.

=== "Chrome"

    1. Open `chrome://extensions` and turn on **Developer mode**.
    2. Choose **Load unpacked** and select the extracted Chrome folder or
       `.output/chrome-mv3/`.

    [Chrome developer guide](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world)

=== "Edge"

    1. Open `edge://extensions` and turn on **Developer mode**.
    2. Choose **Load unpacked** and select the extracted Edge folder or
       `.output/edge-mv3/`.

    [Edge developer guide](https://learn.microsoft.com/en-us/microsoft-edge/extensions/getting-started/extension-sideloading)

=== "Firefox"

    1. Open `about:debugging#/runtime/this-firefox`.
    2. Choose **Load Temporary Add-on** and select `manifest.json` inside
       the extracted Firefox folder or `.output/firefox-mv3/`.

    Restarting Firefox removes the temporary extension.
    [Firefox developer guide](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/)

=== "Safari"

    1. In macOS Safari, open **Settings → Advanced** and show features for web developers.
    2. In **Settings → Developer**, choose **Add Temporary Extension**.
    3. Select the extracted Safari folder or `.output/safari-mv3/`.
       Enable Weft under **Extensions** and allow access to the Fabric site.

    The ZIP contains the web extension files. Distribution through Apple requires
    separate packaging and signing. [Safari developer guide](https://developer.apple.com/documentation/safariservices/running-your-safari-web-extension)

## Check the switch

1. Open two Fabric tabs in the same browser profile. Turn on Weft in one.
2. Open the arrow menu and choose **Settings**. Clear **Show Weft name**
   to keep only the switch and arrow.
3. Turn Weft off in the second tab. The menu closes in the first tab,
   and both switches stay available. Reload to confirm your choice persists.

The switch controls Weft inside Fabric. To remove site access or disable the
extension completely, use the browser's extension manager.

## Compatibility and privacy

Quality checks build all four Manifest V3 packages. The automated header test
loads the extension in Chromium against a local example page. A signed-in
Fabric session and native runs in Edge, Firefox and Safari still need manual verification.

Weft runs its page integration only on `https://app.fabric.microsoft.com/*`.
It saves your on/off choice and name visibility in local extension storage. It sends no analytics and reads no workspace items.

??? question "The switch is missing"

    Check site access, reload the Fabric tab and use the Weft toolbar popup
    to check activation. If Fabric's header has changed, Weft may have nowhere
    to mount the switch. [Report a problem](https://github.com/Luanee/weft/issues/new/choose)
    with the browser and Weft versions. Remove tenant names, account details
    and workspace identifiers from screenshots.
