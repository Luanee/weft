import json
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from scripts import changelog


def pull(number: int, sha: str, label: str) -> dict:
    return {
        "number": number,
        "title": f"Change {number}",
        "author": "sam",
        "merged_at": f"2026-03-{number:02}",
        "labels": [label],
        "branch": f"feat/change-{number}",
        "repo": "example/weft",
        "merge_commit_sha": sha,
    }


def test_reconcile_and_publish(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.chdir(tmp_path)
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("GITHUB_REPOSITORY", "example/weft")
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(tmp_path / "event.json"))
    git = changelog.git
    git("init", "--initial-branch=main")
    git("config", "user.name", "Pit Nahrstedt")
    git("config", "user.email", "pit.nahrstedt@outlook.de")
    git("init", "--bare", "origin.git")
    git("remote", "add", "origin", str(tmp_path / "origin.git"))
    changelog.NOTES.parent.mkdir()
    changelog.NOTES.write_text(changelog.HEADER)
    changelog.PACKAGE.write_text('{"name": "weft"}')
    git("add", str(changelog.NOTES), "package.json")
    git("commit", "-m", "chore: initialize")
    pulls = []
    for number, label in enumerate(["bug", "enhancement", "documentation", "internal", "ui"], 1):
        git("commit", "--allow-empty", "-m", f"feat: change {number}")
        pulls.append(pull(number, git("rev-parse", "HEAD"), label))

    # Substitute only GitHub requests. Commits, pushes and tags use real local repositories.
    check_output = subprocess.check_output
    run = subprocess.run
    releases = {}

    def github_api(args, **kwargs):
        if args[0] == "gh":
            assert args[1] == "api" and "--paginate" in args
            return "\n".join(json.dumps(pr) for pr in pulls)
        return check_output(args, **kwargs)

    def github_release(args, **kwargs):
        if args[0] != "gh":
            return run(args, **kwargs)
        assert args[1] == "release"
        tag = args[3]
        if args[2] == "view":
            return subprocess.CompletedProcess(args, int(tag not in releases))
        assert args[2] == "create" and tag not in releases
        if tag == "v0.1.0" and not (tmp_path / "retried").exists():
            (tmp_path / "retried").touch()
            raise subprocess.CalledProcessError(1, args)
        assert set(args[4:8]) == {str(path) for path in changelog.archives(tag[1:]).values()}
        releases[tag] = kwargs["input"]
        return subprocess.CompletedProcess(args, 0)

    with (
        patch.object(subprocess, "check_output", github_api),
        patch.object(subprocess, "run", github_release),
    ):
        pulls.append(pull(99, "not-on-main", "bug"))
        changelog.update()
        first = git("rev-parse", "HEAD")
        changelog.update()
        assert git("rev-parse", "HEAD") == first
        assert git("diff", "--name-only", "HEAD^", "HEAD") == "docs/release-notes.md"
        last = pulls.pop(4)
        with pytest.raises(SystemExit, match="Missing merged PRs"):
            changelog.update()
        pulls.insert(4, last)
        pulls[0]["title"] = "Fix stale reports"
        changelog.update()
        notes = changelog.NOTES.read_text()
        assert notes.count("PR [#") == 5
        assert "Fix stale reports" in notes and "Change 1" not in notes
        assert "### Features" in notes and "### Fixes" in notes and "### Other" in notes

        for version in ("0.1.0", "0.1.1"):
            with pytest.raises(SystemExit, match="higher"):
                changelog.update("0.0.0")
            changelog.update(version)
            assert json.loads(changelog.PACKAGE.read_text())["version"] == version
            git("commit", "-am", f"chore: release {version}")
            sha = git("rev-parse", "HEAD")
            event = {"pull_request": {"merge_commit_sha": sha}}
            (tmp_path / "event.json").write_text(json.dumps(event))
            with pytest.raises(SystemExit, match="Missing browser packages"):
                changelog.publish()
            for asset in changelog.archives(version).values():
                asset.parent.mkdir(parents=True, exist_ok=True)
                asset.touch()
            if version == "0.1.0":
                with pytest.raises(subprocess.CalledProcessError):
                    changelog.publish()
                assert git("rev-parse", "v0.1.0^{commit}") == sha
            changelog.publish()
            changelog.publish()
            assert git("rev-parse", f"v{version}^{{commit}}") == sha
            assert git("tag", "--list", f"v{version}") == f"v{version}"
            pulls.append({**pull(6, sha, "maintenance"), "branch": "release/weft"})
            changelog.update()
            with pytest.raises(SystemExit, match="no unreleased"):
                changelog.update("1.0.0")
            if version == "0.1.0":
                git("commit", "--allow-empty", "-m", "fix: follow-up")
                pulls.append(pull(7, git("rev-parse", "HEAD"), "bug"))
                changelog.update()

    assert releases["v0.1.0"].count("PR [#") == 5
    assert releases["v0.1.1"].count("PR [#") == 1
    assert "Change 7" in releases["v0.1.1"]
    assert changelog.NOTES.read_text().count("PR [#") == 6
