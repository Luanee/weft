import json
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest
import typer
from typer.testing import CliRunner

from scripts import release, sync_labels
from scripts.template_labels import template_labels

runner = CliRunner()
catalog = json.loads(sync_labels.CATALOG.read_text(encoding="utf-8"))


def test_sync_labels():
    app = typer.Typer()
    app.command()(sync_labels.main)
    with patch("scripts.sync_labels.subprocess.run") as run:
        assert runner.invoke(app, ["invalid"]).exit_code != 0
        assert runner.invoke(app, ["example/weft", "--dry-run"]).exit_code == 0
        run.assert_not_called()
        assert runner.invoke(app, ["example/weft"]).exit_code == 0
        assert [call.args[0][3] for call in run.call_args_list] == [
            item["name"] for item in catalog
        ]
        for call in run.call_args_list:
            assert call.args[0][4:6] == ["--repo", "example/weft"]
            assert "--force" in call.args[0]


def test_labels_match_templates():
    template = sync_labels.CATALOG.with_name("pull_request_template.md").read_text(encoding="utf-8")
    assert not template_labels(template, is_pr=True)
    selected = template_labels(template.replace("[ ]", "[X]"), is_pr=True)
    assert selected == {
        "bug",
        "enhancement",
        "documentation",
        "maintenance",
        "internal",
        "browser: chrome",
        "browser: edge",
        "browser: firefox",
        "browser: safari",
    }
    assert selected <= {label["name"] for label in catalog}
    report = "### Affected browsers\r\n\r\nFirefox, Safari, Other\r\n\r\n### Version\r\nChrome"
    assert template_labels(report, is_pr=False) == {"browser: firefox", "browser: safari"}
    assert not template_labels("## Change type\n- [x] blocked", is_pr=True)


def test_release_only_tags_clean_main_on_request(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.chdir(tmp_path)
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(key, raising=False)

    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], text=True).strip()

    git("init", "--initial-branch=main")
    git("config", "user.name", "Pit Nahrstedt")
    git("config", "user.email", "pit.nahrstedt@outlook.de")
    git("commit", "--allow-empty", "-m", "chore: initialize fixture")
    app = typer.Typer()
    app.command()(release.main)

    assert runner.invoke(app, ["0.1.0"]).exit_code == 0
    assert runner.invoke(app, ["0.1", "--tag"]).exit_code != 0
    git("switch", "-c", "feat/preview")
    assert runner.invoke(app, ["0.1.0", "--tag"]).exit_code != 0
    git("switch", "main")
    change = tmp_path / "draft"
    change.touch()
    assert runner.invoke(app, ["0.1.0", "--tag"]).exit_code != 0
    change.unlink()
    assert not git("tag")
    assert runner.invoke(app, ["0.1.0", "--tag"]).exit_code == 0
    assert git("tag") == "v0.1.0"
    assert git("rev-parse", "v0.1.0^{commit}") == git("rev-parse", "main")
    assert runner.invoke(app, ["0.1.0", "--tag"]).exit_code != 0
