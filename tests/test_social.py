"""The social preview: the images kept in the repository, and the page they are drawn from.

Chrome draws the images, so no test builds them: the tests read what is committed.
"""

import html
from pathlib import Path
import re
import struct

import pytest

from tools import ROOT
from tools.social import (
    HEIGHT,
    MAX_BYTES,
    PNG_SIGNATURE,
    SCALE,
    SOURCE,
    THEMES,
    WIDTH,
    address_of,
    image_of,
    png_size,
    problems,
)

ROW: re.Pattern[str] = re.compile(
    pattern=r"<code>(?P<command>.*?)</code>\s*<span>(?P<description>.*?)</span>"
)


def fake_png(path: Path, width: int, height: int, padding: int = 0) -> Path:
    """A file with the header of a PNG of that size: enough for png_size and problems."""
    header: bytes = PNG_SIGNATURE + struct.pack(">I4sII", 13, b"IHDR", width, height)
    path.write_bytes(header + bytes(padding))
    return path


@pytest.mark.parametrize(argnames="theme", argvalues=THEMES)
def test_the_committed_image_fits_github(theme: str) -> None:
    image: Path = image_of(theme=theme)
    assert image.is_file(), f"{image.name} is missing: run `make social`"
    assert problems(image=image) == []


def test_png_size_reads_the_header(tmp_path: Path) -> None:
    image: Path = fake_png(path=tmp_path / "image.png", width=2560, height=1280)
    assert png_size(path=image) == (2560, 1280)


def test_png_size_refuses_another_file(tmp_path: Path) -> None:
    other: Path = tmp_path / "image.png"
    other.write_text(data="<svg/>", encoding="utf-8")
    with pytest.raises(expected_exception=ValueError, match="not a PNG"):
        png_size(path=other)


def test_an_image_of_another_size_is_a_problem(tmp_path: Path) -> None:
    image: Path = fake_png(path=tmp_path / "small.png", width=WIDTH, height=HEIGHT)
    found: list[str] = problems(image=image)
    assert len(found) == 1
    assert f"not {WIDTH * SCALE} x {HEIGHT * SCALE}" in found[0]


def test_an_image_github_refuses_is_a_problem(tmp_path: Path) -> None:
    image: Path = fake_png(
        path=tmp_path / "heavy.png",
        width=WIDTH * SCALE,
        height=HEIGHT * SCALE,
        padding=MAX_BYTES,
    )
    found: list[str] = problems(image=image)
    assert len(found) == 1
    assert f"the limit is {MAX_BYTES}" in found[0]


def test_the_light_theme_is_the_page_with_a_fragment() -> None:
    page: str = SOURCE.read_text(encoding="utf-8")
    assert address_of(theme="dark").endswith("/social-preview.html")
    assert address_of(theme="light").endswith("/social-preview.html#light")
    assert '<html lang="en" id="light">' in page
    assert ":root:target" in page


def test_the_commands_of_the_page_are_rows_of_the_cheat_sheet() -> None:
    page: str = SOURCE.read_text(encoding="utf-8")
    readme: str = (ROOT / "README.md").read_text(encoding="utf-8")
    rows: list[re.Match[str]] = list(ROW.finditer(string=page))
    assert rows, "the page shows no command"
    for row in rows:
        command: str = html.unescape(
            s=re.sub(pattern=r"<[^>]+>", repl="", string=row["command"])
        )
        line: re.Pattern[str] = re.compile(
            pattern=rf"^{re.escape(pattern=command)} +# {re.escape(pattern=row['description'])}$",
            flags=re.MULTILINE,
        )
        assert line.search(string=readme), f"README.md has no row `{command}`"
