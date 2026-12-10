import hashlib
from pathlib import Path
import re
import subprocess

import pytest

from tools import ROOT, chrome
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
# the same square, on its way from one colour to the other when the page is loaded: the script asks
# for its style first, as a browser that has drawn the page once has it, so the change is a motion
MOVING = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>A square that changes</title>
    <style>
      body {{
        margin: 0;
        background: #fff;
      }}

      div {{
        width: 60px;
        height: 60px;
        background: {before};
        transition: background-color 3s linear;
      }}

      div.arrived {{
        background: {after};
      }}
    </style>
  </head>
  <body>
    <div></div>
    <script>
      const square = document.querySelector("div");
      void getComputedStyle(square).backgroundColor;
      square.className = "arrived";
    </script>
  </body>
</html>
"""
# a time of a style sheet, and the declarations that give one to a motion
TIME = re.compile(pattern=r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b")
MOTION = re.compile(
    pattern=r"(?:^|[\s;{])(?:transition|animation)(?:-delay|-duration)?\s*:([^;}]+)"
)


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


def motion(css: str) -> int:
    """The milliseconds a style sheet gives to its transitions and animations, one after the other."""
    total: float = 0
    for declared in MOTION.findall(string=css):
        for amount, unit in TIME.findall(string=declared):
            total += float(amount) * (1000 if unit == "s" else 1)
    return round(number=total)


def test_the_times_of_a_style_sheet_are_added() -> None:
    css = """
    .ring { transition: box-shadow 0.15s; }
    .line { animation: draw 1.5s cubic-bezier(0.3, 0.6, 0.2, 1) both; }
    .dot { animation-delay: calc(0.25s + var(--at, 0) * 1.1s); transition-duration: 200ms; }
    .still { animation: none; width: 3s; }
    """
    assert motion(css=css) == 150 + 1500 + 250 + 1100 + 200


def test_a_picture_is_taken_of_a_page_at_rest(browser: str, tmp_path: Path) -> None:
    """The browser takes its picture when a page is loaded, and this one has only started to change.

    The ring of the theme in use did so on the website: now and then, the picture of the READMEs
    showed it half drawn, and was another file.
    """
    moving: str = drawn(
        browser=browser,
        folder=tmp_path,
        name="moving",
        page=MOVING.format(before=BEFORE, after=AFTER),
    )
    arrived: str = drawn(
        browser=browser,
        folder=tmp_path,
        name="arrived",
        page=PAGE.format(colour=AFTER),
    )
    assert moving == arrived


def test_every_motion_of_the_website_ends_before_the_picture() -> None:
    """A longer animation than the time a page is given would be drawn in its middle."""
    sheets: list[Path] = sorted((ROOT / "theme").glob(pattern="*.css"))
    longest: int = sum(
        motion(css=sheet.read_text(encoding="utf-8")) for sheet in sheets
    )
    assert longest > 0
    assert longest * 2 <= chrome.AT_REST


def test_the_browser_is_told_to_let_the_page_come_to_rest(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Also where no browser draws: the tests above are skipped there."""
    image: Path = tmp_path / "picture.png"
    asked: list[list[str]] = []

    def run(args: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        asked.append(args)
        image.write_bytes(data=b"")
        return subprocess.CompletedProcess(
            args=args, returncode=0, stdout="", stderr=""
        )

    monkeypatch.setattr(target=chrome.subprocess, name="run", value=run)
    capture(
        chrome="browser",
        address="about:blank",
        image=image,
        width=120,
        height=90,
        scale=2,
    )
    assert f"--virtual-time-budget={chrome.AT_REST}" in asked[0]
