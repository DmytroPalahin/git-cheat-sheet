import pytest

from tools.slug import Slugger, slugify


@pytest.mark.parametrize(
    argnames=("heading", "anchor"),
    argvalues=[
        ("🧠 Core concepts", "-core-concepts"),
        ("🔧 Setup & configuration", "-setup--configuration"),
        ("🔀 Merge, rebase & cherry-pick", "-merge-rebase--cherry-pick"),
        ("🙈 .gitignore & .gitattributes", "-gitignore--gitattributes"),
        ("⏪ Undo & recover", "-undo--recover"),
        ("📋 Aide-mémoire Git", "-aide-mémoire-git"),
        ("🔀 Слияние, rebase и cherry-pick", "-слияние-rebase-и-cherry-pick"),
        ("git_config and Git 2.56", "git_config-and-git-256"),
    ],
)
def test_slugify_matches_github(heading: str, anchor: str) -> None:
    assert slugify(text=heading) == anchor


def test_duplicates_get_a_suffix_like_on_github() -> None:
    slugger = Slugger()
    assert [slugger.slug(text="Usage") for _ in range(3)] == [
        "usage",
        "usage-1",
        "usage-2",
    ]


def test_a_suffixed_name_that_exists_is_skipped() -> None:
    slugger = Slugger()
    assert slugger.slug(text="a-1") == "a-1"
    assert slugger.slug(text="a") == "a"
    assert slugger.slug(text="a") == "a-2"
