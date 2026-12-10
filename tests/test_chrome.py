import hashlib
from pathlib import Path

import pytest

from tools import chrome
from tools.chrome import capture, find_chrome
from tools.social import png_size

# a square on a white page, in the colour it is given
PAGE = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>A square</title>
    <style>
      body {{
        margin: 0;
        background: #fff;
      }}

      div {{
        width: 60px;
        height: 60px;
        background: {colour};
      }}
    </style>
  </head>
  <body>
    <div></div>
  </body>
</html>
"""
BEFORE = "#000"
AFTER = "#2a7"


@pytest.fixture
def no_browser(monkeypatch: pytest.MonkeyPatch) -> None:
    """A machine without the variable and without any of the browsers."""
    monkeypatch.delenv(name="CHROME", raising=False)
    monkeypatch.setattr(target=chrome, name="CANDIDATES", value=("no-such-browser",))


@pytest.fixture
def browser() -> str:
    """The browser of this machine: without one, nothing is drawn."""
    try:
        return find_chrome()
    except SystemExit:
        pytest.skip(reason="no browser on this machine")


def drawn(browser: str, folder: Path, name: str, page: str) -> str:
    """The picture the browser draws of a page: what tells it from another picture."""
    source: Path = folder / f"{name}.html"
    source.write_text(data=page, encoding="utf-8")
    image: Path = folder / f"{name}.png"
    capture(
        chrome=browser,
        address=source.as_uri(),
        image=image,
        width=120,
        height=90,
        scale=2,
    )
    assert png_size(path=image) == (240, 180)
    return hashlib.sha256(image.read_bytes()).hexdigest()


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


def test_a_page_is_drawn_as_it_is_and_the_same_each_time(
    browser: str, tmp_path: Path
) -> None:
    """A picture is committed: one page has one picture, and another page another."""
    before: str = drawn(
        browser=browser,
        folder=tmp_path,
        name="before",
        page=PAGE.format(colour=BEFORE),
    )
    again: str = drawn(
        browser=browser,
        folder=tmp_path,
        name="again",
        page=PAGE.format(colour=BEFORE),
    )
    after: str = drawn(
        browser=browser,
        folder=tmp_path,
        name="after",
        page=PAGE.format(colour=AFTER),
    )
    assert before == again
    assert before != after
