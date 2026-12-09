from pathlib import Path

import pytest

from tools import chrome
from tools.chrome import find_chrome


@pytest.fixture
def no_browser(monkeypatch: pytest.MonkeyPatch) -> None:
    """A machine without the variable and without any of the browsers."""
    monkeypatch.delenv(name="CHROME", raising=False)
    monkeypatch.setattr(target=chrome, name="CANDIDATES", value=("no-such-browser",))


def test_the_variable_names_the_browser(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(name="CHROME", value="/opt/browser")
    assert find_chrome() == "/opt/browser"


@pytest.mark.usefixtures("no_browser")
def test_a_browser_is_found_by_its_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    binary: Path = tmp_path / "Chromium"
    binary.write_text(data="", encoding="utf-8")
    monkeypatch.setattr(
        target=chrome, name="CANDIDATES", value=("no-such-browser", str(object=binary))
    )
    assert find_chrome() == str(object=binary)


@pytest.mark.usefixtures("no_browser")
def test_a_browser_is_found_on_the_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    binary: Path = tmp_path / "no-such-browser"
    binary.write_text(data="#!/bin/sh\n", encoding="utf-8")
    binary.chmod(mode=0o755)
    monkeypatch.setenv(name="PATH", value=str(object=tmp_path))
    assert find_chrome() == str(object=binary)


@pytest.mark.usefixtures("no_browser")
def test_a_machine_without_browser_is_told_what_to_set() -> None:
    with pytest.raises(expected_exception=SystemExit, match="CHROME=/path/to/chrome"):
        find_chrome()
