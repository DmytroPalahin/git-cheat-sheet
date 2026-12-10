"""Tooling of the Git Cheat Sheet: rendering, PDF and website builds, translation and changelog checks."""

from pathlib import Path

ROOT: Path = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/DmytroPalahin/git-cheat-sheet"
SITE_URL = "https://dmytropalahin.github.io/git-cheat-sheet/"
# The Git release every command was checked against.
GIT_VERSION = "2.56"
LICENSE_URL = f"{REPO_URL}/blob/main/LICENSE"
# The day of the first release, 0.0.1 in CHANGELOG.md: since when the cheat sheet is published.
PUBLISHED = "2024-10-20"
