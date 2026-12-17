from collections.abc import Iterator
import datetime as dt
import html
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

import pytest

from tools import PUBLISHED, REPO_URL, ROOT, SITE_URL, build
from tools.build import (
    ARROW_RIGHT,
    COMMAND_CELL,
    SITEMAP_NAME,
    SITEMAP_NAMESPACE,
    address_of,
    addresses,
    article_id,
    build_date,
    build_site,
    chapter_pages,
    chapter_result,
    chapters_at,
    commands_of,
    document_for,
    forwarding,
    links_from,
    main,
    meta_for,
    moved,
    plain,
    print_html,
    project_version,
    screen_html,
    site_path,
    structured_data,
    title_of,
    titles_linked,
    version,
)
from tools.languages import LANGUAGES, Language, by_code
from tools.markdown import Document
from tools.social import png_size

META: re.Pattern[str] = re.compile(
    pattern=r'<meta (?:property|name)="(?P<name>[^"]+)" content="(?P<content>[^"]*)">'
)
# the width the networks ask for the large card of a shared link
CARD_WIDTH = 1200
CANONICAL: re.Pattern[str] = re.compile(
    pattern=r'<link rel="canonical" href="(?P<address>[^"]+)">'
)
ALTERNATE: re.Pattern[str] = re.compile(
    pattern=r'<link rel="alternate" hreflang="(?P<language>[^"]+)" href="(?P<address>[^"]+)">'
)
TITLE: re.Pattern[str] = re.compile(pattern=r"<title>(?P<title>[^<]*)</title>")
# a link of the text of a page, and where it leads
LINK: re.Pattern[str] = re.compile(pattern=r'<a [^>]*?href="(?P<address>[^"]*)"')
# a host that is no one's: the address of a page is worked out against it
HOST = "https://website.test/"
STRUCTURED: re.Pattern[str] = re.compile(
    pattern=r'<script type="application/ld\+json">(?P<json>.*?)</script>',
    flags=re.DOTALL,
)
RELEASE: re.Pattern[str] = re.compile(
    pattern=r"(?m)^## \[\d+\.\d+\.\d+\] - (?P<date>\d{4}-\d{2}-\d{2})$"
)
# The address of the page of each chapter, under the one of its language. Each was published: a link
# on another website and a result of a search engine lead to it. A chapter that takes another title
# takes another address, and this list then names the one that would be lost.
PROMISED: tuple[str, ...] = (
    "core-concepts",
    "setup-configuration",
    "create-or-clone-a-repository",
    "stage-commit",
    "compare-changes",
    "browse-history",
    "referring-to-commits",
    "branches",
    "merge-rebase-cherry-pick",
    "remotes-synchronization",
    "undo-recover",
    "stash",
    "tags-releases",
    "rewrite-history",
    "find-bugs",
    "power-tools",
    "gitignore-gitattributes",
    "github-github-cli",
    "workflows-best-practices",
    "under-the-hood",
    "resources",
    "gitignore-gitattributes-the-complete-guide",
)
# what the root of the website holds beside its pages: the PDFs, and a folder for each code a
# language has or had
ROOT_NAMES: frozenset[str] = frozenset(
    {"downloads"}.union(*((language.code, *language.former) for language in LANGUAGES))
)
# where a page that only sends elsewhere leads: for a browser without scripts, then with them
REFRESH: re.Pattern[str] = re.compile(
    pattern=r'<meta http-equiv="refresh" content="0; url=(?P<address>[^"]+)">'
)
REPLACED: re.Pattern[str] = re.compile(
    pattern=r'location\.replace\("(?P<address>[^"]+)" \+ location\.search \+ location\.hash\)'
)
# what a result of a search shows before it cuts: a title, then a description
TITLE_LIMIT = 60
SUMMARY_LIMIT = 160
# a description shorter than this leaves half of its two lines empty
SUMMARY_FLOOR = 100


def git_answers(
    monkeypatch: pytest.MonkeyPatch, answers: dict[str, str | None]
) -> None:
    """Replace the git of the build: one answer per subcommand, None when it has none."""
    monkeypatch.setattr(target=build, name="_git", value=lambda *args: answers[args[0]])


@pytest.fixture(autouse=True)
def no_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(name="CHEATSHEET_VERSION", raising=False)
    monkeypatch.delenv(name="SOURCE_DATE_EPOCH", raising=False)


def test_environment_variable_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(name="CHEATSHEET_VERSION", value="v9.9.9")
    assert version() == "v9.9.9"


def test_a_clean_checkout_of_a_tag_is_that_release(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    git_answers(monkeypatch=monkeypatch, answers={"describe": "v9.9.9", "status": None})
    assert version() == "v9.9.9"


def test_a_modified_checkout_of_a_tag_is_a_development_build(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    git_answers(
        monkeypatch=monkeypatch,
        answers={
            "describe": "v9.9.9",
            "status": " M README.md",
            "rev-parse": "abc1234",
        },
    )
    assert version() == f"v{project_version()}-dev+abc1234"


def test_a_commit_without_tag_is_a_development_build(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    git_answers(
        monkeypatch=monkeypatch, answers={"describe": None, "rev-parse": "abc1234"}
    )
    assert version() == f"v{project_version()}-dev+abc1234"


def test_a_build_without_git_is_a_development_build(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    git_answers(monkeypatch=monkeypatch, answers={"describe": None, "rev-parse": None})
    assert version() == f"v{project_version()}-dev"


def test_project_version_is_semver() -> None:
    assert re.fullmatch(pattern=r"\d+\.\d+\.\d+", string=project_version())


def test_the_date_is_the_one_of_the_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    git_answers(monkeypatch=monkeypatch, answers={"log": "1767225600"})  # 2026-01-01
    monkeypatch.setenv(name="SOURCE_DATE_EPOCH", value="86400")
    assert build_date() == "1970-01-02"


def test_the_date_is_else_the_one_of_the_commit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    git_answers(monkeypatch=monkeypatch, answers={"log": "1767225600"})
    assert build_date() == "2026-01-01"


def test_the_date_is_today_without_git(monkeypatch: pytest.MonkeyPatch) -> None:
    git_answers(monkeypatch=monkeypatch, answers={"log": None})
    assert build_date() == dt.datetime.now(tz=dt.UTC).date().isoformat()


def test_an_address_is_the_words_of_a_title() -> None:
    assert address_of(title="Merge, rebase & cherry-pick") == "merge-rebase-cherry-pick"
    assert address_of(title=".gitignore & .gitattributes") == "gitignore-gitattributes"
    assert address_of(title="Stash") == "stash"


def test_an_address_once_published_is_kept() -> None:
    lost: list[str] = [address for address in PROMISED if address not in addresses()]
    assert not lost, f"links to these pages would lead nowhere: {lost}"


def test_each_chapter_has_an_address_of_its_own() -> None:
    found: tuple[str, ...] = addresses()
    chapters: int = len(document_for(language=LANGUAGES[0]).chapters())
    assert len(found) == len(set(found)) == chapters
    for address in found:
        # letters and digits, as an address is typed and read aloud
        assert re.fullmatch(pattern=r"[a-z0-9]+(?:-[a-z0-9]+)*", string=address), (
            address
        )
    assert not ROOT_NAMES.intersection(found)


@pytest.fixture
def addresses_worked_out_again() -> Iterator[None]:
    """The addresses are worked out once for a build: a test that gives other chapters forgets them,
    before it and after it."""
    addresses.cache_clear()
    yield
    addresses.cache_clear()


@pytest.mark.usefixtures("addresses_worked_out_again")
@pytest.mark.parametrize(
    argnames="titles",
    argvalues=[
        ("Stash", "Stash!"),
        ("Branches", "Downloads"),
        ("Branches", "UA"),
        ("Branches", "UK"),
        ("Stash", "🙈"),
    ],
    ids=[
        "twice",
        "a folder of the site",
        "the folder of a language",
        "the folder a language had",
        "no word",
    ],
)
def test_two_pages_at_one_address_are_refused(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, titles: tuple[str, str]
) -> None:
    source: Path = tmp_path / "sheet.md"
    chapters: str = "".join(f"## {title}\n\nA line.\n\n" for title in titles)
    source.write_text(
        data=f"<!-- start:content -->\n{chapters}<!-- end:content -->\n",
        encoding="utf-8",
    )
    sheet = Document(labels={})
    sheet.add(source=source)
    monkeypatch.setattr(target=build, name="document_for", value=lambda **_: sheet)
    with pytest.raises(expected_exception=ValueError, match="one address"):
        addresses()


def test_a_chapter_is_under_the_address_of_its_language() -> None:
    english, french = LANGUAGES[:2]
    assert site_path(language=english) == ""
    assert site_path(language=english, address="stash") == "stash/"
    assert site_path(language=french) == "fr/"
    assert site_path(language=french, address="stash") == "fr/stash/"


def test_a_language_is_named_for_a_reader_and_tagged_for_a_browser() -> None:
    """The code names the files and the addresses, the tag is the one of BCP 47.

    Ukrainian is `ua` for a reader, the code of the country, and `uk` for a browser, a screen
    reader and a search engine: ISO 639-1 knows no language `ua`.
    """
    ukrainian: Language = by_code(code="ua")
    assert (ukrainian.tag, ukrainian.locale) == ("uk", "uk_UA")
    assert ukrainian.readme.name == "README.ua.md"
    assert ukrainian.pdf_name == "git-cheat-sheet-ua.pdf"
    assert site_path(language=ukrainian, address="stash") == "ua/stash/"
    page: str = screen_page(language=ukrainian)
    assert '<html lang="uk">' in page
    assert 'hreflang="uk"' in page
    assert 'hreflang="ua"' not in page
    for language in LANGUAGES:
        # the two letters of ISO 639-1, which open the locale; the folder of the guide has the code
        assert re.fullmatch(pattern=r"[a-z]{2}", string=language.tag)
        assert language.locale.startswith(f"{language.tag}_")
        assert language.guide.parent.name == language.code


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The website without its PDFs, built once for the tests that only read it."""
    return build_site(
        out=tmp_path_factory.mktemp(basename="built"),
        release="v9.9.9",
        date="2026-01-01",
        with_pdf=False,
    )


def files_of(site: Path) -> dict[str, str]:
    """Each HTML file of a built website, by its address under the root: «», «stash/», «fr/stash/»."""
    return {
        path.parent.relative_to(site).as_posix().removeprefix(".").rstrip("/")
        + ("" if path.parent == site else "/"): path.read_text(encoding="utf-8")
        for path in site.rglob("*.html")
    }


def pages_of(site: Path) -> dict[str, str]:
    """Each page of a built website: its files, without those a former address sends from."""
    former: dict[str, tuple[Language, str]] = moved()
    return {
        address: text
        for address, text in files_of(site=site).items()
        if address not in former
    }


def chapters_of(language: Language) -> dict[str, str]:
    return chapter_pages(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )


def test_the_site_has_the_cheat_sheet_and_each_chapter_in_each_language(
    site: Path,
) -> None:
    pages: dict[str, str] = pages_of(site=site)
    expected: dict[str, Language] = {
        site_path(language=language, address=address): language
        for language in LANGUAGES
        for address in ("", *addresses())
    }
    assert sorted(pages) == sorted(expected)
    for address, language in expected.items():
        assert f'<html lang="{language.tag}">' in pages[address]
        assert "v9.9.9" in pages[address]
    for language in LANGUAGES:
        assert "2026-01-01" in pages[site_path(language=language)]
    assert not (site / "downloads").exists()


def test_a_former_address_sends_to_the_page_of_today(site: Path) -> None:
    """Until 1.4.0 the Ukrainian pages were under /uk/: a PDF already downloaded, another website
    and a search engine still ask for them there."""
    pages: dict[str, str] = pages_of(site=site)
    files: dict[str, str] = files_of(site=site)
    former: dict[str, tuple[Language, str]] = moved()
    assert sorted(former) == sorted(
        ["uk/", *(f"uk/{address}/" for address in addresses())]
    )
    assert sorted(set(files) - set(pages)) == sorted(former)
    for old, (language, address) in former.items():
        new: str = site_path(language=language, address=address)
        assert new in pages
        file: str = files[old]
        assert f'<html lang="{language.tag}">' in file
        # a search engine keeps the address of today
        canonical: re.Match[str] | None = CANONICAL.search(string=file)
        assert canonical is not None
        assert canonical["address"] == SITE_URL + new
        # three ways lead there: without scripts, with them and the anchor asked for, by hand
        ways: list[str] = [
            found["address"]
            for pattern in (REFRESH, REPLACED, LINK)
            for found in pattern.finditer(string=file)
        ]
        assert len(ways) == 3, old
        # from the folder the website is in: a way that climbs too high leaves the website
        assert {urljoin(base=SITE_URL + old, url=way) for way in ways} == {
            SITE_URL + new
        }
        assert "/>" not in file
    # the sitemap lists the pages of today alone
    listed: str = (site / SITEMAP_NAME).read_text(encoding="utf-8")
    assert f"{SITE_URL}ua/</loc>" in listed
    assert f"{SITE_URL}uk/" not in listed


def test_a_language_that_kept_its_code_leaves_no_former_address() -> None:
    assert [language.code for language in LANGUAGES if language.former] == ["ua"]
    french: Language = by_code(code="fr")
    assert not french.former_pdf_names
    assert not any(old.startswith("fr/") for old in moved())


def test_a_former_page_names_the_cheat_sheet_and_no_other_address() -> None:
    ukrainian: Language = by_code(code="ua")
    file: str = forwarding(
        meta=meta_for(language=ukrainian, release="v9.9.9", date="2026-01-01"),
        old="uk/stash/",
        address="stash",
    )
    title: re.Match[str] | None = TITLE.search(string=file)
    assert title is not None
    assert title["title"] in screen_page(language=ukrainian)
    assert file.count("../../ua/stash/") == 3
    assert "v9.9.9" not in file


def test_the_site_keeps_a_pdf_under_its_former_name(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The cover of each PDF up to 1.4.0 links to downloads/git-cheat-sheet-uk.pdf."""

    def printed(
        languages: list[Language], out: Path, release: str, date: str
    ) -> list[Path]:
        assert (release, date) == ("v9.9.9", "2026-01-01")
        (out / "pdf").mkdir(parents=True)
        files: list[Path] = [out / "pdf" / language.pdf_name for language in languages]
        for language, file in zip(languages, files, strict=True):
            file.write_bytes(data=f"the PDF in {language.name}".encode())
        return files

    monkeypatch.setattr(target=build, name="build_pdf", value=printed)
    site: Path = build_site(
        out=tmp_path, release="v9.9.9", date="2026-01-01", with_pdf=True
    )
    names: list[str] = sorted(path.name for path in (site / "downloads").iterdir())
    assert names == sorted(
        [*(language.pdf_name for language in LANGUAGES), "git-cheat-sheet-uk.pdf"]
    )
    assert (site / "downloads" / "git-cheat-sheet-uk.pdf").read_bytes() == (
        site / "downloads" / "git-cheat-sheet-ua.pdf"
    ).read_bytes()
    assert (
        "Українська".encode()
        in (site / "downloads" / "git-cheat-sheet-uk.pdf").read_bytes()
    )


def test_a_link_of_a_page_finds_what_it_leads_to(site: Path) -> None:
    """A page of the website, with the anchor the link names; a PDF is not built here."""
    pages: dict[str, str] = pages_of(site=site)
    anchors: dict[str, set[str]] = {
        address: set(re.findall(pattern=r' id="([^"]+)"', string=page))
        for address, page in pages.items()
    }
    downloads: set[str] = {f"downloads/{language.pdf_name}" for language in LANGUAGES}
    for address, page in pages.items():
        inside: int = 0
        for link in LINK.finditer(string=page):
            there = urlsplit(
                url=urljoin(base=HOST + address, url=html.unescape(link["address"]))
            )
            if not there.geturl().startswith(HOST):
                continue
            inside += 1
            target: str = there.path.removeprefix("/")
            if target in downloads:
                continue
            assert target in pages, f"{address}: {link['address']} is not a page"
            if there.fragment:
                assert unquote(string=there.fragment) in anchors[target], (
                    f"{address}: {link['address']} names no heading"
                )
        # the top bar alone has five: the cheat sheet, and each language
        assert inside > len(LANGUAGES), address


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_pages_of_the_chapters_hold_the_text_of_the_cheat_sheet(
    language: Language,
) -> None:
    pages: dict[str, str] = chapters_of(language=language)
    assert list(pages) == list(addresses())
    whole: str = screen_page(language=language)
    # each command is on one of them, once
    commands: int = sum(page.count(COMMAND_CELL) for page in pages.values())
    assert commands == whole.count(COMMAND_CELL) > 0
    chapters = document_for(language=language).chapters()
    for page, chapter in zip(pages.values(), chapters, strict=True):
        # the title of the chapter is the one first heading of the page, without its emoji
        first: list[str] = re.findall(pattern=r"(?s)<h1\b[^>]*>(.*?)</h1>", string=page)
        assert len(first) == 1
        assert plain(markup=first[0]).endswith(plain(markup=chapter.heading.html))
        assert (
            f'<h1 id="{chapter.heading.anchor}"' in page or 'class="part-title"' in page
        )


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_page_of_a_chapter_names_itself_and_its_translations(
    language: Language,
) -> None:
    meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    chapters = document_for(language=language).chapters()
    for (address, page), chapter in zip(
        chapters_of(language=language).items(), chapters, strict=True
    ):
        here: str = SITE_URL + site_path(language=language, address=address)
        canonical: re.Match[str] | None = CANONICAL.search(string=page)
        assert canonical is not None
        assert canonical["address"] == here
        # the same chapter in each language, this one included; without a language, the English one
        assert dict(ALTERNATE.findall(string=page)) == {
            **{
                other.tag: SITE_URL + site_path(language=other, address=address)
                for other in LANGUAGES
            },
            "x-default": SITE_URL + site_path(language=LANGUAGES[0], address=address),
        }
        title: re.Match[str] | None = TITLE.search(string=page)
        assert title is not None
        # the chapter first: a result of a search cuts the end of a long title
        name: str = plain(markup=chapter.heading.html)
        assert html.unescape(title["title"]) == f"{name} — {meta.title}"
        properties: dict[str, str] = dict(META.findall(string=page))
        assert properties["og:url"] == here
        assert properties["og:type"] == "article"
        assert properties["og:title"] == title["title"]


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_contents_of_the_page_of_a_chapter_lead_to_the_pages(
    language: Language,
) -> None:
    pages: dict[str, str] = chapters_of(language=language)
    found: list[str] = list(pages)
    chapters = document_for(language=language).chapters()
    for index, (page, chapter) in enumerate(zip(pages.values(), chapters, strict=True)):
        start: int = page.index('<nav class="sidebar"')
        contents: str = page[start : page.index("</nav>", start)]
        # first, the way to the whole cheat sheet, which opens at this chapter
        assert (
            f'<p class="toc-whole"><a href="../#{chapter.heading.anchor}">' in contents
        )
        # then a line for each chapter: its page, without a fragment
        lines: list[tuple[str, str]] = re.findall(
            pattern=r'<a(?P<state>[^>]*) href="(?P<href>[^"#]*)">', string=contents
        )
        assert [href for _, href in lines] == [f"../{address}/" for address in found]
        # the chapters before it are read, it is the page, the others are to come
        assert [state for state, _ in lines] == [
            *[' class="done"'] * index,
            ' class="active" aria-current="page"',
            *[""] * (len(found) - index - 1),
        ]
        ways: dict[str, str] = dict(
            re.findall(
                pattern=r'rel="(prev|next)" href="([^"]*)"',
                string=page[page.index('<nav class="pager"') :],
            )
        )
        expected: dict[str, str] = {}
        if index:
            expected["prev"] = f"../{found[index - 1]}/"
        if index + 1 < len(found):
            expected["next"] = f"../{found[index + 1]}/"
        assert ways == expected


def test_an_anchor_is_found_from_the_page_of_any_chapter() -> None:
    chapters = dict(
        zip(addresses(), document_for(language=LANGUAGES[0]).chapters(), strict=True)
    )
    first, second = list(chapters)[:2]
    title, inside = chapters[second].anchors[:2]
    from_the_first: dict[str, str] = links_from(chapters=chapters, here=first)
    from_itself: dict[str, str] = links_from(chapters=chapters, here=second)
    # the title of a chapter is its page, from anywhere
    assert from_the_first[title] == from_itself[title] == f"../{second}/"
    # a heading under it: a fragment of the page being read, or of the page of its chapter
    assert from_itself[inside] == f"#{inside}"
    assert from_the_first[inside] == f"../{second}/#{inside}"


def test_a_link_to_another_chapter_leads_to_its_page() -> None:
    """The chapter on .gitignore sends to the appendix: an anchor of the whole cheat sheet, a page here."""
    english: Language = LANGUAGES[0]
    guide = document_for(language=english).chapters()[-1]
    assert f'href="#{guide.heading.anchor}"' in screen_page(language=english)
    page: str = chapters_of(language=english)["gitignore-gitattributes"]
    text: str = page[page.index('<div class="content chapter">') :]
    assert f'href="../{addresses()[-1]}/"' in text[: text.index('<nav class="pager"')]
    assert f'href="#{guide.heading.anchor}"' not in page


def test_a_shared_link_shows_an_image_that_the_site_serves(tmp_path: Path) -> None:
    site: Path = build_site(
        out=tmp_path, release="v9.9.9", date="2026-01-01", with_pdf=False
    )
    for language in LANGUAGES:
        address: str = SITE_URL + site_path(language=language)
        page: str = (site / site_path(language=language) / "index.html").read_text(
            encoding="utf-8"
        )
        found: list[tuple[str, str]] = META.findall(string=page)
        properties: dict[str, str] = dict(found)
        assert properties["og:url"] == address
        assert properties["og:locale"] == language.locale
        assert re.fullmatch(
            pattern=rf"{language.tag}_[A-Z]{{2}}", string=language.locale
        )
        assert sorted(
            content for name, content in found if name == "og:locale:alternate"
        ) == sorted(other.locale for other in LANGUAGES if other is not language)
        assert properties["twitter:card"] == "summary_large_image"
        assert properties["og:image:alt"]
        # the address of the image is one of the site, and the site has that file
        assert properties["og:image"].startswith(SITE_URL)
        image: Path = site / properties["og:image"].removeprefix(SITE_URL)
        width, height = png_size(path=image)
        assert width >= CARD_WIDTH
        assert (properties["og:image:width"], properties["og:image:height"]) == (
            str(object=width),
            str(object=height),
        )


def screen_page(language: Language) -> str:
    return screen_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )


def described(page: str) -> dict[str, dict[str, object]]:
    """What the page says of itself for a machine: each thing of its JSON-LD block, by its type."""
    blocks: list[str] = STRUCTURED.findall(string=page)
    assert len(blocks) == 1
    data: dict[str, object] = json.loads(s=blocks[0])
    assert data["@context"] == "https://schema.org"
    graph: object = data["@graph"]
    assert isinstance(graph, list)
    return {thing["@type"]: thing for thing in graph}


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_page_describes_itself_to_a_search_engine(language: Language) -> None:
    page: str = screen_page(language=language)
    address: str = SITE_URL + site_path(language=language)
    things: dict[str, dict[str, object]] = described(page=page)
    assert sorted(things) == ["TechArticle", "WebSite"]
    assert things["WebSite"]["url"] == SITE_URL
    assert things["WebSite"]["inLanguage"] == [other.tag for other in LANGUAGES]
    article: dict[str, object] = things["TechArticle"]
    # the addresses are the ones the page gives elsewhere
    properties: dict[str, str] = dict(META.findall(string=page))
    found: re.Match[str] | None = CANONICAL.search(string=page)
    assert found is not None
    assert article["url"] == article["mainEntityOfPage"] == found["address"] == address
    assert article["@id"] == article_id(language=language)
    assert article["isPartOf"] == {"@id": things["WebSite"]["@id"]}
    assert article["inLanguage"] == language.tag
    assert article["description"] == html.unescape(s=properties["description"])
    image: object = article["image"]
    assert isinstance(image, dict)
    assert image["url"] == properties["og:image"]
    assert (str(object=image["width"]), str(object=image["height"])) == (
        properties["og:image:width"],
        properties["og:image:height"],
    )
    assert (article["datePublished"], article["dateModified"]) == (
        PUBLISHED,
        "2026-01-01",
    )
    assert article["version"] == "9.9.9"
    pdf: object = article["encoding"]
    assert isinstance(pdf, dict)
    assert pdf["contentUrl"] == f"{SITE_URL}downloads/{language.pdf_name}"
    # the author is the project: a page names no person (test_markdown.py)
    assert article["author"] == article["publisher"]
    author: object = article["author"]
    assert isinstance(author, dict)
    assert (author["@type"], author["url"]) == ("Organization", REPO_URL)


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_chapters_a_page_names_are_the_pages_of_its_chapters(
    language: Language,
) -> None:
    named: object = described(page=screen_page(language=language))["TechArticle"][
        "hasPart"
    ]
    assert isinstance(named, list)
    pages: dict[str, str] = chapters_of(language=language)
    assert len(named) == len(pages)
    for chapter, (address, page) in zip(named, pages.items(), strict=True):
        # the article that page describes itself as, under the same name and at the same address
        article: dict[str, object] = described(page=page)["TechArticle"]
        assert chapter == {
            "@type": "TechArticle",
            "@id": article["@id"],
            "name": article["headline"],
            "url": article["url"],
        }
        assert chapter["url"] == SITE_URL + site_path(
            language=language, address=address
        )
        # the words of the heading: no tag, no entity, no emoji in front
        name: str = chapter["name"]
        assert name
        assert "<" not in name
        assert "&amp;" not in name
        assert name[0].isalnum() or name[0] == "."


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_title_of_a_chapter_leads_to_its_page(language: Language) -> None:
    """In the whole cheat sheet: the one link a search engine follows from a chapter to its page."""
    page: str = screen_page(language=language)
    found: dict[str, build.Chapter] = chapters_at(
        document=document_for(language=language)
    )
    *chapters, (guide, appendix) = found.items()
    for address, chapter in chapters:
        heading = chapter.heading
        start, space, last = title_of(heading=heading).rpartition(" ")
        # the last word and the arrow are one piece: a line never starts with the arrow alone
        assert (
            f'<h2 id="{heading.anchor}" data-num="{heading.number}">'
            f'<a href="{address}/">{start}{space}<span class="end">{last}{ARROW_RIGHT}</span></a></h2>'
        ) in page
        assert last
        assert "<" not in last
    # the label above the title of the appendix is no part of the link
    assert re.search(
        pattern=(
            rf'<h1 class="part-title" id="{re.escape(pattern=appendix.heading.anchor)}">'
            rf'<span class="part-label">[^<]+</span><a href="{guide}/">[^<]+<span class="end">[^<]+<svg'
        ),
        string=page,
    )
    # a chapter of the appendix has no page of its own, and a heading under a chapter neither
    titles = r"(?s)<h(?P<level>[1-6])\b[^>]*>(?:<span[^>]*>[^<]*</span>)?<a href="
    assert re.findall(pattern=titles, string=page) == [
        *["2"] * len(chapters),
        "1",
    ]
    assert len(appendix.sections) > 0
    # a PDF is read on a screen too: there a title leads to the website, a chapter to its page and
    # a chapter of the appendix to its place in the page of the appendix (tests/test_pdf.py)
    printed: str = print_html(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01")
    )
    online = r'(?s)<h(?P<level>[1-6])\b[^>]*>(?:<span[^>]*>[^<]*</span>)?<a class="up"[^>]*></a><a href="https://'
    assert re.findall(pattern=online, string=printed) == [
        *["2"] * len(chapters),
        "1",
        *["2"] * len(appendix.sections),
    ]


@pytest.mark.parametrize(
    argnames=("title", "linked"),
    argvalues=[
        ("Stash", '<span class="end">Stash{arrow}</span>'),
        ("Tags &amp; releases", 'Tags &amp; <span class="end">releases{arrow}</span>'),
        # cut at its last space, the tag would be in two pieces
        (
            'The file <code class="name">.gitignore</code>',
            'The file <code class="name">.gitignore</code><span class="end">{arrow}</span>',
        ),
    ],
    ids=["one word", "words", "a tag at the end"],
)
def test_the_arrow_of_a_title_stays_with_its_last_word(title: str, linked: str) -> None:
    english: Language = LANGUAGES[0]
    found: dict[str, build.Chapter] = chapters_at(
        document=document_for(language=english)
    )
    address, chapter = next(iter(found.items()))
    others: str = "".join(
        f'<h2 id="{other.heading.anchor}">Another</h2>\n'
        for other in list(found.values())[1:]
    )
    text: str = f'<h2 id="{chapter.heading.anchor}" data-num="01">{title}</h2>\n'
    assert titles_linked(content=text + others, chapters=found).startswith(
        f'<h2 id="{chapter.heading.anchor}" data-num="01"><a href="{address}/">'
        f"{linked.format(arrow=ARROW_RIGHT)}</a></h2>\n"
    )


def test_a_title_that_is_not_once_in_the_text_is_refused() -> None:
    english: Language = LANGUAGES[0]
    found: dict[str, build.Chapter] = chapters_at(
        document=document_for(language=english)
    )
    title = '<h2 id="{anchor}" data-num="01">A chapter</h2>\n'
    text: str = "".join(
        title.format(anchor=chapter.heading.anchor) for chapter in found.values()
    )
    linked: str = titles_linked(content=text, chapters=found)
    assert linked.count(
        f'">A <span class="end">chapter{ARROW_RIGHT}</span></a></h2>'
    ) == len(found)
    first: str = title.format(anchor=next(iter(found.values())).heading.anchor)
    for wrong, times in ((text.replace(first, ""), 0), (text + first, 2)):
        with pytest.raises(
            expected_exception=ValueError, match=f"is {times} times in the text"
        ):
            titles_linked(content=wrong, chapters=found)


def test_a_page_names_its_translations() -> None:
    source, *translations = LANGUAGES
    work: dict[str, object] = described(page=screen_page(language=source))[
        "TechArticle"
    ]
    assert work["workTranslation"] == [
        {"@id": article_id(language=language)} for language in translations
    ]
    assert "translationOfWork" not in work
    for language in translations:
        article: dict[str, object] = described(page=screen_page(language=language))[
            "TechArticle"
        ]
        assert article["translationOfWork"] == {"@id": work["@id"]}
        assert "workTranslation" not in article


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_page_of_a_chapter_describes_itself_to_a_search_engine(
    language: Language,
) -> None:
    chapters = document_for(language=language).chapters()
    pages: dict[str, str] = chapters_of(language=language)
    for position, ((address, page), chapter) in enumerate(
        zip(pages.items(), chapters, strict=True), start=1
    ):
        here: str = SITE_URL + site_path(language=language, address=address)
        things: dict[str, dict[str, object]] = described(page=page)
        assert sorted(things) == ["TechArticle", "WebSite"]
        assert things["WebSite"]["url"] == SITE_URL
        article: dict[str, object] = things["TechArticle"]
        assert article["@id"] == article_id(language=language, address=address)
        assert article["url"] == article["mainEntityOfPage"] == here
        # a part of the cheat sheet of its language, at the place of its chapter
        assert article["isPartOf"] == {"@id": article_id(language=language)}
        assert article["position"] == position
        assert article["headline"] == plain(markup=chapter.heading.html)
        assert article["inLanguage"] == language.tag
        properties: dict[str, str] = dict(META.findall(string=page))
        assert article["description"] == html.unescape(s=properties["description"])
        assert properties["og:description"] == properties["description"]
        assert (article["datePublished"], article["dateModified"]) == (
            PUBLISHED,
            "2026-01-01",
        )
        # the PDF is the one of the whole cheat sheet: its page names it
        assert "encoding" not in article
        author: object = article["author"]
        assert isinstance(author, dict)
        assert (author["@type"], author["url"]) == ("Organization", REPO_URL)
        # the same chapter in the other languages
        if language is LANGUAGES[0]:
            assert article["workTranslation"] == [
                {"@id": article_id(language=other, address=address)}
                for other in LANGUAGES[1:]
            ]
        else:
            assert article["translationOfWork"] == {
                "@id": article_id(language=LANGUAGES[0], address=address)
            }
        # the appendix names its chapters, each an anchor of its page; a chapter holds none
        parts: object = article.get("hasPart", [])
        assert isinstance(parts, list)
        assert [part["url"] for part in parts] == [
            f"{here}#{section.anchor}" for section in chapter.sections
        ]
        for part in parts:
            assert f' id="{part["url"].removeprefix(f"{here}#")}"' in page
    assert sum("hasPart" in page for page in pages.values()) == 1


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_description_of_a_chapter_names_its_commands(language: Language) -> None:
    meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    chapters = document_for(language=language).chapters()
    summaries: list[str] = []
    with_commands: int = 0
    for chapter in chapters:
        title, summary = chapter_result(meta=meta, chapter=chapter)
        summaries.append(summary)
        name: str = plain(markup=chapter.heading.html)
        assert title == f"{name} — {meta.title}"
        assert summary.startswith(name)
        assert len(summary) <= SUMMARY_LIMIT, summary
        assert "{" not in summary
        commands: list[str] = commands_of(markup=chapter.html)
        if not commands:
            assert summary == language.labels["chapter_plain"].format(
                chapter=name, languages=len(LANGUAGES)
            )
            continue
        with_commands += 1
        # the first commands of the chapter, in its order: all of them and a full stop, or «…»
        written: dict[str, int] = {
            language.labels["chapter_summary"].format(
                chapter=name,
                commands=", ".join(commands[:count])
                + ("." if count == len(commands) else "…"),
                languages=len(LANGUAGES),
            ): count
            for count in range(1, len(commands) + 1)
        }
        assert summary in written
        # as many as a result of a search shows: one more would be cut
        assert all(
            len(longer) > SUMMARY_LIMIT
            for longer, count in written.items()
            if count > written[summary]
        )
    assert with_commands > len(chapters) // 2
    # no two pages of a language are described with the same words, the whole cheat sheet included
    whole: str = dict(META.findall(string=screen_page(language=language)))[
        "description"
    ]
    assert len({html.unescape(s=whole), *summaries}) == len(summaries) + 1


def test_the_commands_of_a_text_are_named_once_in_its_order() -> None:
    def cell(code: str) -> str:
        return f"<tr>{COMMAND_CELL}<code>{code}</code></td><td>what it does</td></tr>"

    markup: str = "".join(
        cell(code=code)
        for code in (
            '<span class="nf">git</span> stash',
            '<span class="nf">git</span> stash pop <span class="word">--index</span>',
            '<span class="nf">gh</span> pr create',
            '<span class="nf">git</span> <span class="word">--version</span>',
            "curl -fsSL https://example.com",
            '<span class="nf">git</span> switch main &amp;&amp; git pull',
            '<span class="nf">git</span> stash list',
        )
    )
    # a program and its command; an option is none, another program neither
    assert commands_of(markup=markup) == ["git stash", "gh pr", "git switch"]
    assert commands_of(markup="<p>git stash, in a sentence</p>") == []


def test_a_description_too_long_keeps_its_first_command() -> None:
    """A chapter of one command and a very long title: the list cannot be cut shorter."""
    english: Language = LANGUAGES[0]
    meta = meta_for(language=english, release="v9.9.9", date="2026-01-01")
    chapter = document_for(language=english).chapters()[11]
    assert commands_of(markup=chapter.html) == ["git stash"]
    chapter.heading.html = "A title " * 20
    _, summary = chapter_result(meta=meta, chapter=chapter)
    assert len(summary) > SUMMARY_LIMIT
    assert " — git stash. " in summary


def test_a_tag_in_a_description_does_not_end_the_block() -> None:
    """Written as it is, </script> would end the block in the middle of its JSON."""
    text = "the end of a block is written </script>, and <branch> is a placeholder"
    written: str = structured_data(
        meta=meta_for(language=LANGUAGES[0], release="v9.9.9", date="2026-01-01"),
        description=text,
        parts=[],
    )
    # the two tags of the block itself, and no other
    assert written.count("<") == len(["<script", "</script"])
    assert described(page=written)["TechArticle"]["description"] == text


def test_the_cheat_sheet_is_published_since_its_first_release() -> None:
    releases: list[str] = RELEASE.findall(
        string=(ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    )
    assert min(releases) == releases[-1] == PUBLISHED


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_title_and_the_description_fit_a_search_result(language: Language) -> None:
    page: str = screen_page(language=language)
    meta: build.Meta = meta_for(language=language, release="v9.9.9", date="2026-01-01")
    found: re.Match[str] | None = re.search(
        pattern=r"<title>(.*?)</title>", string=page
    )
    assert found is not None
    title: str = html.unescape(s=found[1])
    assert title.startswith(meta.title)
    assert len(meta.title) < len(title) <= TITLE_LIMIT
    properties: dict[str, str] = dict(META.findall(string=page))
    summary: str = html.unescape(s=properties["description"])
    assert SUMMARY_FLOOR <= len(summary) <= SUMMARY_LIMIT
    # what it counts is what the page holds
    commands: int = page.count(COMMAND_CELL)
    assert commands >= 10
    assert summary.startswith(f"{commands // 10 * 10}+ ")
    assert f" {len(LANGUAGES)} " in summary
    assert "{" not in title + summary
    # a shared link keeps the short title and the tagline: a card has less room than a result
    assert properties["og:title"] == meta.title
    assert html.unescape(s=properties["og:description"]) == meta.tagline
    # the image may be shown large, in a feed of recommendations too
    assert properties["robots"] == "max-image-preview:large"


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_page_is_written_as_the_w3c_validator_reads_it(language: Language) -> None:
    """Its two remarks on the pages of 1.2.1: a space in an address, a slash that closes nothing."""
    page: str = screen_page(language=language)
    head: str = page[: page.index("</head>")]
    icon: re.Match[str] | None = re.search(
        pattern=r'<link rel="icon" href="(?P<address>[^"]+)">', string=head
    )
    assert icon is not None
    assert icon["address"].startswith("data:image/svg+xml,")
    assert " " not in icon["address"]
    assert "/>" not in head


def test_the_sitemap_lists_each_page_of_the_website(site: Path) -> None:
    # the file the build wrote, not one received from elsewhere
    root: ET.Element = ET.fromstring(  # noqa: S314
        text=(site / SITEMAP_NAME).read_text(encoding="utf-8")
    )
    space: dict[str, str] = {"s": SITEMAP_NAMESPACE}
    assert root.tag == f"{{{SITEMAP_NAMESPACE}}}urlset"
    listed: list[tuple[str | None, str | None]] = [
        (
            url.findtext(path="s:loc", namespaces=space),
            url.findtext(path="s:lastmod", namespaces=space),
        )
        for url in root.findall(path="s:url", namespaces=space)
    ]
    # the address a page gives for itself, and the date the cheat sheet prints: the cheat sheet of
    # a language, then its chapters as they are read
    canonical: list[str] = []
    for language in LANGUAGES:
        for address in ("", *addresses()):
            page: str = (
                site / site_path(language=language, address=address) / "index.html"
            ).read_text(encoding="utf-8")
            found: re.Match[str] | None = CANONICAL.search(string=page)
            assert found is not None
            canonical.append(found["address"])
    assert listed == [(address, "2026-01-01") for address in canonical]
    # every page the build wrote, each once
    assert len(set(canonical)) == len(canonical) == len(pages_of(site=site))
    assert all(address.startswith(SITE_URL) for address in canonical)


def test_a_site_is_built_again_from_nothing(tmp_path: Path) -> None:
    stale: Path = tmp_path / "site" / "old" / "index.html"
    stale.parent.mkdir(parents=True)
    stale.write_text(data="a page of a former build", encoding="utf-8")
    build_site(out=tmp_path, release="v9.9.9", date="2026-01-01", with_pdf=False)
    assert not stale.exists()


def test_html_is_built_for_the_languages_asked_for(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(argv=["html", "--lang", "fr", "--out", str(object=tmp_path)]) == 0
    assert [path.name for path in (tmp_path / "html").iterdir()] == ["fr.html"]
    assert "fr.html" in capsys.readouterr().out


@pytest.mark.parametrize(
    argnames="arguments",
    argvalues=[["site", "--lang", "fr"], ["html", "--no-pdf"], ["pdf", "--no-pdf"]],
    ids=" ".join,
)
def test_an_option_that_a_target_does_not_use_is_refused(
    arguments: list[str], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(expected_exception=SystemExit) as stopped:
        main(argv=[*arguments, "--out", str(object=tmp_path)])
    assert stopped.value.code == 2
    assert "goes with" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []
