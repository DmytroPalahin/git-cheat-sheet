import datetime as dt
from pathlib import Path
import re

import pytest

from tools import build
from tools.build import build_date, build_site, main, project_version, version
from tools.languages import LANGUAGES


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
