import re

import pytest
from tools.build import project_version, version


def test_environment_variable_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CHEATSHEET_VERSION", "v9.9.9")
    assert version() == "v9.9.9"


def test_local_builds_are_a_tag_or_a_marked_development_version(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("CHEATSHEET_VERSION", raising=False)
    current = version()
    assert re.fullmatch(r"v\d+\.\d+\.\d+", current) or current.startswith(
        f"v{project_version()}-dev"
    )


def test_project_version_is_semver() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", project_version())
