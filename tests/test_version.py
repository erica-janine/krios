"""The version string is defined once and every surface reports it."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

import krios
from krios.cli import main

ROOT = Path(__file__).resolve().parents[1]


def test_version_flag_prints_the_package_version_and_user_agents_follow(capsys) -> None:
    with pytest.raises(SystemExit) as stop:
        main(["--version"])
    assert stop.value.code == 0
    assert capsys.readouterr().out.strip() == f"krios {krios.__version__}"
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["version"] == krios.__version__
    for module in ("openalex.py", "zotero.py", "resolve.py"):
        text = (ROOT / "src" / "krios" / "shuriken" / "retrieval" / module).read_text(encoding="utf-8")
        assert "KRIOS-Shuriken/{__version__}" in text, module
        assert "KRIOS-Shuriken/0." not in text and "KRIOS-Shuriken/1." not in text, module
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{krios.__version__}] - " in changelog
