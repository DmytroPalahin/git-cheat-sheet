"""The picture of the READMEs: the images kept in the repository, and the page they are drawn from.

Chrome draws the images, so no test builds them: the tests read what is committed, and build the
website the frames of the page open.
"""

from pathlib import Path

import pytest

from tools import ROOT, screenshot
from tools.screenshot import (
    FRAME,
    HEIGHT,
    MAX_BYTES,
    SOURCE,
    WIDTH,
    address_of,
    broken,
    frames,
    image_of,
    main,
    stage,
)
from tools.social import THEMES, problems


@pytest.fixture(scope="module")
def page(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A copy of the page beside a build of the website, as the tool stages them."""
    return stage(folder=tmp_path_factory.mktemp(basename="screenshot"))


@pytest.mark.parametrize(argnames="theme", argvalues=THEMES)
def test_the_committed_image_fits_a_readme(theme: str) -> None:
    image: Path = image_of(theme=theme)
    assert image.is_file(), f"{image.name} is missing: run `make screenshot`"
    assert problems(image=image, width=WIDTH, height=HEIGHT, limit=MAX_BYTES) == []


def test_the_page_is_staged_where_the_repository_holds_it(page: Path) -> None:
    """The frames name the website by a relative address: it must lead to the build in both places."""
    relative: Path = SOURCE.relative_to(ROOT)
    assert page.as_posix().endswith(relative.as_posix())
    root: Path = page.parents[len(relative.parts) - 1]
    assert (root / "dist" / "site" / "index.html").is_file()
    assert page.read_text(encoding="utf-8") == SOURCE.read_text(encoding="utf-8")


def test_each_frame_opens_a_chapter_of_the_website(page: Path) -> None:
    opened: list[tuple[Path, str]] = frames(page=page)
    # a wide window and a narrow one
    assert len(opened) == 2
    assert broken(page=page) == []
    # two chapters, not twice the same
    assert len({anchor for _, anchor in opened}) == len(opened)


@pytest.mark.parametrize(
    argnames=("address", "problem"),
    argvalues=[
        ("index.html#-no-such-chapter", "no heading has this anchor"),
        ("index.html", "at its top, not at a chapter"),
        ("no/index.html#-branches", "which the website does not have"),
    ],
    ids=["a heading that was renamed", "the top of a page", "a page that is not built"],
)
def test_a_frame_that_shows_no_chapter_is_named(
    page: Path, tmp_path: Path, address: str, problem: str
) -> None:
    """A chapter renamed in the README would leave the top of the page in the picture, unnoticed."""
    text: str = page.read_text(encoding="utf-8")
    opened: str = FRAME.findall(string=text)[0]
    folder: str = opened.rsplit(sep="/", maxsplit=1)[0]
    other: Path = page.with_name(name=f"{tmp_path.name}.html")
    other.write_text(data=text.replace(opened, f"{folder}/{address}"), encoding="utf-8")
    found: list[str] = broken(page=other)
    other.unlink()
    assert len(found) == 1
    assert problem in found[0]


def test_the_site_in_a_frame_takes_the_theme_of_the_picture(page: Path) -> None:
    """Without it the site follows the theme of the machine, and one of the two images is the wrong one."""
    text: str = SOURCE.read_text(encoding="utf-8")
    assert address_of(page=page, theme="dark").endswith("/website.html")
    assert address_of(page=page, theme="light").endswith("/website.html#light")
    assert '<html lang="en" id="light">' in text
    assert ":root:target" in text
    assert "color-scheme: var(--scheme);" in text
    assert ("--scheme: dark;" in text, "--scheme: light;" in text) == (True, True)


def test_a_page_with_a_broken_frame_is_not_drawn(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(name="CHROME", value="/no/such/browser")
    monkeypatch.setattr(
        target=screenshot, name="broken", value=lambda **_: ["a frame opens nothing"]
    )
    monkeypatch.setattr(
        target=screenshot,
        name="capture",
        value=lambda **_: pytest.fail(reason="a broken page was drawn"),
    )
    assert main(argv=[]) == 1
    assert "website.html: a frame opens nothing" in capsys.readouterr().err
