"""Sync Weft's GitHub labels without deleting unrelated labels."""

import json
import re
import subprocess
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

CATALOG = Path(__file__).resolve().parents[1] / ".github" / "labels.json"
console = Console()


def main(repository: str, dry_run: Annotated[bool, typer.Option("--dry-run")] = False) -> None:
    """Create or update labels in OWNER/REPO using the authenticated GitHub CLI."""
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]*/[\w.-]+", repository):
        raise typer.BadParameter("Use OWNER/REPO for the repository.")

    labels = json.loads(CATALOG.read_text(encoding="utf-8"))
    for label in labels:
        name = label["name"]
        if dry_run:
            console.print(name, style=f"bold #{label['color']}")
            continue
        try:
            subprocess.run(
                [
                    "gh",
                    "label",
                    "create",
                    name,
                    "--repo",
                    repository,
                    "--color",
                    label["color"],
                    "--description",
                    label["description"],
                    "--force",
                ],
                check=True,
            )
        except (OSError, subprocess.CalledProcessError) as error:
            console.print(f"Could not sync {name}. Check GitHub CLI access and retry.", style="red")
            raise typer.Exit(1) from error
    action = "Previewed" if dry_run else "Synced"
    console.print(f"{action} {len(labels)} labels for {repository}.")


if __name__ == "__main__":
    typer.run(main)
