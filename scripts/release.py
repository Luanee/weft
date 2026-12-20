"""Preview or tag one Weft release for all browsers."""

import re
import subprocess
from typing import Annotated

import typer
from rich.console import Console

console = Console()


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def main(
    version: str, tag: Annotated[bool, typer.Option("--tag", help="Create the local tag.")] = False
) -> None:
    """Preview a release from main. Supply a version such as 0.1.0."""
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise typer.BadParameter("Use a version like 0.1.0.")

    name = f"v{version}"
    try:
        if git("branch", "--show-current") != "main" or git("status", "--porcelain"):
            raise typer.BadParameter("Run from a clean main checkout.")
        commit = git("rev-parse", "HEAD")
        if git("tag", "--list", name):
            raise typer.BadParameter(f"Tag {name} already exists.")
        console.print(f"Weft {name} · {commit[:12]} · Chrome, Edge, Firefox, Safari", style="bold")
        if not tag:
            console.print("Preview only. Add --tag to create the local tag.")
            return
        git("tag", "-a", name, commit, "-m", f"Weft {name}")
        console.print(f"Created {name} locally. Publish with git push origin {name}")
    except subprocess.CalledProcessError as error:
        raise typer.Exit(1) from error


if __name__ == "__main__":
    typer.run(main)
