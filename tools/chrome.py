"""The browser that prints the PDFs and draws the social preview: Chrome, Chromium or Edge.

Set $CHROME to use a specific binary.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil

CANDIDATES: tuple[str, ...] = (
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
)


def find_chrome() -> str:
    if from_env := os.environ.get("CHROME"):
        return from_env
    for candidate in CANDIDATES:
        if found := shutil.which(cmd=candidate):
            return found
        if Path(candidate).is_file():
            return candidate
    raise SystemExit(
        "error: Chrome or Chromium is needed to print PDFs; set CHROME=/path/to/chrome"
    )
