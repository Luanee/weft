"""Build unsigned Weft WebExtension archives from the current checkout."""

import json
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

BROWSERS = ("chrome", "edge", "firefox", "safari")
OUTPUT = Path(".output")


def archives(version: str) -> dict[str, Path]:
    return {browser: OUTPUT / "packages" / f"weft-{version}-{browser}.zip" for browser in BROWSERS}


def validate(folder: Path, browser: str, version: str) -> None:
    manifest = json.loads((folder / "manifest.json").read_text())
    if manifest.get("manifest_version") != 3 or manifest.get("version") != version:
        raise ValueError(f"{browser}: expected Manifest V3 for {version}")
    if manifest.get("permissions") != ["storage"] or any(
        manifest.get(key)
        for key in ("host_permissions", "optional_permissions", "optional_host_permissions")
    ):
        raise ValueError(f"{browser}: unexpected extension permissions")
    scripts = manifest.get("content_scripts", [])
    if (
        len(scripts) != 1
        or scripts[0].get("matches") != ["https://app.fabric.microsoft.com/*"]
        or scripts[0].get("all_frames")
        or not scripts[0].get("js")
    ):
        raise ValueError(f"{browser}: expected one top-frame Fabric script")
    if browser == "firefox":
        gecko = manifest.get("browser_specific_settings", {}).get("gecko", {})
        if not gecko.get("id") or gecko.get("data_collection_permissions") != {
            "required": ["none"]
        }:
            raise ValueError("Check Firefox ID and data collection declaration")

    for name in [
        manifest["action"]["default_popup"],
        *manifest["icons"].values(),
        *scripts[0]["js"],
    ]:
        if not (folder / name).is_file():
            raise ValueError(f"{browser}: missing {name}")


def build() -> None:
    """Build and verify one ZIP per browser. Safari requires separate Apple packaging."""
    from rich.console import Console

    console = Console()
    version = json.loads(Path("package.json").read_text())["version"]
    packages = OUTPUT / "packages"
    packages.mkdir(exist_ok=True, parents=True)
    for browser, destination in archives(version).items():
        subprocess.run(["pnpm", "build", "-b", browser], check=True)
        folder = OUTPUT / f"{browser}-mv3"
        validate(folder, browser, version)
        with ZipFile(destination, "w", ZIP_DEFLATED) as archive:
            for path in sorted(folder.rglob("*")):
                if path.is_file() and not path.name.startswith("."):
                    archive.write(path, path.relative_to(folder))
        console.print(f"[green]Built[/] {destination}")


if __name__ == "__main__":
    import typer

    typer.run(build)
