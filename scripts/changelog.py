"""Maintain the unreleased section and publish only reviewed release snapshots."""

import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from scripts.package_extension import archives

NOTES = Path("docs/release-notes.md")
PACKAGE = Path("package.json")
HEADER = "# Release notes\n\n## Latest Changes\n"
PR_LINK = re.compile(r"PR \[#(\d+)\]\(")
SECTIONS = {
    "enhancement": "Features",
    "bug": "Fixes",
    "documentation": "Docs",
    "internal": "Internal",
    "maintenance": "Internal",
}
IDENTITY = ["-c", "user.name=Pit Nahrstedt", "-c", "user.email=pit.nahrstedt@outlook.de"]


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def merged_pulls(repository: str) -> list[dict]:
    # Rebuild from merged PRs so a retry or a burst of merges cannot drop an entry.
    commits = set(git("rev-list", "--first-parent", "HEAD").splitlines())
    rows = subprocess.check_output(
        [
            "gh",
            "api",
            "--paginate",
            f"repos/{repository}/pulls?state=closed&base=main&per_page=100",
            "--jq",
            """.[] | select(.merged_at != null) |
                {number, title, merged_at, merge_commit_sha, author: .user.login,
                 labels: [.labels[].name], branch: .head.ref, repo: .head.repo.full_name} | @json""",
        ],
        text=True,
    )
    pulls = []
    for line in rows.splitlines():
        pr = json.loads(line)
        if pr["repo"] == repository and pr["branch"] == "release/weft":
            continue
        if pr["merge_commit_sha"] in commits:
            pulls.append(pr)
    return pulls


def render(pulls: list[dict], history: str, repository: str) -> str:
    published = set(PR_LINK.findall(history))
    groups: dict[str, list[str]] = {}
    for pr in sorted(pulls, key=lambda p: (p["merged_at"], p["number"]), reverse=True):
        number = pr["number"]
        if str(number) in published:
            continue
        section = next((name for label, name in SECTIONS.items() if label in pr["labels"]), "Other")
        title = " ".join(pr["title"].split())
        title = re.sub(r"([\\\[\]_*<>~`])", r"\\\1", title)
        link = f"PR [#{number}](https://github.com/{repository}/pull/{number})"
        author = pr["author"]
        credit = f" by [@{author}](https://github.com/{author})" if author else ""
        groups.setdefault(section, []).append(f"- {title} ({link}{credit})")
        published.add(str(number))

    return "\n\n".join(
        f"### {name}\n\n" + "\n".join(groups[name])
        for name in dict.fromkeys([*SECTIONS.values(), "Other"])
        if name in groups
    )


def version_tuple(version: str) -> tuple[int, ...]:
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise SystemExit("Use a version such as 0.1.0.")
    return tuple(map(int, version.split(".")))


def prepare(version: str, latest: str, history: str) -> None:
    package = json.loads(PACKAGE.read_text())
    if version_tuple(version) <= version_tuple(package.get("version", "0.0.0")):
        raise SystemExit("Choose a version higher than the current package version.")
    if git("tag", "--list", f"v{version}"):
        raise SystemExit(f"Tag v{version} already exists.")
    if not latest:
        raise SystemExit("There are no unreleased pull requests.")

    package["version"] = version
    PACKAGE.write_text(json.dumps(package, indent=2, ensure_ascii=False) + "\n")
    date = datetime.now(UTC).date()
    heading = f"## {version} ({date})"
    NOTES.write_text(f"{HEADER}\n{heading}\n\n{latest}\n{history}")
    body = Path(os.environ["RUNNER_TEMP"]) / "release-body.md"
    body.write_text(f"Merging publishes Weft v{version} from the merge commit.\n\n{latest}\n")


def update(version: str | None = None) -> None:
    repository = os.environ["GITHUB_REPOSITORY"]
    original = NOTES.read_text()
    if not original.startswith(HEADER):
        raise SystemExit(f"Expected the Latest Changes section in {NOTES}.")
    pending, separator, archived = original[len(HEADER) :].partition("\n## ")
    history = separator + archived
    latest = render(merged_pulls(repository), history, repository)
    # A partial API response must never silently erase an unreleased entry.
    previous = set(PR_LINK.findall(pending))
    current = set(PR_LINK.findall(latest))
    if missing := previous - current:
        raise SystemExit(f"Missing merged PRs {sorted(missing)}. Retry after GitHub catches up.")
    if version is not None:
        prepare(version, latest, history)
        return
    content = HEADER + (f"\n{latest}\n" if latest else "") + history
    if content == original:
        print("Release notes are current.")
        return
    NOTES.write_text(content)
    git(*IDENTITY, "commit", "-m", "docs: update release notes", "--only", "--", str(NOTES))
    git("push", "origin", "HEAD:refs/heads/main")


def publish() -> None:
    version = json.loads(PACKAGE.read_text())["version"]
    version_tuple(version)
    tag = f"v{version}"
    commit = git("rev-parse", "HEAD")
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    if commit != event["pull_request"]["merge_commit_sha"]:
        raise SystemExit("Expected the release PR merge commit.")
    sections = NOTES.read_text().split("\n## ", 3)
    if len(sections) < 3:
        raise SystemExit("Missing versioned release notes.")
    section = sections[2]
    heading, _, body = section.partition("\n")
    if not heading.startswith(f"{version} (") or not body.strip():
        raise SystemExit("The latest release notes do not match the package version.")
    assets = list(archives(version).values())
    if not all(path.is_file() for path in assets):
        raise SystemExit("Missing browser packages for this version.")
    if git("tag", "--list", tag):
        if git("rev-parse", f"refs/tags/{tag}^{{commit}}") != commit:
            raise SystemExit(f"{tag} already points to another commit.")
        existing = subprocess.run(["gh", "release", "view", tag, "--json", "url"], check=False)
        if existing.returncode == 0:
            return
    else:
        git(*IDENTITY, "tag", "-a", tag, commit, "-m", f"Weft {tag}")
        git("push", "origin", f"refs/tags/{tag}")
    subprocess.run(
        [
            "gh",
            "release",
            "create",
            tag,
            *map(str, assets),
            "--verify-tag",
            "--title",
            f"Weft {tag}",
            "--notes-file",
            "-",
        ],
        input=body.strip(),
        text=True,
        check=True,
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["publish"]:
        publish()
    elif sys.argv[1:] == ["prepare"]:
        update(os.environ["RELEASE_VERSION"])
    elif sys.argv[1:] == ["update"]:
        update()
    else:
        raise SystemExit("Expected update, prepare, or publish.")
