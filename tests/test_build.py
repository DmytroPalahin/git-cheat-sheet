import datetime as dt
import html
from pathlib import Path
import re
from xml.etree import ElementTree as ET

import pytest

from tools import SITE_URL, build
from tools.build import (
    COMMAND_CELL,
    SITEMAP_NAME,
    SITEMAP_NAMESPACE,
    build_date,
    build_site,
    main,
    meta_for,
    project_version,
    screen_html,
    site_path,
    version,
)
from tools.languages import LANGUAGES, Language
from tools.social import png_size

META: re.Pattern[str] = re.compile(
    pattern=r'<meta (?:property|name)="(?P<name>[^"]+)" content="(?P<content>[^"]*)">'
)
# the width the networks ask for the large card of a shared link
CARD_WIDTH = 1200
CANONICAL: re.Pattern[str] = re.compile(
    pattern=r'<link rel="canonical" href="(?P<address>[^"]+)">'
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
