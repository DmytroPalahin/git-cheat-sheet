"""The picture at the top of the READMEs: the website, in a wide window and in a narrow one.

usage: python -m tools.screenshot [--theme dark] [--theme light]

One source, docs/screenshot/website.html, and one PNG per theme next to it. The page draws nothing of
the website: its two frames open the built site. The site is built for the picture, in a temporary
folder that holds a copy of the page where the repository holds it, and Chrome takes the screenshot, as
for the social preview: 1200 x 680 CSS pixels at twice the density, so 2400 x 1360 px.
"""

from __future__ import annotations

import argparse
import contextlib
import io
from pathlib import Path
import re
import shutil
import sys
import tempfile
from urllib.parse import SplitResult, unquote, urlsplit

from tools import ROOT
from tools.build import build_date, build_site, version
from tools.chrome import capture, find_chrome
from tools.social import SCALE, THEMES, problems

FOLDER: Path = ROOT / "docs" / "screenshot"
SOURCE: Path = FOLDER / "website.html"
# CSS pixels of the page; a README of GitHub shows it about 850 wide
WIDTH = 1200
HEIGHT = 680
# the hook of large files refuses a file of 1024 kB, and a README loads the image with each visit
MAX_BYTES = 1_000_000
FRAME: re.Pattern[str] = re.compile(pattern=r'<iframe src="(?P<address>[^"]+)"')


def image_of(theme: str) -> Path:
    return FOLDER / f"website-{theme}.png"


def address_of(page: Path, theme: str) -> str:
    """Dark is the page as it opens; light is the page opened with #light."""
    fragment: str = "" if theme == THEMES[0] else f"#{theme}"
    return page.resolve().as_uri() + fragment


def frames(page: Path) -> list[tuple[Path, str]]:
    """The file each frame of the page opens, and the anchor it opens it at."""
    found: list[tuple[Path, str]] = []
    for address in FRAME.findall(string=page.read_text(encoding="utf-8")):
        parts: SplitResult = urlsplit(url=address)
        found.append(
            (page.parent / unquote(string=parts.path), unquote(string=parts.fragment))
        )
    return found


def broken(page: Path) -> list[str]:
    """The frames that would not show a chapter: no such page of the website, or no such heading.

    A frame without anchor is one of them: the top of a page prints the version and the date of the
    build, and the picture would change with every commit.
    """
    found: list[str] = []
    for file, anchor in frames(page=page):
        name: str = f"{file.parent.name}/{file.name}"
        if not file.is_file():
            found.append(f"a frame opens {name}, which the website does not have")
        elif not anchor:
            found.append(f"a frame opens {name} at its top, not at a chapter")
        elif f' id="{anchor}"' not in file.read_text(encoding="utf-8"):
            found.append(f"a frame opens {name}#{anchor}: no heading has this anchor")
    return found


def stage(folder: Path) -> Path:
    """A copy of the page, and the website built beside it as dist/site is in the repository."""
    page: Path = folder / SOURCE.relative_to(ROOT)
    page.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src=SOURCE, dst=page)
    # the build names the folder it wrote: a temporary one here, which says nothing
    with contextlib.redirect_stdout(new_target=io.StringIO()):
        build_site(
            out=folder / "dist", release=version(), date=build_date(), with_pdf=False
        )
    return page


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.screenshot",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--theme",
        action="append",
        choices=THEMES,
        help="theme to build (repeatable, default: all)",
    )
    args: argparse.Namespace = parser.parse_args(args=argv)
    chrome: str = find_chrome()
    failed = False
    with tempfile.TemporaryDirectory(prefix="cheatsheet-screenshot-") as folder:
        page: Path = stage(folder=Path(folder))
        if found := broken(page=page):
            for problem in found:
                print(f"error: {SOURCE.name}: {problem}", file=sys.stderr)
            return 1
        for theme in args.theme or THEMES:
            image: Path = image_of(theme=theme)
            capture(
                chrome=chrome,
                address=address_of(page=page, theme=theme),
                image=image,
                width=WIDTH,
                height=HEIGHT,
                scale=SCALE,
            )
            found = problems(image=image, width=WIDTH, height=HEIGHT, limit=MAX_BYTES)
            for problem in found:
                print(f"error: {problem}", file=sys.stderr)
            if found:
                failed = True
            else:
                print(
                    f"✓ {image.relative_to(ROOT)} ({image.stat().st_size // 1000} kB)"
                )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
