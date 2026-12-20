"""Apply a fixed set of labels from GitHub event data."""

import json
import os
import re
import subprocess
from pathlib import Path

BROWSERS = {"Chrome", "Edge", "Firefox", "Safari"}
KINDS = {
    "Bug fix": "bug",
    "Feature or improvement": "enhancement",
    "Documentation": "documentation",
    "Maintenance": "maintenance",
    "Internal tooling": "internal",
}


def template_labels(body: str, *, is_pr: bool) -> set[str]:
    if not is_pr:
        selection = re.search(r"^### Affected browsers[ \t]*\r?\n\s*([^\r\n]+)", body, re.MULTILINE)
        if not selection:
            return set()
        names = {name.strip() for name in selection[1].split(",")}
        return {f"browser: {name.lower()}" for name in names & BROWSERS}

    labels = set()
    section = ""
    for line in body.splitlines():
        if line.startswith("#"):
            section = line.strip()
        choice = re.fullmatch(r"- \[[xX]\] (.+)", line)
        if not choice:
            continue
        name = choice[1].strip()
        if section == "## Change type" and name in KINDS:
            labels.add(KINDS[name])
        if section == "## Affected browsers" and name in BROWSERS:
            labels.add(f"browser: {name.lower()}")
    return labels


def main() -> None:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    is_pr = "pull_request" in event
    item = event["pull_request" if is_pr else "issue"]
    labels = template_labels(item.get("body") or "", is_pr=is_pr)
    if labels:
        subprocess.run(
            [
                "gh",
                "api",
                "--method",
                "POST",
                f"repos/{os.environ['GITHUB_REPOSITORY']}/issues/{item['number']}/labels",
                "--input",
                "-",
            ],
            input=json.dumps({"labels": sorted(labels)}),
            text=True,
            check=True,
        )


if __name__ == "__main__":
    main()
