from html import unescape
from html.parser import HTMLParser
from itertools import pairwise
from pathlib import Path
import re
from typing import TYPE_CHECKING

import pytest

from tools import REPO_URL, ROOT
from tools.build import (
    chapter_pages,
    document_for,
    meta_for,
    print_html,
    screen_html,
)
from tools.languages import LANGUAGES, Language
from tools.markdown import (
    LONG_WORD,
    MARKS,
    WORD_OPEN,
    Document,
    extract_content,
    extract_tagline,
    extract_title,
    highlight,
    new_parser,
    split_commands,
)

if TYPE_CHECKING:
    from tools.build import Meta
    from tools.markdown import Chapter, Heading

TAG: re.Pattern[str] = re.compile(pattern=r"<[^>]+>")
# a tag that opens or closes a heading, and its level
HEADING_TAG: re.Pattern[str] = re.compile(pattern=r"<(?P<close>/?)h(?P<level>[1-6])\b")
# commands with what a renderer could spoil: a quoted space, a character HTML escapes, two programs
COMMANDS: tuple[str, ...] = (
    "git switch -c <branch> origin/<branch>",
    'git log --format="%h %s" -- <path>',
    'git commit -m "fix: a < b & c > d"',
    "git switch main && git pull --ff-only",
    "git log --oneline | head -n 3",
    "git clone https://github.com/<user>/<repo>.git",
    'git config --global alias.lg "log --graph --oneline --decorate"',
)


def text_of(markup: str) -> str:
    """What a reader selects and copies: the markup without its tags."""
    return unescape(s=TAG.sub(repl="", string=markup))


class Words(HTMLParser):
    """The marked words of a page, each with whether it is marked as long."""

    def __init__(self) -> None:
        super().__init__()
        self.words: list[tuple[str, bool]] = []
        # one entry for each span that is open: whether it is a word
        self.spans: list[bool] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "span":
            return
        classes: str = dict(attrs).get("class") or ""
        if "word" in classes.split():
            assert not any(self.spans), "a word inside a word"
            self.words.append(("", "long" in classes.split()))
        self.spans.append("word" in classes.split())

    def handle_endtag(self, tag: str) -> None:
        if tag == "span":
            self.spans.pop()

    def handle_data(self, data: str) -> None:
        if any(self.spans):
            word, long = self.words[-1]
            self.words[-1] = (word + data, long)


def test_commented_shell_block_becomes_rows() -> None:
    code = "git status                # what changed\ngit add -p                # choose hunks\n"
    assert split_commands(code=code) == [
        ("git status", "what changed"),
        ("git add -p", "choose hunks"),
    ]


def test_hash_inside_a_command_is_not_a_comment() -> None:
    assert split_commands(code='git commit -m "fix #42"   # reference an issue\n') == [
        ('git commit -m "fix #42"', "reference an issue")
    ]


def test_uncommented_shell_block_stays_a_code_block() -> None:
    assert split_commands(code="git init\ngit add .\n") is None
    assert highlight(
        code="git init\ngit add .\n", language="bash", _attrs=""
    ).startswith('<pre class="code"')


def test_highlighting_marks_programs_options_and_placeholders() -> None:
    html: str = highlight(
        code="git switch -c <branch>   # create a branch\n", language="bash", _attrs=""
    )
    assert '<span class="nf">git</span>' in html
    assert '<span class="na">-c</span>' in html
    assert '<span class="vm">&lt;branch&gt;</span>' in html
    assert '<td class="desc">create a branch</td>' in html


def test_a_word_of_a_command_is_marked_whole() -> None:
    """origin/<branch> is one word of two tokens: a line of the website ended between them."""
    html: str = highlight(
        code="git switch -c <branch> origin/<branch>   # track it\n",
        language="bash",
        _attrs="",
    )
    assert (
        '<span class="word">origin/<span class="vm">&lt;branch&gt;</span></span>'
        in html
    )
    assert '<span class="word"><span class="na">-c</span></span>' in html
    # no browser ends a line inside a word of letters: it needs no mark
    assert '<span class="w"> </span>switch<span class="w"> </span>' in html


def test_the_words_of_inline_code_are_marked() -> None:
    """In a table of a phone, git commit --amend --no-edit read "--amend -" then "-no-edit"."""
    page: str = new_parser().render(src="Run `git commit --amend --no-edit`.\n")
    assert (
        '<code>git commit <span class="word">--amend</span> '
        '<span class="word">--no-edit</span></code>'
    ) in page


def test_a_word_too_long_for_a_line_of_a_phone_is_marked_as_long() -> None:
    fits: str = "--" + "a" * (LONG_WORD - 2)
    page: str = new_parser().render(src=f"`{fits}` and `{fits}a`\n")
    assert f'<span class="word">{fits}</span>' in page
    assert f'<span class="word long">{fits}a</span>' in page


@pytest.mark.parametrize(argnames="command", argvalues=COMMANDS)
def test_the_marks_leave_a_command_as_it_is(command: str) -> None:
    """What a reader selects is the command: no character added, none changed."""
    row: str = highlight(code=f"{command}   # described\n", language="bash", _attrs="")
    cell: str = row.partition('<td class="cmd">')[2].partition("</td>")[0]
    assert text_of(markup=cell) == command
    block: str = highlight(code=f"{command}\n", language="bash", _attrs="")
    assert text_of(markup=block) == f"{command}\n"
    assert text_of(markup=new_parser().render(src=f"`{command}`\n")) == f"{command}\n"


def test_a_character_kept_for_the_marks_is_refused_in_the_code() -> None:
    """Left in the code, it would be written as a tag: a word marked where the source marks none."""
    with pytest.raises(expected_exception=ValueError, match="kept for the marks"):
        highlight(code=f"git status {MARKS[WORD_OPEN]}\n", language="bash", _attrs="")


def test_a_comment_and_a_diagram_are_left_as_they_are() -> None:
    """A comment is prose, and a diagram keeps its lines: no word of theirs is marked."""
    block: str = highlight(
        code="git init\ngit add .\ngit commit\n# a follow-up: see the co-authors\n",
        language="bash",
        _attrs="",
    )
    assert '<span class="c1"># a follow-up: see the co-authors</span>' in block
    diagram: str = highlight(
        code="work-tree ──git add──▶ index\n", language="text", _attrs=""
    )
    assert "<span" not in diagram


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_page_marks_whole_words(language: Language) -> None:
    page: str = screen_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )
    # the marks given to Pygments are all replaced by their tags
    assert not set(MARKS.values()) & set(page)
    found = Words()
    found.feed(data=page)
    assert found.words
    for word, long in found.words:
        assert not re.search(pattern=r"\s", string=word), word
        assert long == (len(word) > LONG_WORD), word


def test_bash_builtins_used_as_arguments_are_plain_text() -> None:
    html: str = highlight(
        code="git config set user.name x   # write a value\n",
        language="bash",
        _attrs="",
    )
    assert '<span class="nb">' not in html


def test_missing_markers_are_reported() -> None:
    with pytest.raises(expected_exception=ValueError, match="markers"):
        extract_content(text="# Title\n\nno markers\n")


def test_title_and_tagline_are_extracted_without_emoji() -> None:
    text = "# 📋 Git Cheat Sheet\n\n**A reference.**\n"
    assert extract_title(text=text) == "Git Cheat Sheet"
    assert extract_tagline(text=text) == "A reference."


@pytest.fixture(params=LANGUAGES, ids=lambda language: language.code)
def language(request: pytest.FixtureRequest) -> Language:
    language: Language = request.param
    if not all(path.is_file() for path in language.sources):
        pytest.skip(reason=f"{language.code} sources are not written yet")
    return language


def test_every_internal_link_points_to_an_existing_anchor(language: Language) -> None:
    document = Document(labels=language.labels)
    document.add(source=language.readme)
    document.add(
        source=language.guide,
        number_prefix="A",
        title=extract_title(text=language.guide.read_text(encoding="utf-8")),
    )
    html: str = document.render()
    anchors: set[str] = set(re.findall(pattern=r' id="([^"]+)"', string=html))
    links: set[str] = set(re.findall(pattern=r'href="#([^"]*)"', string=html))
    assert links, "expected internal links"
    assert links <= anchors, f"dangling links: {sorted(links - anchors)}"
    assert not re.search(pattern=r'href="(?!https?://|#|mailto:)', string=html), (
        "relative links must be rewritten"
    )


def test_chapters_are_numbered_and_the_guide_is_an_appendix(language: Language) -> None:
    document = Document(labels=language.labels)
    document.add(source=language.readme)
    document.add(
        source=language.guide,
        number_prefix="A",
        title=extract_title(text=language.guide.read_text(encoding="utf-8")),
    )
    document.render()
    toc: list[Heading] = document.toc()
    numbers: list[str] = [heading.number for heading in toc if heading.level == 2]
    assert numbers[0] == "01"
    assert "A1" in numbers
    assert sum(heading.level == 1 for heading in toc) == 1


def lowered(markup: str) -> str:
    """Each heading one level down: a chapter as the whole document writes it."""
    return HEADING_TAG.sub(
        repl=lambda tag: f"<{tag['close']}h{int(tag['level']) + 1}", string=markup
    )


def test_a_document_cut_into_chapters_holds_the_same_text(language: Language) -> None:
    *cheat_sheet, guide = document_for(language=language).chapters()
    parts: tuple[str, str] = (
        "\n" + "".join(lowered(markup=chapter.html) for chapter in cheat_sheet),
        guide.html,
    )
    assert document_for(language=language).render() == "\n".join(
        f'<section class="part">{part}\n</section>' for part in parts
    )


def test_a_chapter_is_the_first_heading_of_its_page(language: Language) -> None:
    for chapter in document_for(language=language).chapters():
        levels: list[int] = [
            int(tag["level"])
            for tag in HEADING_TAG.finditer(string=chapter.html)
            if not tag["close"]
        ]
        assert levels[0] == 1
        assert levels.count(1) == 1
        # below it, no level is left out
        assert all(lower - upper <= 1 for upper, lower in pairwise(levels))
        # every anchor of the page, the one of its first heading first
        assert chapter.anchors[0] == chapter.heading.anchor
        assert list(chapter.anchors) == re.findall(
            pattern=r' id="([^"]+)"', string=chapter.html
        )


def test_the_appendix_is_one_page_with_its_chapters(language: Language) -> None:
    document: Document = document_for(language=language)
    chapters: list[Chapter] = document.chapters()
    *cheat_sheet, guide = chapters
    assert [chapter.heading.number for chapter in cheat_sheet] == [
        f"{number:02d}" for number in range(1, len(cheat_sheet) + 1)
    ]
    assert not any(chapter.sections for chapter in cheat_sheet)
    assert guide.heading.level == 1
    assert guide.sections
    assert [section.number for section in guide.sections] == [
        f"A{number}" for number in range(1, len(guide.sections) + 1)
    ]
    # each line of the contents is a page, or a chapter of the appendix
    assert [heading.anchor for heading in document.toc()] == [
        heading.anchor
        for chapter in chapters
        for heading in (chapter.heading, *chapter.sections)
    ]


def test_a_document_is_rendered_and_cut_in_any_order(language: Language) -> None:
    rendered_first: Document = document_for(language=language)
    whole: str = rendered_first.render()
    cut_first: Document = document_for(language=language)
    chapters: list[Chapter] = cut_first.chapters()
    assert cut_first.render() == whole
    assert rendered_first.chapters() == chapters
    # the contents need no call before them
    assert document_for(language=language).toc() == rendered_first.toc()


def test_text_before_the_first_chapter_is_refused(tmp_path: Path) -> None:
    source: Path = tmp_path / "sheet.md"
    source.write_text(
        data="<!-- start:content -->\nA word first.\n\n## One\n<!-- end:content -->\n",
        encoding="utf-8",
    )
    document = Document(labels={})
    document.add(source=source)
    with pytest.raises(expected_exception=ValueError, match="before its first chapter"):
        document.chapters()


def test_a_document_lists_the_anchor_of_every_heading(tmp_path: Path) -> None:
    """The contents list the chapters. A PDF names every heading: each one has its anchor."""
    source: Path = tmp_path / "sheet.md"
    source.write_text(
        data=(
            "<!-- start:content -->\n## One\n\n### Inside\n\n#### Deeper\n\n## Two\n\n### Inside\n"
            "<!-- end:content -->\n"
        ),
        encoding="utf-8",
    )
    document = Document(labels={})
    document.add(source=source)
    # in the order of the document, and before it is rendered; a title met twice has two anchors
    assert document.anchors() == ["one", "inside", "deeper", "two", "inside-1"]
    assert [heading.anchor for heading in document.toc()] == ["one", "two"]
    rendered: str = document.render()
    assert [f'id="{anchor}"' in rendered for anchor in document.anchors()] == [True] * 5


def test_callouts_are_rendered(language: Language) -> None:
    page: str = print_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )
    assert 'class="callout callout-tip"' in page
    assert language.labels["tip"] in page
    assert "[!TIP]" not in page


def test_print_and_screen_pages(language: Language) -> None:
    meta: Meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    printed: str = print_html(meta=meta)
    assert 'class="cover"' in printed
    assert "@page" in printed
    assert "v9.9.9" in printed
    assert f'<html lang="{language.code}">' in printed
    screen: str = screen_html(meta=meta)
    assert 'hreflang="x-default"' in screen
    assert "downloads/" + language.pdf_name in screen
    # the language switcher names every language: only the root element says which one this is
    assert f'<html lang="{language.code}">' in screen


def test_languages_are_named_without_flags(language: Language) -> None:
    flag: re.Pattern[str] = re.compile(pattern="[\U0001f1e6-\U0001f1ff]")
    meta: Meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    for page in (screen_html(meta=meta), *chapter_pages(meta=meta).values()):
        assert not flag.search(string=page)
    for path in language.sources:
        assert not flag.search(string=path.read_text(encoding="utf-8")), path.name


def test_pages_link_the_project_instead_of_naming_a_person(language: Language) -> None:
    copyright_line: re.Match[str] | None = re.search(
        pattern=r"Copyright \(c\) [\d-]+ (.+)",
        string=(ROOT / "LICENSE").read_text(encoding="utf-8"),
    )
    assert copyright_line is not None
    holder: str = copyright_line[1]
    meta: Meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    pages: list[str] = [
        print_html(meta=meta),
        screen_html(meta=meta),
        *chapter_pages(meta=meta).values(),
    ]
    for page in pages:
        assert holder not in page
        assert 'name="author"' not in page
        assert f'<a href="{REPO_URL}">' in page
    # a page of the website writes the address of the repository; the cover of a PDF, a label
    for page in pages[1:]:
        assert f'<a href="{REPO_URL}">github.com/' in page


def test_links_to_repository_files_point_to_github() -> None:
    english: Language = LANGUAGES[0]
    page: str = print_html(
        meta=meta_for(language=english, release="v9.9.9", date="2026-01-01")
    )
    assert f'href="{REPO_URL}/blob/main/templates/default.gitignore"' in page
