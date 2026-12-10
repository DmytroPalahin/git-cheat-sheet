from collections.abc import Iterator
import datetime as dt
import html
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

import pytest

from tools import PUBLISHED, REPO_URL, ROOT, SITE_URL, build
from tools.build import (
    COMMAND_CELL,
    SITEMAP_NAME,
    SITEMAP_NAMESPACE,
    address_of,
    addresses,
    article_id,
    build_date,
    build_site,
    document_for,
    main,
    meta_for,
    project_version,
    screen_html,
    site_path,
    structured_data,
    version,
)
from tools.languages import LANGUAGES, Language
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
# what the root of the website holds beside its pages
ROOT_NAMES: frozenset[str] = frozenset(
    {"downloads", *(language.code for language in LANGUAGES)}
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
    argvalues=[("Stash", "Stash!"), ("Branches", "Downloads"), ("Stash", "🙈")],
    ids=["twice", "a folder of the site", "no word"],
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


def test_the_site_has_one_page_per_language(tmp_path: Path) -> None:
    site: Path = build_site(
        out=tmp_path, release="v9.9.9", date="2026-01-01", with_pdf=False
    )
    pages: dict[str, Path] = {
        language.code: site / language.code / "index.html" for language in LANGUAGES
    }
    pages["en"] = site / "index.html"
    assert sorted(
        path.relative_to(site).as_posix() for path in site.rglob("*.html")
    ) == (sorted(path.relative_to(site).as_posix() for path in pages.values()))
    for code, path in pages.items():
        text: str = path.read_text(encoding="utf-8")
        assert f'<html lang="{code}">' in text
        assert "v9.9.9" in text
        assert "2026-01-01" in text
    assert not (site / "downloads").exists()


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
            pattern=rf"{language.code}_[A-Z]{{2}}", string=language.locale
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
    assert things["WebSite"]["inLanguage"] == [other.code for other in LANGUAGES]
    article: dict[str, object] = things["TechArticle"]
    # the addresses are the ones the page gives elsewhere
    properties: dict[str, str] = dict(META.findall(string=page))
    found: re.Match[str] | None = CANONICAL.search(string=page)
    assert found is not None
    assert article["url"] == article["mainEntityOfPage"] == found["address"] == address
    assert article["@id"] == article_id(language=language)
    assert article["isPartOf"] == {"@id": things["WebSite"]["@id"]}
    assert article["inLanguage"] == language.code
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
def test_the_chapters_a_page_names_are_anchors_it_has(language: Language) -> None:
    page: str = screen_page(language=language)
    address: str = SITE_URL + site_path(language=language)
    chapters: object = described(page=page)["TechArticle"]["hasPart"]
    assert isinstance(chapters, list)
    assert len(chapters) == len(re.findall(pattern=r'<li><a href="#', string=page)) + 1
    for chapter in chapters:
        assert chapter["url"].startswith(f"{address}#")
        anchor: str = chapter["url"].removeprefix(f"{address}#")
        assert f' id="{anchor}"' in page
        # the words of the heading: no tag, no entity, no emoji in front
        name: str = chapter["name"]
        assert name
        assert "<" not in name
        assert "&amp;" not in name
        assert name[0].isalnum() or name[0] == "."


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


def test_a_tag_in_a_description_does_not_end_the_block() -> None:
    """Written as it is, </script> would end the block in the middle of its JSON."""
    language: Language = LANGUAGES[0]
    document: build.Document = document_for(language=language)
    document.render()
    text = "the end of a block is written </script>, and <branch> is a placeholder"
    written: str = structured_data(
        meta=meta_for(language=language, release="v9.9.9", date="2026-01-01"),
        document=document,
        description=text,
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


def test_the_sitemap_lists_the_page_of_each_language(tmp_path: Path) -> None:
    site: Path = build_site(
        out=tmp_path, release="v9.9.9", date="2026-01-01", with_pdf=False
    )
    # the file the build wrote a line above, not one received from elsewhere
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
    # the address a page gives for itself, and the date it prints
    canonical: list[str] = []
    for language in LANGUAGES:
        page: str = (site / site_path(language=language) / "index.html").read_text(
            encoding="utf-8"
        )
        found: re.Match[str] | None = CANONICAL.search(string=page)
        assert found is not None
        canonical.append(found["address"])
    assert listed == [(address, "2026-01-01") for address in canonical]
    assert len(set(canonical)) == len(LANGUAGES)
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
