"""The theme of the website and of the PDFs: what keeps a page readable on a phone, with a keyboard, with
a screen reader and for an eye that needs contrast.

No test opens a browser: these read the rules, and the build of a page for what the rules select. The
width of a page and the behaviour of site.js were checked by hand, see the pull request of each rule.
"""

import re
import unicodedata
from urllib.parse import unquote

import pytest

from tools import ROOT, build
from tools.build import (
    ICON,
    MAIN_ID,
    document_for,
    icon_address,
    meta_for,
    print_html,
    screen_html,
    toc_items,
)
from tools.languages import LANGUAGES, SOURCE, Language
from tools.markdown import LONG_OPEN, LONG_WORD, WORD_OPEN

BASE: str = (ROOT / "theme" / "base.css").read_text(encoding="utf-8")
SCREEN: str = (ROOT / "theme" / "screen.css").read_text(encoding="utf-8")
PRINT: str = (ROOT / "theme" / "print.css").read_text(encoding="utf-8")
SCRIPT: str = (ROOT / "theme" / "site.js").read_text(encoding="utf-8")
PHONE = "(max-width: 640px)"
# below this width the contents leave the side of the page
NARROW = "(max-width: 960px)"
DARK = "(prefers-color-scheme: dark)"
# a screen that is touched: nothing hovers over it
TOUCH = "(hover: none)"
DIAGRAM = 'pre.code[data-lang="text"]'
# WCAG 2.2, level AA: the contrast of text with what is behind it
READABLE = 4.5
WHITE = "#ffffff"
# WCAG 2.2, level AA: the smallest side of what a finger or a mouse presses, in CSS pixels
TARGET = 24
# the size of the text of a page, which a rem is
REM = 16
# the characters a line of a command holds on a phone 320 px wide, the narrowest line of code of
# the website: measured in a browser, see the pull request of the rule
PHONE_LINE = 27
SURFACES: tuple[str, ...] = ("--surface", "--surface-2", "--surface-3")
RULE: re.Pattern[str] = re.compile(
    pattern=r"(?m)^[ ]*(?P<selector>[^{}@/]+?) \{(?P<body>[^}]*)\}"
)
VARIABLE: re.Pattern[str] = re.compile(
    pattern=r"(?P<name>--[\w-]+): (?P<value>#[0-9a-f]{6});"
)


def luminance(colour: str) -> float:
    """The relative luminance of WCAG for a colour written #rrggbb."""
    channels: list[float] = [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    red, green, blue = (
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels
    )
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one: str, other: str) -> float:
    lighter, darker = sorted(
        (luminance(colour=one), luminance(colour=other)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


def colours(css: str) -> dict[str, str]:
    return {found["name"]: found["value"] for found in VARIABLE.finditer(string=css)}


LIGHT: dict[str, str] = colours(css=BASE)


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


def pixels(length: str) -> float:
    """A length written in rem, in CSS pixels."""
    assert length.endswith("rem"), length
    return float(length.removesuffix("rem")) * REM


def test_the_helpers_read_a_style_sheet() -> None:
    css = "a {\n  color: red;\n}\n\n@media (max-width: 1px) {\n  a {\n    color: blue;\n  }\n}\n"
    assert rule(css=css, selector="a") == {"color": "red"}
    assert rule(css=media(css=css, query="(max-width: 1px)"), selector="a") == {
        "color": "blue"
    }
    assert pixels(length="1.5rem") == TARGET


def test_the_top_bar_takes_two_rows_on_a_phone() -> None:
    """On one row the languages ran past the right edge, and the page scrolled sideways."""
    phone: str = media(css=SCREEN, query=PHONE)
    assert rule(css=phone, selector=".topbar")["flex-wrap"] == "wrap"
    languages: dict[str, str] = rule(css=phone, selector=".topbar nav")
    assert (languages["flex-wrap"], languages["width"]) == ("wrap", "100%")


def test_a_chapter_opens_at_the_top_of_a_phone() -> None:
    """It opened 72 px lower, under the end of the chapter before: the room of a bar that is not there."""
    # the last selector of the rule of the three levels of heading
    last = ".content h3"
    assert ".content h1,\n.content h2,\n.content h3 {" in SCREEN
    # where the top bar stays at the top of the window, a heading the page scrolls to stops under it
    assert rule(css=SCREEN, selector=".topbar")["position"] == "sticky"
    under_the_bar: float = pixels(
        length=rule(css=SCREEN, selector=last)["scroll-margin-top"]
    )
    # on a phone the bar leaves with the page: a heading stops a line from the top of the screen
    phone: str = media(css=SCREEN, query=PHONE)
    assert rule(css=phone, selector=".topbar")["position"] == "static"
    assert "  .content h1,\n  .content h2,\n  .content h3 {" in phone
    at_the_top: float = pixels(
        length=rule(css=phone, selector=last)["scroll-margin-top"]
    )
    assert at_the_top <= REM < under_the_bar
    # site.js marks the chapter whose heading is above its line: in both cases, the one just opened
    line: re.Match[str] | None = re.search(
        pattern=r"const LINE = (\d+);", string=SCRIPT
    )
    assert line is not None
    assert under_the_bar < int(line[1])


def test_a_command_takes_the_width_of_a_phone() -> None:
    """Beside its description a command had 17 characters a line at 375 px, and broke inside its words."""
    phone: str = media(css=SCREEN, query=PHONE)
    # the last selector of the rule that turns a table into blocks, one under the other
    assert rule(css=phone, selector="table.commands td")["display"] == "block"
    command: dict[str, str] = rule(css=phone, selector="table.commands td.cmd")
    assert (command["width"], command["border-right"]) == ("auto", "0")


def test_a_word_of_code_goes_to_the_next_line_whole() -> None:
    """A line ended after the hyphens of --no-edit, or the slash of origin/<branch>: a word read as two."""
    # on the website and in the PDFs: the rule is in the style sheet they share
    kept: dict[str, str] = {"white-space": "nowrap"}
    assert rule(css=BASE, selector=".content .word:not(.long)") == kept
    # a long word is wider than a line of a phone: a line may end inside it, except in a table,
    # which grows with its longest word and, wider than the screen, scrolls in its block
    assert rule(css=SCREEN, selector=".table-wrap .long") == kept
    assert rule(css=BASE, selector=".table-wrap")["overflow-x"] == "auto"
    # the two classes are the ones the renderer writes
    assert (WORD_OPEN, LONG_OPEN) == (
        '<span class="word">',
        '<span class="word long">',
    )


def test_a_long_word_of_code_is_whole_on_paper() -> None:
    """An address was cut after "git-cheat-": copied from a PDF, it came in two pieces."""
    # a box of its own goes to the next line whole, and is cut inside itself when wider than its line
    assert rule(css=PRINT, selector=".content .long") == {
        "display": "inline-block",
        "max-width": "100%",
        "overflow-wrap": "anywhere",
    }
    # a page does not scroll: kept on one line whatever its length, a long word would leave it
    unbreakable: list[str] = [
        found["selector"]
        for found in RULE.finditer(string=PRINT)
        if ".long" in found["selector"] and "nowrap" in found["body"]
    ]
    assert not unbreakable


def test_a_word_kept_whole_fits_a_line_of_a_phone() -> None:
    """Kept on one line and wider than it, a word would run under the copy button, or widen the page."""
    assert LONG_WORD < PHONE_LINE


@pytest.mark.parametrize(
    argnames="css", argvalues=[BASE, SCREEN], ids=["base", "screen"]
)
def test_a_search_reads_a_command_across_its_words(css: str) -> None:
    """An option was a box of its own (inline-block): a browser searching "git switch -c" found nothing."""
    boxes: list[str] = [
        found["selector"]
        for found in RULE.finditer(string=css)
        if re.search(pattern=r"\.(?:word|long|na|vm|nf)\b", string=found["selector"])
        and re.search(pattern=r"(?m)^\s*display:", string=found["body"])
    ]
    assert not boxes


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


def test_the_contrast_is_the_one_of_wcag() -> None:
    assert contrast(one="#000000", other=WHITE) == pytest.approx(expected=21)
    assert contrast(one="#777777", other=WHITE) == pytest.approx(
        expected=4.48, abs=0.005
    )
    assert contrast(one=WHITE, other="#777777") == contrast(one="#777777", other=WHITE)


def test_white_text_is_readable_on_the_accent() -> None:
    """On the orange of Git white text has 3.6:1: buttons and chapter numbers take a darker one."""
    assert contrast(one=WHITE, other=LIGHT["--accent"]) < READABLE
    assert contrast(one=WHITE, other=LIGHT["--accent-strong"]) >= READABLE


@pytest.mark.parametrize(argnames="surface", argvalues=SURFACES)
def test_the_accent_is_readable_as_text(surface: str) -> None:
    dark: dict[str, str] = LIGHT | colours(css=media(css=SCREEN, query=DARK))
    assert contrast(one=LIGHT["--accent-text"], other=LIGHT[surface]) >= READABLE
    assert contrast(one=dark["--accent-text"], other=dark[surface]) >= READABLE


def test_the_icon_of_a_tab_is_the_mark_of_the_project() -> None:
    address: str = icon_address()
    assert unquote(string=address) == "data:image/svg+xml," + ICON
    # a space or a bracket in an address is an error for the W3C validator; a # would end it
    assert not re.search(pattern=r'[\s<>"#]', string=address)
    page: str = screen_html(
        meta=meta_for(language=SOURCE, release="v9.9.9", date="2026-01-01")
    )
    assert f'<link rel="icon" href="{address}">' in page
    # the orange of Git for the last commit
    assert f"fill='{LIGHT['--accent']}'" in ICON


def symbol(title: str) -> bool:
    """Whether a title starts with a picture: an emoji is a symbol, a letter or a dot is not."""
    return unicodedata.category(title[0]) == "So"


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_website_leaves_out_the_emoji_of_a_title(language: Language) -> None:
    """GitHub and the PDFs keep the emoji a title starts with; the website is quieter."""
    meta: build.Meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    titles = r"<h[23]\b[^>]*>(.*?)</h[23]>"
    printed: list[str] = re.findall(pattern=titles, string=print_html(meta=meta))
    shown: list[str] = re.findall(pattern=titles, string=screen_html(meta=meta))
    assert len(shown) == len(printed)
    with_one: list[str] = [title for title in printed if symbol(title=title)]
    assert len(with_one) > len(printed) // 2
    assert not [title for title in shown if symbol(title=title)]
    # a title loses its emoji and the space after it, nothing else
    assert [title.split(sep=" ", maxsplit=1)[1] for title in with_one] == [
        title
        for title, before in zip(shown, printed, strict=True)
        if symbol(title=before)
    ]
    # the contents of the website name the chapters as its titles do; a document lists its chapters
    # once it is rendered
    document = document_for(language=language)
    document.render()
    in_contents = r'<span class="t">(.*?)</span>'
    quiet: list[str] = re.findall(pattern=in_contents, string=screen_html(meta=meta))
    loud: list[str] = re.findall(
        pattern=in_contents, string=toc_items(document=document)
    )
    assert len(quiet) == len(loud) > 0
    assert not [title for title in quiet if symbol(title=title)]
    assert [title for title in loud if symbol(title=title)]
    assert quiet == re.findall(
        pattern=in_contents, string=toc_items(document=document, glyphs=False)
    )


@pytest.mark.parametrize(
    argnames="css", argvalues=[BASE, SCREEN, PRINT], ids=["base", "screen", "print"]
)
def test_no_text_takes_the_orange_of_the_lines(css: str) -> None:
    """--accent draws lines; text on it or in it takes --accent-strong or --accent-text."""
    unreadable: list[str] = []
    for found in RULE.finditer(string=css):
        body: str = found["body"]
        white_on_accent: bool = (
            "color: #fff;" in body and "background: var(--accent);" in body
        )
        if white_on_accent or re.search(
            pattern=r"(?m)^\s*color: var\(--accent\);", string=body
        ):
            unreadable.append(found["selector"].strip())
    assert not unreadable


def test_the_contents_stay_on_a_narrow_screen() -> None:
    """They were hidden below 960 px, and nothing replaced them."""
    contents: dict[str, str] = rule(
        css=media(css=SCREEN, query=NARROW), selector=".sidebar"
    )
    assert "display" not in contents
    assert contents["position"] == "static"
    # the script folds the contents at the width where the style sheet moves them
    assert f'matchMedia("{NARROW}")' in SCRIPT


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_contents_close_before_a_phone_draws_the_page(language: Language) -> None:
    """Closed by the script at the end of the page, they moved every line drawn under them."""
    page: str = screen_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )
    assert build.NARROW == NARROW
    # the line of script is the first thing after the contents, and nothing of the text is read yet
    closing: str = (
        "</details>\n    <script>document.currentScript.previousElementSibling.open = "
        f'!matchMedia("{NARROW}").matches;</script>'
    )
    assert page.count(closing) == 1
    assert page.index(closing) < page.index(f'<main id="{MAIN_ID}">')
    # the script of the end sets them again, for a window that changed while the page loaded
    assert "    fold();\n" in SCRIPT


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_page_can_be_read_with_a_keyboard_and_a_screen_reader(
    language: Language,
) -> None:
    labels: dict[str, str] = language.labels
    page: str = screen_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )
    body: str = page[page.index("<body") :]
    # the first link leads past the top bar and the contents, to an anchor no chapter has
    first: re.Match[str] | None = re.search(pattern=r"<a [^>]*>[^<]*</a>", string=body)
    assert first
    assert first[0] == f'<a class="skip" href="#{MAIN_ID}">{labels["skip"]}</a>'
    assert f'<main id="{MAIN_ID}">' in body
    # a document lists its chapters once it is rendered
    document = document_for(language=language)
    document.render()
    anchors: set[str] = {heading.anchor for heading in document.toc()}
    assert anchors
    assert MAIN_ID not in anchors
    # each list of links says what it is, in the language of the page
    assert re.findall(pattern=r'<nav [^>]*aria-label="([^"]*)"', string=body) == [
        labels["languages"],
        labels["contents"],
    ]
    # open without the script; the script closes it on a narrow screen
    assert (
        f'<details open>\n      <summary class="toc-title">{labels["contents"]}</summary>'
        in body
    )


def test_every_language_has_every_label() -> None:
    for language in LANGUAGES:
        assert set(language.labels) == set(SOURCE.labels), language.code
        assert all(language.labels.values()), language.code


def test_a_copy_button_names_its_command() -> None:
    """A button is made by the script: its name is the label of the page, then the command."""
    assert 'button.setAttribute("aria-label", `${labels.copy}: ${command}`)' in SCRIPT
    assert 'status.setAttribute("role", "status")' in SCRIPT


def test_a_copy_button_has_one_size_in_every_language() -> None:
    """Its word made it 43 px wide in English and 83 in Russian, over the end of the command."""
    button: dict[str, str] = rule(css=SCREEN, selector=".copy")
    assert pixels(length=button["width"]) >= TARGET
    assert pixels(length=button["height"]) >= TARGET
    # the room kept at the end of a command holds the button and its distance to the edge
    room: str = rule(css=SCREEN, selector="table.commands td.cmd")["padding-right"]
    assert pixels(length=room) >= pixels(length=button["width"]) + pixels(
        length=button["right"]
    )
    # the label of the page is the name and the tooltip of a button, never its text
    assert "button.title = labels.copy;" in SCRIPT
    assert "textContent = labels.copy" not in SCRIPT


def test_a_copy_button_is_shown_to_a_finger() -> None:
    """It appeared when a mouse was over its row: a touch screen showed none before a tap."""
    touch: str = media(css=SCREEN, query=TOUCH)
    button: dict[str, str] = rule(css=touch, selector=".copy")
    assert button["opacity"] == "1"
    # as tall as its command, from the top of the cell to its bottom
    assert (button["top"], button["bottom"], button["height"]) == ("0", "0", "auto")
    assert pixels(length=button["width"]) >= TARGET
    room: str = rule(css=touch, selector="table.commands td.cmd")["padding-right"]
    assert pixels(length=room) >= pixels(length=button["width"])
