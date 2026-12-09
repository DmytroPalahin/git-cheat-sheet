import re
from typing import TYPE_CHECKING

import pytest

from tools import REPO_URL, ROOT
from tools.build import meta_for, print_html, screen_html
from tools.languages import LANGUAGES, Language
from tools.markdown import (
    Document,
    extract_content,
    extract_tagline,
    extract_title,
    highlight,
    split_commands,
)

if TYPE_CHECKING:
    from tools.build import Meta
    from tools.markdown import Heading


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
    assert not flag.search(
        string=screen_html(
            meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
        )
    )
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
    for page in (print_html(meta=meta), screen_html(meta=meta)):
        assert holder not in page
        assert 'name="author"' not in page
        assert f'<a href="{REPO_URL}">github.com/' in page


def test_links_to_repository_files_point_to_github() -> None:
    english: Language = LANGUAGES[0]
    page: str = print_html(
        meta=meta_for(language=english, release="v9.9.9", date="2026-01-01")
    )
    assert f'href="{REPO_URL}/blob/main/templates/default.gitignore"' in page
