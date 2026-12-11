"""The social preview: the images kept in the repository, and the page they are drawn from.

Chrome draws the images, so no test builds them: the tests read what is committed. The page is drawn
like the website, and nothing but these tests keeps the two alike: its colours and its fonts are those of
the style sheet, its history the one of the build, its sentence the one of the README.
"""

import html
from pathlib import Path
import re
import struct

import pytest

from tools import ROOT
from tools.build import history
from tools.languages import LANGUAGES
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
THEME: Path = ROOT / "theme"
# a custom property of a style sheet: its name, and its value up to the semicolon
PROPERTY: re.Pattern[str] = re.compile(pattern=r"(--[\w-]+):\s*([^;]+);")
# a colour written in a rule, and not taken from a property
COLOUR: re.Pattern[str] = re.compile(pattern=r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(")


def properties(css: str, selector: str) -> dict[str, str]:
    """The custom properties of a block of a style sheet, each value on one line."""
    block: re.Match[str] | None = re.search(
        pattern=rf"(?ms)^ *{re.escape(pattern=selector)} \{{$(.*?)^ *\}}$", string=css
    )
    assert block, f"no block {selector}"
    plain: str = re.sub(pattern=r"/\*.*?\*/", repl="", string=block[1], flags=re.DOTALL)
    return {
        name: " ".join(value.split()) for name, value in PROPERTY.findall(string=plain)
    }


def drawing(svg: str) -> tuple[list[str], list[tuple[str, ...]]]:
    """The lines of a history, and its commits: what each is, where it stands, its size."""
    lines: list[str] = re.findall(pattern=r'<path[^>]*? d="([^"]+)"', string=svg)
    commits: list[tuple[str, ...]] = re.findall(
        pattern=r'<circle(?: class="(\w+)")? cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"',
        string=svg,
    )
    return lines, commits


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


@pytest.mark.parametrize(argnames="theme", argvalues=THEMES)
def test_the_page_takes_its_colours_and_its_fonts_from_the_website(theme: str) -> None:
    """A colour that changes on the website changes here too: the image is drawn like it."""
    page: str = SOURCE.read_text(encoding="utf-8")
    screen: str = (THEME / "screen.css").read_text(encoding="utf-8")
    base: str = (THEME / "base.css").read_text(encoding="utf-8")
    # a page of the website reads base.css, then screen.css, whose dark theme replaces colours
    website: dict[str, str] = properties(css=base, selector=":root") | properties(
        css=screen, selector=":root"
    )
    drawn: dict[str, str] = properties(css=page, selector=":root")
    if theme == "dark":
        website |= properties(css=screen, selector=':root[data-theme="dark"]')
    else:
        drawn |= properties(css=page, selector=":root:target")
    assert {"--surface", "--ink", "--accent", "--font-sans", "--font-mono"} <= set(
        drawn
    )
    assert {name: website.get(name) for name in drawn} == drawn


def test_the_page_has_no_colour_of_its_own() -> None:
    """Outside the two blocks the test above compares, a rule names a property, never a colour."""
    page: str = SOURCE.read_text(encoding="utf-8")
    rest: str = re.sub(
        pattern=r"(?ms)^ *:root(?::target)? \{$.*?^ *\}$", repl="", string=page
    )
    assert ":root" not in rest
    # the mask of the history: opaque is written as black, and draws no black
    assert COLOUR.findall(string=rest) == ["#000"]
    assert "mask-image: linear-gradient(to right, transparent, #000 45%);" in rest


def test_the_history_of_the_page_is_the_one_of_the_website() -> None:
    page: str = SOURCE.read_text(encoding="utf-8")
    drawn: re.Match[str] | None = re.search(
        pattern=r'<svg class="history".*?</svg>', string=page, flags=re.DOTALL
    )
    assert drawn
    lines, commits = drawing(svg=history())
    assert lines
    # the last commit is HEAD, on its halo: the one thing in orange
    assert [commit[0] for commit in commits[-2:]] == ["halo", "head"]
    assert drawing(svg=drawn[0]) == (lines, commits)


def test_the_title_and_the_sentence_of_the_page_are_those_of_the_readme() -> None:
    page: str = SOURCE.read_text(encoding="utf-8")
    readme: str = (ROOT / "README.md").read_text(encoding="utf-8")
    title: re.Match[str] | None = re.search(pattern=r"<h1>(.*?)</h1>", string=page)
    sentence: re.Match[str] | None = re.search(
        pattern=r'<p class="lead">(.*?)</p>', string=page
    )
    # the README has an emoji before its title, as every heading of GitHub; the website has none
    written: re.Match[str] | None = re.search(
        pattern=r"(?m)^# \S+ (.+)$\n\n^\*\*(.+)\*\*$", string=readme
    )
    assert title
    assert sentence
    assert written
    assert (title[1], html.unescape(s=sentence[1])) == (written[1], written[2])


def test_the_page_names_every_language_of_the_registry() -> None:
    page: str = SOURCE.read_text(encoding="utf-8")
    line: re.Match[str] | None = re.search(
        pattern=r'<p class="meta">\s*<span>(.*?)</span>', string=page
    )
    assert line
    assert line[1].split(sep=" · ") == [language.name for language in LANGUAGES]
