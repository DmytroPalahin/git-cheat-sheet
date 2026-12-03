"""Tooling of the Git Cheat Sheet: rendering, PDF and website builds, translation and changelog checks."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/DmytroPalahin/git-cheat-sheet"
SITE_URL = "https://dmytropalahin.github.io/git-cheat-sheet/"
AUTHOR = "Dmytro Palahin"
# The Git release every command was checked against.
GIT_VERSION = "2.56"
