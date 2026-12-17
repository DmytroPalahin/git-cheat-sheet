"""Links of the Markdown files of the repository.

A relative link must open a file of the repository, and a link to a heading must find it:
a renamed file or section breaks no link unnoticed. A link to this repository on GitHub
(`.../blob/main/<path>`, a PDF of the latest release) must name a file that exists. The top of each
README must show the picture of the website, and list every language with its PDF and its page of the
website. The guide and the architecture must name the Python of `.python-version`.

The *Links* workflow requests every address with lychee, on a pull request that changes a
Markdown file; this test needs no network and runs with every commit.
"""

from __future__ import annotations

from pathlib import Path
import re
from typing import TYPE_CHECKING
from urllib.parse import SplitResult, unquote, urlsplit

import pytest

from tools import REPO_URL, ROOT, SITE_URL
from tools.build import site_path
from tools.languages import LANGUAGES
from tools.markdown import new_parser
from tools.screenshot import image_of
from tools.slug import Slugger

if TYPE_CHECKING:
    from markdown_it import MarkdownIt
    from markdown_it.token import Token

    from tools.languages import Language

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
HTML_LINK: re.Pattern[str] = re.compile(
    pattern=r"(?:href|src|srcset)=\"(?P<link>[^\"]+)\""
)
# the picture of the website: a link to it, around the image of the dark theme and the one of the light
PICTURE: re.Pattern[str] = re.compile(
    pattern=r'<a href="(?P<link>[^"]+)">\s*<picture>\s*'
    r'<source media="\(prefers-color-scheme: dark\)" srcset="(?P<dark>[^"]+)">\s*'
    r'<img src="(?P<light>[^"]+)" alt="(?P<alt>[^"]+)">\s*</picture>\s*</a>'
)
PARSER: MarkdownIt = new_parser()
# a version of Python named in a sentence: "Python 3.14"
PYTHON: re.Pattern[str] = re.compile(pattern=r"\bPython (?P<version>3\.\d+)\b")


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


def first_table(path: Path) -> list[tuple[str, list[str]]]:
    """Each row of the first table of a file: the text of its first cell, the targets of its links."""
    tokens: list[Token] = tokens_of(path=path)
    start: int = next(i for i, token in enumerate(tokens) if token.type == "tbody_open")
    end: int = next(
        i for i in range(start, len(tokens)) if tokens[i].type == "tbody_close"
    )
    rows: list[tuple[str, list[str]]] = []
    for index in range(start, end):
        if tokens[index].type != "tr_open":
            continue
        close: int = next(i for i in range(index, end) if tokens[i].type == "tr_close")
        cells: list[Token] = [
            token for token in tokens[index:close] if token.type == "inline"
        ]
        rows.append(
            (
                cells[0].content,
                [
                    str(child.attrGet(name="href"))
                    for cell in cells
                    for child in cell.children or []
                    if child.type == "link_open"
                ],
            )
        )
    return rows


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


def test_the_two_images_of_a_picture_are_links(tmp_path: Path) -> None:
    """GitHub shows the first to a dark theme and the second to a light one: a reader sees one of them."""
    page: Path = tmp_path / "page.md"
    page.write_text(
        data='<picture>\n  <source srcset="dark.png">\n  <img src="light.png" alt="a">\n</picture>\n',
        encoding="utf-8",
    )
    assert links(path=page) == ["dark.png", "light.png"]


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


def pictures() -> dict[str, re.Match[str] | None]:
    return {
        language.code: PICTURE.search(
            string=language.readme.read_text(encoding="utf-8")
        )
        for language in LANGUAGES
    }


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_readme_shows_the_website(language: Language) -> None:
    """A language added to the registry has no picture until someone writes it: this says where."""
    picture: re.Match[str] | None = pictures()[language.code]
    assert picture is not None, f"{language.readme.name} has no picture of the website"
    assert picture["link"] == SITE_URL
    # the images `make screenshot` writes, from the folder of the README
    assert [picture["dark"], picture["light"]] == [
        image_of(theme=theme).relative_to(language.readme.parent).as_posix()
        for theme in ("dark", "light")
    ]
    # before the table of the downloads: a reader sees the picture without scrolling
    text: str = language.readme.read_text(encoding="utf-8")
    assert picture.start() < text.index("\n| ")


def test_the_picture_is_described_in_each_language() -> None:
    """A text alternative copied from the English README reads as English in a French page."""
    described: list[str] = [
        picture["alt"] for picture in pictures().values() if picture is not None
    ]
    assert len(set(described)) == len(LANGUAGES)


def test_the_first_table_of_a_file_is_read(tmp_path: Path) -> None:
    page: Path = tmp_path / "page.md"
    page.write_text(
        data="| A | B |\n| --- | --- |\n| one | [x](1.md) [y][ref] |\n| two | none |\n\n"
        "[ref]: 2.md\n\n| C |\n| --- |\n| [z](3.md) |\n",
        encoding="utf-8",
    )
    assert first_table(path=page) == [("one", ["1.md", "2.md"]), ("two", [])]


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_readme_lists_every_language_with_its_pdf_and_its_page(
    language: Language,
) -> None:
    """A language added to the registry has no row until someone writes it: this says where."""
    assert first_table(path=language.readme) == [
        (
            other.name,
            [
                f"{REPO_URL}/releases/latest/download/{other.pdf_name}",
                f"{SITE_URL}{site_path(language=other)}",
            ],
        )
        for other in LANGUAGES
    ]


@pytest.mark.parametrize(
    argnames="name", argvalues=["CONTRIBUTING.md", "docs/ARCHITECTURE.md"]
)
def test_a_document_names_the_python_of_the_environment(name: str) -> None:
    """A move to another Python changes `.python-version`: this says which documents follow."""
    pinned: str = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    text: str = (ROOT / name).read_text(encoding="utf-8")
    named: set[str] = {match["version"] for match in PYTHON.finditer(string=text)}
    assert named == {pinned}
