"""Links of the Markdown files of the repository.

A relative link must open a file of the repository, and a link to a heading must find it:
a renamed file or section breaks no link unnoticed. A link to this repository on GitHub
(`.../blob/main/<path>`, a PDF of the latest release) must name a file that exists.

The *Links* workflow requests every address with lychee, on a pull request that changes a
Markdown file; this test needs no network and runs with every commit.
"""

from __future__ import annotations

from pathlib import Path
import re
from typing import TYPE_CHECKING
from urllib.parse import SplitResult, unquote, urlsplit

import pytest

from tools import REPO_URL, ROOT
from tools.languages import LANGUAGES
from tools.markdown import new_parser
from tools.slug import Slugger

if TYPE_CHECKING:
    from markdown_it import MarkdownIt
    from markdown_it.token import Token

DOCS: list[Path] = sorted(
    [
        *ROOT.glob(pattern="*.md"),
        *ROOT.glob(pattern="docs/**/*.md"),
        *ROOT.glob(pattern=".github/*.md"),
    ]
)
# the path of this repository in an address of GitHub: /<owner>/<name>/
REPOSITORY: str = urlsplit(url=REPO_URL).path + "/"
PDFS: set[str] = {language.pdf_name for language in LANGUAGES}
HTML_LINK: re.Pattern[str] = re.compile(pattern=r"(?:href|src)=\"(?P<link>[^\"]+)\"")
PARSER: MarkdownIt = new_parser()


def tokens_of(path: Path) -> list[Token]:
    return PARSER.parse(src=path.read_text(encoding="utf-8"), env={})


def anchors(path: Path) -> set[str]:
    """Anchors GitHub gives the headings of a Markdown file; a repeated one gets -1, -2..."""
    slugger = Slugger()
    tokens: list[Token] = tokens_of(path=path)
    found: set[str] = set()
    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            text: str = "".join(
                child.content
                for child in tokens[index + 1].children or []
                if child.type in {"text", "code_inline"}
            )
            found.add(slugger.slug(text=text))
    return found


def links(path: Path) -> list[str]:
    """Targets of the Markdown links, images and HTML links of a file, outside code blocks."""
    found: list[str] = []
    for token in tokens_of(path=path):
        if token.type in {"html_block", "html_inline"}:
            found.extend(HTML_LINK.findall(string=token.content))
        for child in token.children or []:
            if child.type == "link_open":
                found.append(str(child.attrGet(name="href")))
            elif child.type == "image":
                found.append(str(child.attrGet(name="src")))
            elif child.type == "html_inline":
                found.extend(HTML_LINK.findall(string=child.content))
    return found


def target(link: str, source: Path) -> tuple[Path, str] | None:
    """File of the repository a link points to, and its anchor; None for another site."""
    parts: SplitResult = urlsplit(url=link)
    if parts.scheme in {"http", "https"}:
        path: str = unquote(string=parts.path)
        if parts.netloc != "github.com" or not path.startswith(REPOSITORY):
            return None
        path = path.removeprefix(REPOSITORY)
        for prefix in ("blob/main/", "tree/main/", "raw/main/"):
            if path.startswith(prefix):
                return ROOT / path.removeprefix(prefix), parts.fragment
        if path.startswith("releases/latest/download/"):
            # a release holds the PDFs under the names the build gives them
            name: str = Path(path).name
            return (ROOT / "README.md" if name in PDFS else ROOT / "dist" / name), ""
        return None
    if parts.scheme:  # mailto:, data:
        return None
    file: Path = source.parent / unquote(string=parts.path) if parts.path else source
    return file, unquote(string=parts.fragment)


def test_the_documents_are_found() -> None:
    names: set[str] = {doc.relative_to(ROOT).as_posix() for doc in DOCS}
    assert {"README.md", "CONTRIBUTING.md", "docs/ARCHITECTURE.md"} <= names
    assert ".github/PULL_REQUEST_TEMPLATE.md" in names


def test_an_anchor_is_the_one_github_writes(tmp_path: Path) -> None:
    page: Path = tmp_path / "page.md"
    page.write_text(
        data="# 🚀 CI/CD\n\n## Editor `settings`\n\n## Notes\n\n## Notes\n",
        encoding="utf-8",
    )
    assert anchors(path=page) == {"-cicd", "editor-settings", "notes", "notes-1"}


def test_a_link_inside_a_code_block_is_not_a_link(tmp_path: Path) -> None:
    page: Path = tmp_path / "page.md"
    page.write_text(
        data='[a](one.md) <a href="two.md">b</a>\n\n```text\n[c](three.md)\n```\n',
        encoding="utf-8",
    )
    assert links(path=page) == ["one.md", "two.md"]


@pytest.mark.parametrize(
    argnames="doc", argvalues=DOCS, ids=lambda doc: doc.relative_to(ROOT).as_posix()
)
def test_links_to_the_repository_open(doc: Path) -> None:
    broken: list[str] = []
    for link in links(path=doc):
        found: tuple[Path, str] | None = target(link=link, source=doc)
        if found is None:
            continue
        file, fragment = found
        if not file.exists():
            broken.append(f"{link}: no such file in the repository")
        elif fragment and file.suffix == ".md" and fragment not in anchors(path=file):
            broken.append(f"{link}: no heading of {file.name} has this anchor")
    assert not broken, "\n".join(broken)
