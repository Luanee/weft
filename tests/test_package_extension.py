import json
from pathlib import Path

import pytest

from scripts.package_extension import validate


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    manifest = {
        "manifest_version": 3,
        "version": "1.0.0",
        "permissions": ["storage"],
        "icons": {"48": "icon.png"},
        "action": {"default_popup": "popup.html"},
        "content_scripts": [
            {"matches": ["https://app.fabric.microsoft.com/*"], "js": ["content.js"]}
        ],
    }
    for file in ("icon.png", "popup.html", "content.js"):
        (tmp_path / file).touch()
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    return tmp_path


def test_validate_build(folder: Path):
    validate(folder, "chrome", "1.0.0")
    with pytest.raises(ValueError, match="Firefox ID"):
        validate(folder, "firefox", "1.0.0")
    with pytest.raises(ValueError, match="Manifest V3"):
        validate(folder, "chrome", "1.1.0")
    (folder / "content.js").unlink()
    with pytest.raises(ValueError, match="missing content.js"):
        validate(folder, "chrome", "1.0.0")


@pytest.mark.parametrize(
    "change",
    [
        {"permissions": ["storage", "tabs"]},
        {"host_permissions": ["<all_urls>"]},
        {"content_scripts": [{"matches": ["<all_urls>"], "js": ["content.js"]}]},
        {
            "content_scripts": [
                {
                    "matches": ["https://app.fabric.microsoft.com/*"],
                    "all_frames": True,
                    "js": ["content.js"],
                }
            ]
        },
    ],
)
def test_reject_broader_access(folder: Path, change: dict):
    path = folder / "manifest.json"
    path.write_text(json.dumps(json.loads(path.read_text()) | change))
    with pytest.raises(ValueError, match="permissions|Fabric script"):
        validate(folder, "chrome", "1.0.0")
