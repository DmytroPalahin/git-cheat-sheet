"""The theme of the website and of the PDFs: what keeps a page readable on a phone, with a keyboard, with
a screen reader and for an eye that needs contrast, in each of the two themes of the website.

No test opens a browser: these read the rules, and the build of a page for what the rules select. The
width of a page and the behaviour of site.js were checked by hand, see the pull request of each rule.
"""

import json
import re
import textwrap
import unicodedata
from urllib.parse import unquote

import pytest

from tools import ROOT, build
from tools.build import (
    ICON,
    MAIN_ID,
    MARK,
    MARK_PATH,
    SITE_THEMES,
    THEME_CHOICES,
    THEME_ICONS,
    THEME_KEY,
    addresses,
    chapter_pages,
    document_for,
    icon_address,
    meta_for,
    print_html,
    screen_html,
    stored_theme,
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
STILL = "(prefers-reduced-motion: reduce)"
# a screen that is touched: nothing hovers over it
TOUCH = "(hover: none)"
DIAGRAM = 'pre.code[data-lang="text"]'
# WCAG 2.2, level AA: the contrast of text with what is behind it
READABLE = 4.5
# WCAG 2.2, level AA: the contrast of what is not text and must be seen, the edge of a control
SEEN = 3
WHITE = "#ffffff"
# WCAG 2.2, level AA: the smallest side of what a finger or a mouse presses, in CSS pixels
TARGET = 24
# the size of the text of a page, which a rem is
REM = 16
# the characters a line of a command holds on a phone 320 px wide, the narrowest line of code of
# the website: measured in a browser, see the pull request of the rule
PHONE_LINE = 27
SURFACES: tuple[str, ...] = ("--surface", "--surface-2", "--surface-3")
# the surfaces of the website that text is read on: the page, then a group (commands, a table, the
# contents of a phone); the third one is behind no text there
READ_ON: tuple[str, ...] = ("--surface", "--surface-2")
# the colours a word of the website is written in: the text and its levels, a link, a word of code
WRITTEN: tuple[str, ...] = (
    "--ink",
    "--text",
    "--muted",
    "--accent-text",
    "--note",
    "--code-text",
    "--tok-builtin",
    "--tok-option",
    "--tok-placeholder",
    "--tok-string",
    "--tok-comment",
    "--tok-operator",
)
# the first theme is the palette of :root; each other one replaces its colours
LIGHT_THEME, *OTHER_THEMES = SITE_THEMES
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


# the colours of the PDFs, and the ones the website starts from
PRINTED: dict[str, str] = colours(css=BASE)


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


def body(css: str, selector: str) -> str:
    """What stands between the braces of the first rule with exactly that selector."""
    found: re.Match[str] | None = re.search(
        pattern=rf"(?m)^[ ]*{re.escape(pattern=selector)} \{{(?P<body>[^}}]*)\}}",
        string=css,
    )
    assert found, f"no rule for {selector}"
    return found["body"]


def rule(css: str, selector: str) -> dict[str, str]:
    """The declarations of the first rule with exactly that selector, without its comments."""
    written: str = re.sub(
        pattern=r"(?s)/\*.*?\*/", repl="", string=body(css=css, selector=selector)
    )
    declarations: list[list[str]] = [
        declaration.split(sep=":", maxsplit=1)
        for declaration in written.split(sep=";")
        if declaration.strip()
    ]
    return {name.strip(): value.strip() for name, value in declarations}


def declared(css: str, selector: str) -> dict[str, str]:
    """Every declaration given to exactly that selector, alone or in a list, outside any @media.

    The rules are read in their order: of two that set one property, the last one wins.
    """
    found: dict[str, str] = {}
    for written in re.finditer(
        pattern=r"(?m)^(?P<selectors>[^\s@/{}][^@/{}]*?) \{(?P<body>[^}]*)\}",
        string=css,
    ):
        if selector in [name.strip() for name in written["selectors"].split(sep=",")]:
            alone: str = f"{selector} {{{written['body']}}}"
            found |= rule(css=alone, selector=selector)
    assert found, f"no rule for {selector}"
    return found


def chosen(theme: str) -> str:
    """The selector of the palette of a theme a reader picked."""
    return f':root[data-theme="{theme}"]'


def palette(theme: str) -> dict[str, str]:
    """The colours of the website in one theme: the ones of the PDFs, replaced by the ones of the
    first theme, replaced by the ones of the theme."""
    first: dict[str, str] = colours(css=body(css=SCREEN, selector=":root"))
    own: dict[str, str] = (
        {}
        if theme == LIGHT_THEME
        else colours(css=body(css=SCREEN, selector=chosen(theme=theme)))
    )
    return PRINTED | first | own


def mix(colour: str, share: float, under: str) -> str:
    """color-mix(in srgb, colour share, under): a tint as it is drawn on its surface."""
    channels: list[int] = [
        round(
            int(colour[i : i + 2], 16) * share + int(under[i : i + 2], 16) * (1 - share)
        )
        for i in (1, 3, 5)
    ]
    return "#" + "".join(f"{channel:02x}" for channel in channels)


def pixels(length: str) -> float:
    """A length written in rem, in CSS pixels."""
    assert length.endswith("rem"), length
    return float(length.removesuffix("rem")) * REM


def test_the_helpers_read_a_style_sheet() -> None:
    css = "a {\n  color: red;\n}\n\n@media (max-width: 1px) {\n  a {\n    color: blue;\n  }\n}\n"
    assert rule(css=css, selector="a") == {"color": "red"}
    assert rule(css="a {\n  /* why: so */\n  color: red;\n}\n", selector="a") == {
        "color": "red"
    }
    assert rule(css=media(css=css, query="(max-width: 1px)"), selector="a") == {
        "color": "blue"
    }
    assert pixels(length="1.5rem") == TARGET
    assert body(css=css, selector="a") == "\n  color: red;\n"
    assert mix(colour="#000000", share=0.5, under=WHITE) == "#808080"
    assert mix(colour="#ff0000", share=0, under=WHITE) == WHITE
    twice = (
        "a,\nb {\n  color: red;\n  width: 1px;\n}\n\nb,\nc {\n  margin: 0;\n  color: blue;\n}\n"
        "\n@media print {\n  b {\n    color: black;\n  }\n}\n"
    )
    assert rule(css=twice, selector="b") == {"color": "red", "width": "1px"}
    # first or last of a list, the last rule wins; a rule of a @media block is another matter
    assert declared(css=twice, selector="b") == {
        "color": "blue",
        "width": "1px",
        "margin": "0",
    }
    assert declared(css=twice, selector="a") == {"color": "red", "width": "1px"}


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


def test_a_pdf_takes_the_colours_of_the_light_theme() -> None:
    """A PDF is the light theme of the website, on paper: a colour that changes there changes here."""
    light: dict[str, str] = colours(css=body(css=SCREEN, selector=":root"))
    assert len(light) > len(SURFACES) + len(WRITTEN)
    assert {name: PRINTED[name] for name in light} == light
    # the thin line of a group and the line of a commit graph are the ink of that theme, thinned
    for line in ("--hair", "--rail"):
        assert rule(css=BASE, selector=":root")[line].startswith("color-mix(")
        assert (
            rule(css=BASE, selector=":root")[line]
            == rule(css=SCREEN, selector=":root")[line]
        )
    # a callout has the tint the website gives it, where its text is readable
    assert (
        rule(css=BASE, selector=".callout")["background"]
        == rule(css=SCREEN, selector=".callout")["background"]
    )


def test_white_text_is_readable_on_the_accent() -> None:
    """On the orange of Git white text has 3.6:1: the number of a chapter of a PDF takes a darker one."""
    assert contrast(one=WHITE, other=PRINTED["--accent"]) < READABLE
    assert contrast(one=WHITE, other=PRINTED["--accent-strong"]) >= READABLE


@pytest.mark.parametrize(argnames="surface", argvalues=SURFACES)
def test_the_accent_is_readable_as_text_in_a_pdf(surface: str) -> None:
    assert contrast(one=PRINTED["--accent-text"], other=PRINTED[surface]) >= READABLE


@pytest.mark.parametrize(argnames="theme", argvalues=SITE_THEMES)
def test_the_text_of_a_theme_is_readable(theme: str) -> None:
    """Each colour a word is written in, on each surface it is read on."""
    colour: dict[str, str] = palette(theme=theme)
    low: list[str] = [
        f"{written} on {surface}: {contrast(one=colour[written], other=colour[surface]):.2f}"
        for written in WRITTEN
        for surface in READ_ON
        if contrast(one=colour[written], other=colour[surface]) < READABLE
    ]
    assert not low
    # the pill of the download is the page turned over: its text has the colour of the page
    button: dict[str, str] = rule(css=SCREEN, selector=".button")
    assert (button["color"], button["background"]) == ("var(--surface)", "var(--ink)")


@pytest.mark.parametrize(argnames="theme", argvalues=SITE_THEMES)
def test_a_callout_is_readable_on_its_tint(theme: str) -> None:
    """The title of a warning had 4.44:1, amber on its amber tint."""
    kinds: list[str] = re.findall(pattern=r"--callout: var\((--[a-z]+)\);", string=BASE)
    assert len(kinds) == 5
    tint: re.Match[str] | None = re.fullmatch(
        pattern=r"color-mix\(in srgb, var\(--callout\) (\d+)%, var\(--surface\)\)",
        string=rule(css=SCREEN, selector=".callout")["background"],
    )
    assert tint
    colour: dict[str, str] = palette(theme=theme)
    for kind in kinds:
        behind: str = mix(
            colour=colour[kind], share=int(tint[1]) / 100, under=colour["--surface"]
        )
        # its title takes its colour; its text and its links, the ones of the page
        for written in (kind, "--text", "--note"):
            assert contrast(one=colour[written], other=behind) >= READABLE, (
                kind,
                written,
            )


@pytest.mark.parametrize(argnames="theme", argvalues=SITE_THEMES)
def test_what_is_not_text_is_seen(theme: str) -> None:
    """A choice of the switch, the commit of a chapter, the ring of the keyboard: 3:1 with the page."""
    colour: dict[str, str] = palette(theme=theme)
    assert (
        rule(css=SCREEN, selector=".sidebar li a::before")["box-shadow"]
        == "0 0 0 1.5px var(--muted)"
    )
    assert (
        rule(css=SCREEN, selector=":focus-visible")["outline"]
        == "2px solid var(--note)"
    )
    for drawn in ("--muted", "--note", "--accent"):
        assert contrast(one=colour[drawn], other=colour["--surface"]) >= SEEN, drawn
    # a choice of the switch is drawn in grey on the track, the one in use in ink on its segment
    assert rule(css=SCREEN, selector=".themes")["background"] == "var(--surface-2)"
    assert rule(css=SCREEN, selector=".theme")["color"] == "var(--muted)"
    assert (
        rule(css=SCREEN, selector=".themes::before")["background"] == "var(--surface)"
    )
    in_use: dict[str, str] = declared(
        css=SCREEN, selector='.theme[aria-pressed="true"]'
    )
    assert in_use["color"] == "var(--ink)"
    assert contrast(one=colour["--muted"], other=colour["--surface-2"]) >= SEEN
    assert contrast(one=colour["--ink"], other=colour["--surface"]) >= SEEN


@pytest.mark.parametrize(argnames="theme", argvalues=OTHER_THEMES)
def test_a_theme_replaces_every_colour_of_the_first_one(theme: str) -> None:
    """A colour a theme forgets would stay the one of Light: dark text on a dark page."""
    first: dict[str, str] = colours(css=body(css=SCREEN, selector=":root"))
    own: dict[str, str] = colours(css=body(css=SCREEN, selector=chosen(theme=theme)))
    assert list(own) == list(first)
    # the website replaces every colour of the PDFs but the orange of Git, the same in each theme
    assert set(PRINTED) - set(first) == {"--accent", "--accent-soft"}


def test_the_themes_are_the_ones_of_the_build() -> None:
    assert SITE_THEMES == ("light", "dark")
    # a palette for each theme but the first, which :root holds
    palettes: list[str] = re.findall(
        pattern=r'(?m)^:root\[data-theme="(\w+)"\] \{', string=SCREEN
    )
    assert palettes == OTHER_THEMES
    # buttons, fields and scroll bars of the browser follow the page
    schemes: list[str] = [
        rule(css=SCREEN, selector=":root")["color-scheme"],
        *(
            rule(css=SCREEN, selector=chosen(theme=theme))["color-scheme"]
            for theme in OTHER_THEMES
        ),
    ]
    assert schemes == ["light", "dark"]


def test_the_raised_segment_stands_at_the_choice_before_any_script() -> None:
    """Its place comes from <html>, which holds the choice before the page is drawn.

    Placed by the script of the end of the page, the segment would slide each time a page opens.
    """
    assert list(THEME_CHOICES) == [*SITE_THEMES, "system"]
    # the system is the choice of a page that was told nothing
    places: dict[str, str] = {
        "system": rule(css=SCREEN, selector=".themes")["--chosen"]
    } | {
        theme: rule(css=SCREEN, selector=f"{chosen(theme=theme)} .themes")["--chosen"]
        for theme in SITE_THEMES
    }
    assert places == {choice: str(place) for place, choice in enumerate(THEME_CHOICES)}
    # as wide as a choice, and moved by its own width for each choice before it: no room between two
    segment: dict[str, str] = rule(css=SCREEN, selector=".themes::before")
    choice: dict[str, str] = rule(css=SCREEN, selector=".theme")
    assert (segment["width"], segment["height"]) == (choice["width"], choice["height"])
    assert segment["transform"] == "translateX(calc(var(--chosen) * 100%))"
    assert "gap" not in rule(css=SCREEN, selector=".themes")
    # a choice is drawn over the segment, not under it
    assert (segment["position"], choice["position"]) == ("absolute", "relative")
    assert "--chosen" not in SCRIPT


def test_the_dark_theme_is_the_one_of_a_dark_system() -> None:
    """Its colours stand twice: picked with the switch, and followed from the system."""
    followed: dict[str, str] = rule(
        css=media(css=SCREEN, query=DARK), selector=":root:not([data-theme])"
    )
    assert followed == rule(css=SCREEN, selector=chosen(theme="dark"))
    assert followed["--surface"] == "#000000"


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_reader_picks_a_theme_with_the_switch(language: Language) -> None:
    labels: dict[str, str] = language.labels
    page: str = screen_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )
    # hidden until the script can answer a press: without it a choice would do nothing
    group: re.Match[str] | None = re.search(
        pattern=r'<div class="themes" role="group" aria-label="([^"]*)" hidden>(.*?)</div>',
        string=page,
        flags=re.DOTALL,
    )
    assert group
    assert group[1] == labels["theme"]
    # one button a choice, in the order of the build, named in the language of the page: its
    # drawing says nothing to a screen reader
    choice = (
        r'<button type="button" class="theme" data-theme="(\w+)" aria-pressed="false"'
        r' aria-label="([^"]*)" title="([^"]*)">'
        r'<svg viewBox="0 0 16 16" aria-hidden="true">(.*?)</svg></button>'
    )
    assert re.findall(pattern=choice, string=group[2]) == [
        (name, labels[name], labels[name], THEME_ICONS[name]) for name in THEME_CHOICES
    ]
    assert group[2].count("<button") == len(THEME_CHOICES)
    assert len({labels[name] for name in THEME_CHOICES}) == len(THEME_CHOICES)


def test_each_choice_of_the_switch_has_a_drawing_of_its_own() -> None:
    assert tuple(THEME_ICONS) == THEME_CHOICES
    assert len(set(THEME_ICONS.values())) == len(THEME_CHOICES)
    # a line in the colour of the choice, and the one in use drawn full: told by its shape, not by
    # a shade of grey alone
    drawing: dict[str, str] = rule(css=SCREEN, selector=".theme svg")
    assert (drawing["fill"], drawing["stroke"]) == ("none", "currentColor")
    assert rule(css=SCREEN, selector='.theme[aria-pressed="true"] svg') == {
        "fill": "currentColor"
    }
    for icon in THEME_ICONS.values():
        assert "fill=" not in icon
        assert "stroke=" not in icon


def test_the_script_shows_the_switch_and_keeps_the_choice() -> None:
    assert "themes.hidden = false;" in SCRIPT
    # hidden, the switch keeps its room: nothing moves when it appears. It is laid out, as the rule
    # of the group says (a browser would give it none), and neither seen nor reached
    assert rule(css=SCREEN, selector=".themes")["display"] == "flex"
    assert rule(css=SCREEN, selector=".themes[hidden]") == {"visibility": "hidden"}
    # the one in use is said to a screen reader
    assert (
        'choice.setAttribute("aria-pressed", String(choice.dataset.theme === chosen));'
        in SCRIPT
    )
    # kept under the name the page reads it from
    assert f'else localStorage.setItem("{THEME_KEY}", theme);' in SCRIPT
    assert f'localStorage.getItem("{THEME_KEY}")' in stored_theme()
    # as large as a finger needs
    button: dict[str, str] = rule(css=SCREEN, selector=".theme")
    assert pixels(length=button["width"]) >= TARGET
    assert pixels(length=button["height"]) >= TARGET


def test_the_system_is_picked_by_keeping_nothing() -> None:
    """A page that was told nothing follows the system: so does one whose reader picks it again."""
    assert 'const chosen = root.dataset.theme || "system";' in SCRIPT
    assert 'if (theme === "system") delete root.dataset.theme;' in SCRIPT
    assert f'if (theme === "system") localStorage.removeItem("{THEME_KEY}");' in SCRIPT
    # <html> is given a theme the style sheet has a palette for, and never the system
    assert "system" not in stored_theme()
    assert "system" not in SITE_THEMES
    assert chosen(theme="system") not in SCREEN


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_theme_is_set_before_the_page_is_drawn(language: Language) -> None:
    """Set by the script of the end, a dark page would first be drawn light."""
    meta: build.Meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    page: str = screen_html(meta=meta)
    script: str = stored_theme()
    assert page.count(script) == 1
    assert page.index(script) < page.index("<style>") < page.index("<body")
    # a name the style sheet has no palette for is left where the browser kept it
    assert f"{json.dumps(obj=list(SITE_THEMES))}.includes(theme)" in script
    # a browser may refuse to keep anything: the page is then drawn as the system asks
    assert script.startswith("<script>try {")
    assert script.endswith("} catch {}</script>")
    # a PDF has one theme
    assert script not in print_html(meta=meta)


def test_the_bar_of_a_phone_takes_the_colour_of_the_page() -> None:
    page: str = screen_html(
        meta=meta_for(language=SOURCE, release="v9.9.9", date="2026-01-01")
    )
    colour = (
        r'<meta name="theme-color" content="(#[0-9a-f]{6})"'
        r' media="\(prefers-color-scheme: (\w+)\)">'
    )
    assert re.findall(pattern=colour, string=page) == [
        (palette(theme=theme)["--surface"], theme) for theme in ("light", "dark")
    ]
    # then the one of the theme a reader picks
    assert "document.querySelectorAll('meta[name=\"theme-color\"]')" in SCRIPT
    assert 'getPropertyValue("--surface")' in SCRIPT


def test_the_icon_of_a_tab_is_the_mark_of_the_project() -> None:
    address: str = icon_address()
    assert unquote(string=address) == "data:image/svg+xml," + ICON
    # a space or a bracket in an address is an error for the W3C validator; a # would end it
    assert not re.search(pattern=r'[\s<>"#]', string=address)
    page: str = screen_html(
        meta=meta_for(language=SOURCE, release="v9.9.9", date="2026-01-01")
    )
    assert f'<link rel="icon" href="{address}">' in page
    # the same drawing in both, and the orange of Git for the last commit
    assert MARK_PATH in ICON
    assert MARK_PATH in MARK
    assert f"fill='{PRINTED['--accent']}'" in ICON
    assert rule(css=SCREEN, selector=".mark .head")["fill"] == "var(--accent)"
    assert MARK in page


def symbol(title: str) -> bool:
    """Whether a title starts with a picture: an emoji is a symbol, a letter or a dot is not."""
    return unicodedata.category(title[0]) == "So"


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_website_and_the_pdfs_leave_out_the_emoji_of_a_title(
    language: Language,
) -> None:
    """GitHub keeps the emoji a title starts with; the website and the PDFs are quieter."""
    meta: build.Meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    titles = r"<h[23]\b[^>]*>(.*?)</h[23]>"
    document = document_for(language=language)
    loud: list[str] = re.findall(pattern=titles, string=document.render())

    def words(page: str) -> list[str]:
        """The titles of a page. The title of a chapter leads to its page, and in a PDF back to
        the contents: its words are those of the link."""
        return [
            re.sub(
                pattern=r'^(?:<a class="up"[^>]*></a>)?<a href="[^"]+">(.*)<span class="end">(.*)<svg.*</a>$',
                repl=r"\1\2",
                string=title,
            )
            for title in re.findall(pattern=titles, string=page)
        ]

    shown: list[str] = words(page=screen_html(meta=meta))
    assert len(shown) == len(loud)
    with_one: list[str] = [title for title in loud if symbol(title=title)]
    assert len(with_one) > len(loud) // 2
    assert not [title for title in shown if symbol(title=title)]
    # a title loses its emoji and the space after it, nothing else
    assert [title.split(sep=" ", maxsplit=1)[1] for title in with_one] == [
        title for title, before in zip(shown, loud, strict=True) if symbol(title=before)
    ]
    # a PDF has the titles of the website
    assert words(page=print_html(meta=meta)) == shown
    # the contents of the website name the chapters as its titles do
    in_contents = r'<span class="t">(.*?)</span>'
    quiet: list[str] = re.findall(pattern=in_contents, string=screen_html(meta=meta))
    listed: list[str] = re.findall(
        pattern=in_contents, string=toc_items(document=document)
    )
    assert len(quiet) == len(listed) > 0
    assert not [title for title in quiet if symbol(title=title)]
    assert [title for title in listed if symbol(title=title)]
    assert quiet == re.findall(
        pattern=in_contents, string=toc_items(document=document, glyphs=False)
    )


def chapters_of(language: Language) -> dict[str, str]:
    return chapter_pages(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_page_of_a_chapter_leaves_out_the_emoji_of_a_title(
    language: Language,
) -> None:
    whole: str = screen_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )
    titles = r"(?s)<h[1-6]\b[^>]*>(.*?)</h[1-6]>"
    in_contents = r'<span class="t">(.*?)</span>'
    shown: list[str] = []
    for page in chapters_of(language=language).values():
        shown += re.findall(pattern=titles, string=page)
        named: list[str] = re.findall(pattern=in_contents, string=page)
        # the lines of the contents, then the chapter before and the next one
        assert named
        assert not [title for title in named if symbol(title=title)]
    assert not [title for title in shown if symbol(title=title)]
    # every title of the whole cheat sheet but the one of its top, which is no chapter
    assert len(shown) == len(re.findall(pattern=titles, string=whole)) - 1


def test_a_heading_is_drawn_the_same_on_the_page_of_its_chapter() -> None:
    """There the chapter is the first heading, and each heading under it is one level up."""
    whole: dict[str, str] = declared(css=SCREEN, selector=".content h3")
    alone: dict[str, str] = rule(
        css=SCREEN, selector=".content.chapter h2:not([data-num])"
    )
    for name in ("margin", "font-size", "font-weight", "letter-spacing"):
        assert alone[name] == whole[name], name
    assert alone["line-height"] == rule(css=BASE, selector=".content h3")["line-height"]
    # it takes nothing of a chapter of the whole cheat sheet, also a `h2`: no line, no room above it
    assert (alone["padding"], alone["border-top"]) == ("0", "0")
    # a chapter of the appendix keeps its number on its page, and with it the look of a chapter
    pages: dict[str, str] = chapters_of(language=LANGUAGES[0])
    numbered = r"<h2\b[^>]*\bdata-num="
    assert re.search(pattern=numbered, string=pages[addresses()[-1]])
    assert "<h2 " in pages["setup-configuration"]
    assert not re.search(pattern=numbered, string=pages["setup-configuration"])


def test_the_number_of_a_chapter_is_drawn_as_the_label_of_the_appendix() -> None:
    """Above the title of a page: the number of the chapter, or the word «Appendix»."""
    number: dict[str, str] = rule(css=SCREEN, selector=".chapter h1[data-num]::before")
    label: dict[str, str] = rule(css=BASE, selector=".part-label") | rule(
        css=SCREEN, selector=".part-label"
    )
    assert number["content"] == "attr(data-num)"
    for name in (
        "display",
        "margin-bottom",
        "color",
        "font-family",
        "font-size",
        "font-weight",
        "letter-spacing",
    ):
        assert number[name] == label[name], name
    # both titles are the first heading of a page: one size, and no line above
    title: dict[str, str] = rule(css=SCREEN, selector=".chapter h1")
    part: dict[str, str] = rule(css=SCREEN, selector=".part-title")
    for name in ("font-size", "font-weight", "letter-spacing", "line-height"):
        assert title[name] == part[name], name
    assert title["border-top"] == "0"


def test_the_chapter_before_and_the_next_one_take_a_row_each_on_a_phone() -> None:
    """Side by side, a title of two long words widened the page at 320 px."""
    one_column = "minmax(0, 1fr)"
    assert (
        rule(css=SCREEN, selector=".pager")["grid-template-columns"]
        == f"{one_column} {one_column}"
    )
    phone: str = media(css=SCREEN, query=PHONE)
    assert rule(css=phone, selector=".pager")["grid-template-columns"] == one_column
    assert rule(css=SCREEN, selector=".pager .next")["grid-column"] == "2"
    assert rule(css=phone, selector=".pager .next")["grid-column"] == "1"
    # paper has no link to follow
    printed: str = media(css=SCREEN, query="print")
    assert "  .pager,\n" in printed


def test_the_page_of_a_chapter_marks_it_without_the_script() -> None:
    """The contents say which page is read; the script keeps that line in sight, and follows nothing."""
    assert "const here = sidebar.querySelector('[aria-current=\"page\"]');" in SCRIPT
    assert "    if (here) keep(here);\n" in SCRIPT
    # the lines that follow a reader are anchors of the page itself: a page of a chapter has none
    assert "sidebar.querySelectorAll(\"a[href^='#']\")" in SCRIPT
    assert "    if (!headings.length) return;\n" in SCRIPT
    # the line of the page is drawn as the chapter being read
    english: Language = LANGUAGES[0]
    page: str = chapters_of(language=english)["stash"]
    assert page.count(' class="active" aria-current="page" href="../stash/"') == 1


def test_a_title_that_is_a_link_is_drawn_as_a_title() -> None:
    """In the whole cheat sheet the title of a chapter leads to its page, and an arrow says so."""
    for selector in (".content h2 a", ".content .part-title a"):
        assert declared(css=SCREEN, selector=selector) == {
            "color": "inherit",
            "text-decoration": "none",
        }
    # a link of the text is underlined by a rule that comes first, and is no stronger
    assert SCREEN.index("\n.content a {") < SCREEN.index("\n.content .part-title a {")
    for selector in (".content h2 a .end", ".part-title a .end"):
        # a line never starts with the arrow alone: it does not leave the last word of the title
        assert declared(css=SCREEN, selector=selector) == {"white-space": "nowrap"}
    for selector in (".content h2 a svg", ".part-title a svg"):
        arrow: dict[str, str] = declared(css=SCREEN, selector=selector)
        # drawn as the other arrows of the page, at the height of a small letter of the title
        assert (arrow["fill"], arrow["stroke"]) == ("none", "currentColor")
        assert (arrow["width"], arrow["height"]) == ("0.5em", "0.5em")
        assert arrow["color"] == "var(--muted)"


def test_the_chapter_being_read_is_told_by_more_than_its_colour() -> None:
    """Orange in the contents; an eye that does not see it reads a heavier line."""
    assert rule(css=SCREEN, selector=".sidebar li a.active")["font-weight"] == "600"
    assert 'link.setAttribute("aria-current", "location");' in SCRIPT
    # the chapters above it are commits already made: filled
    assert 'links.get(passed).classList.toggle("done", index < reached);' in SCRIPT
    assert rule(css=SCREEN, selector=".sidebar li a.done::before") == {
        "background": "var(--muted)"
    }


def test_a_link_in_a_sentence_is_underlined() -> None:
    """Told from the text around it by its colour alone, it was missed by who does not see the colour."""
    assert rule(css=SCREEN, selector=".content a")["text-decoration"] == "underline"


def moving(css: str) -> list[tuple[str, str, int]]:
    """What a style sheet moves, outside any @media: a selector, transition or animation, and where.

    A rule that only says when or how long, animation-delay for one, counts as the motion it times.
    """
    found: list[tuple[str, str, int]] = []
    for written in re.finditer(
        pattern=r"(?m)^(?P<selectors>[^\s@/{}][^@/{}]*?) \{(?P<body>[^}]*)\}",
        string=css,
    ):
        given: dict[str, str] = rule(css=f"it {{{written['body']}}}", selector="it")
        for kind in ("transition", "animation"):
            values: list[str] = [
                value for name, value in given.items() if name.startswith(kind)
            ]
            if values and values != ["none"]:
                found += [
                    (name.strip(), kind, written.start())
                    for name in written["selectors"].split(sep=",")
                ]
    return found


def test_what_a_style_sheet_moves_is_found() -> None:
    css = """
.ring::before {
  transition: box-shadow 0.15s;
}

.line,
.dot {
  animation-delay: 1s;
}

.still {
  animation: none;
  width: 3s;
}

@media (hover: none) {
  .inside {
    transition: opacity 1s;
  }
}
"""
    assert [(selector, kind) for selector, kind, _ in moving(css=css)] == [
        (".ring::before", "transition"),
        (".line", "animation"),
        (".dot", "animation"),
    ]


def test_nothing_moves_for_a_reader_who_asked_for_less_motion() -> None:
    """Nor for the browser that takes a picture of the website, which asks for less motion too.

    The ring of the theme in use, a swatch then, still grew when a picture was taken, now and then:
    the same website gave another file. A motion added to the style sheet and not stopped here would do it again.
    """
    found: list[tuple[str, str, int]] = moving(css=SCREEN)
    assert (".themes::before", "transition") in [
        (selector, kind) for selector, kind, _ in found
    ]
    still: str = textwrap.dedent(text=media(css=SCREEN, query=STILL))
    for selector, kind, _ in found:
        assert declared(css=still, selector=selector)[kind] == "none"
    # of two rules for one selector the later one wins: the block comes after all that moves
    assert SCREEN.index(f"@media {STILL}") > max(place for _, _, place in found)
    assert SCREEN.count(f"@media {STILL}") == 1
    # a motion inside another @media block is not read above: there is none
    written: list[str] = re.findall(
        pattern=r"(?m)^ +(?:transition|animation)[a-z-]*: (?!none)", string=SCREEN
    )
    assert len(written) == len(
        re.findall(
            pattern=r"(?m)^  (?:transition|animation)[a-z-]*: (?!none)", string=SCREEN
        )
    )
    assert not moving(css=BASE)
    assert not re.search(pattern=r"transition|animation", string=BASE)


def test_the_drawing_of_the_top_is_whole_without_its_animation() -> None:
    """A history drawn when the page opens: decoration, which nobody has to wait for."""
    page: str = screen_html(
        meta=meta_for(language=SOURCE, release="v9.9.9", date="2026-01-01")
    )
    assert page.count('<svg class="history"') == 1
    assert 'preserveAspectRatio="xMaxYMid slice" aria-hidden="true">' in page
    # who asked for less motion sees it drawn at once
    still: str = media(css=SCREEN, query=STILL)
    assert rule(css=still, selector=".history circle") == {"animation": "none"}
    assert "  .history path,\n  .history circle {" in still
    # an animation says where it starts, never where it ends: without it, the drawing is complete
    for name in ("draw", "commit"):
        frames: str = media(css=SCREEN.replace("@keyframes", "@media"), query=name)
        assert "from {" in frames
        assert "to {" not in frames
    for selector in (".history path", ".history circle"):
        hidden: set[str] = {"opacity", "visibility", "stroke-dashoffset", "transform"}
        assert not hidden & set(rule(css=SCREEN, selector=selector))
    # each commit says where it stands on the line, and the style sheet shows it when the line is there
    assert (
        "var(--at, 0)"
        in rule(css=SCREEN, selector=".history circle")["animation-delay"]
    )
    assert re.search(
        pattern=r'<circle cx="\d+" cy="\d+" r="4.5" style="--at:0\.\d\d"/>', string=page
    )
    # the website printed from a browser leaves it out, as it leaves out what is pressed
    paper: str = media(css=SCREEN, query="print")
    assert "  .history,\n  .copy {" in paper
    assert rule(css=paper, selector=".copy") == {"display": "none"}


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


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_page_of_a_chapter_can_be_read_with_a_keyboard_and_a_screen_reader(
    language: Language,
) -> None:
    labels: dict[str, str] = language.labels
    for page in chapters_of(language=language).values():
        body_of_page: str = page[page.index("<body") :]
        first: re.Match[str] | None = re.search(
            pattern=r"<a [^>]*>[^<]*</a>", string=body_of_page
        )
        assert first
        assert first[0] == f'<a class="skip" href="#{MAIN_ID}">{labels["skip"]}</a>'
        assert f'<main id="{MAIN_ID}">' in body_of_page
        # each list of links says what it is, in the language of the page
        assert re.findall(
            pattern=r'<nav [^>]*aria-label="([^"]*)"', string=body_of_page
        ) == [labels["languages"], labels["contents"], labels["neighbours"]]
        # one line of the contents is the page; the top bar names its language the same way
        assert body_of_page.count(' aria-current="page"') == 2
        # the contents are open without the script, and closed by it before a phone draws the text
        assert (
            f'<details open>\n      <summary class="toc-title">{labels["contents"]}</summary>'
            in body_of_page
        )
        assert body_of_page.index("</details>\n    <script>") < body_of_page.index(
            f'<main id="{MAIN_ID}">'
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
