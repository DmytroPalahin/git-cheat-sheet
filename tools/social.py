"""The social preview of the repository: the image a shared link to it shows.

usage: python -m tools.social [--theme dark] [--theme light]

One source, social-preview/social-preview.html, drawn like the cover of the PDFs, and one PNG per theme
next to it. Chrome takes the screenshot, as it prints the PDFs: 1280 x 640 CSS pixels at twice the
density, so 2560 x 1280 px, twice the size GitHub recommends. GitHub has no API for this image: it is
uploaded by hand, in the settings of the repository (see CONTRIBUTING.md).
"""

from __future__ import annotations

import argparse
import os
import struct
import subprocess
import sys
import tempfile
from typing import TYPE_CHECKING

from tools import ROOT
from tools.chrome import find_chrome

if TYPE_CHECKING:
    from pathlib import Path

FOLDER: Path = ROOT / "social-preview"
SOURCE: Path = FOLDER / "social-preview.html"
# dark is the page as it opens; light is the page opened with #light
THEMES: tuple[str, ...] = ("dark", "light")
# CSS pixels of the page, and device pixels per CSS pixel
WIDTH = 1280
HEIGHT = 640
SCALE = 2
# GitHub accepts an image of less than 1 MB
MAX_BYTES = 1_000_000
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# signature, then the first chunk: length, "IHDR", width, height
PNG_HEADER_BYTES = 24


def image_of(theme: str) -> Path:
    return FOLDER / f"social-preview-{theme}.png"


def address_of(theme: str) -> str:
    fragment: str = "" if theme == THEMES[0] else f"#{theme}"
    return SOURCE.resolve().as_uri() + fragment


def png_size(path: Path) -> tuple[int, int]:
    """Width and height of a PNG in pixels, read from its header."""
    with path.open(mode="rb") as file:
        header: bytes = file.read(PNG_HEADER_BYTES)
    if (
        len(header) < PNG_HEADER_BYTES
        or not header.startswith(PNG_SIGNATURE)
        or header[12:16] != b"IHDR"
    ):
        raise ValueError(f"{path.name} is not a PNG image")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def problems(image: Path) -> list[str]:
    """What makes an image unfit for GitHub: its size in pixels, its weight."""
    found: list[str] = []
    expected: tuple[int, int] = (WIDTH * SCALE, HEIGHT * SCALE)
    size: tuple[int, int] = png_size(path=image)
    if size != expected:
        found.append(
            f"{image.name} is {size[0]} x {size[1]} px, not {expected[0]} x {expected[1]}"
        )
    weight: int = image.stat().st_size
    if weight >= MAX_BYTES:
        found.append(
            f"{image.name} weighs {weight} bytes, GitHub accepts less than {MAX_BYTES}"
        )
    return found


def screenshot(chrome: str, theme: str) -> Path:
    image: Path = image_of(theme=theme)
    image.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="cheatsheet-chrome-") as profile:
        command: list[str] = [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
            "--hide-scrollbars",
            f"--user-data-dir={profile}",
            f"--window-size={WIDTH},{HEIGHT}",
            f"--force-device-scale-factor={SCALE}",
            f"--screenshot={image}",
            address_of(theme=theme),
        ]
        if os.environ.get("CI"):
            command.insert(1, "--no-sandbox")
        # the browser found by find_chrome, with arguments built here
        result: subprocess.CompletedProcess[str] = subprocess.run(
            args=command, capture_output=True, text=True, timeout=120, check=False
        )
    if result.returncode != 0 or not image.is_file():
        sys.stderr.write(result.stderr[-4000:])
        raise SystemExit(f"error: the screenshot of the {theme} theme failed")
    return image


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.social",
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
    for theme in args.theme or THEMES:
        image: Path = screenshot(chrome=chrome, theme=theme)
        found: list[str] = problems(image=image)
        for problem in found:
            print(f"error: {problem}", file=sys.stderr)
        if found:
            failed = True
        else:
            print(f"✓ {image.relative_to(ROOT)} ({image.stat().st_size // 1000} kB)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
