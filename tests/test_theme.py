"""The style sheet of the website: the rules that keep a page readable on a phone.

No test opens a browser: these read the rules, and the build of a page for what the rules select. The
width of a page was measured by hand, see the pull request of each rule.
"""

import re

import pytest

from tools import ROOT
from tools.build import meta_for, screen_html
from tools.languages import LANGUAGES, Language

SCREEN: str = (ROOT / "theme" / "screen.css").read_text(encoding="utf-8")
PRINT: str = (ROOT / "theme" / "print.css").read_text(encoding="utf-8")
PHONE = "(max-width: 640px)"
DIAGRAM = 'pre.code[data-lang="text"]'


def media(css: str, query: str) -> str:
    """The rules of one @media block."""
    start: int = css.index(f"@media {query} {{")
    depth = 0
    for position in range(start, len(css)):
        if css[position] == "{":
            depth += 1
        elif css[position] == "}":
            depth -= 1
            if depth == 0:
                return css[css.index("{", start) + 1 : position]
    raise ValueError(f"@media {query} is not closed")


def rule(css: str, selector: str) -> dict[str, str]:
    """The declarations of the first rule with exactly that selector."""
    found: re.Match[str] | None = re.search(
        pattern=rf"(?m)^[ ]*{re.escape(pattern=selector)} \{{(?P<body>[^}}]*)\}}",
        string=css,
    )
    assert found, f"no rule for {selector}"
    declarations: list[list[str]] = [
        declaration.split(sep=":", maxsplit=1)
        for declaration in found["body"].split(sep=";")
        if declaration.strip()
    ]
    return {name.strip(): value.strip() for name, value in declarations}


def test_the_helpers_read_a_style_sheet() -> None:
    css = "a {\n  color: red;\n}\n\n@media (max-width: 1px) {\n  a {\n    color: blue;\n  }\n}\n"
    assert rule(css=css, selector="a") == {"color": "red"}
    assert rule(css=media(css=css, query="(max-width: 1px)"), selector="a") == {
        "color": "blue"
    }


def test_the_top_bar_takes_two_rows_on_a_phone() -> None:
    """On one row the languages ran past the right edge, and the page scrolled sideways."""
    phone: str = media(css=SCREEN, query=PHONE)
    assert rule(css=phone, selector=".topbar")["flex-wrap"] == "wrap"
    languages: dict[str, str] = rule(css=phone, selector=".topbar nav")
    assert (languages["flex-wrap"], languages["width"]) == ("wrap", "100%")


def test_a_diagram_keeps_its_lines_on_the_website() -> None:
    """Wrapped, the arrows of a diagram no longer stand under each other; a PDF cannot scroll."""
    diagram: dict[str, str] = rule(css=SCREEN, selector=DIAGRAM)
    assert (diagram["white-space"], diagram["overflow-x"]) == ("pre", "auto")
    assert DIAGRAM not in PRINT


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_page_marks_its_diagrams(language: Language) -> None:
    page: str = screen_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )
    assert '<pre class="code" data-lang="text">' in page


def test_a_long_word_of_code_breaks_at_the_end_of_a_line() -> None:
    """An address in a sentence, such as https://github.com/<user>/<repo>.git, widened the page."""
    code: dict[str, str] = rule(css=SCREEN, selector=".content :not(pre) > code")
    assert code["overflow-wrap"] == "break-word"
