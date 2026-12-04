import pytest
from tools.commit_msg import validate


@pytest.mark.parametrize(
    argnames="message",
    argvalues=[
        "✨ feat(pdf): add a cover page",
        "fix: correct the tag rename example",
        "📝 docs(ru): translate the guide",
        "✨💥 feat(site)!: move the website",
        "♻️ refactor(tools): split the renderer",
        "👷 ci(deps): bump actions/checkout from 6 to 7",
        ":sparkles: feat: shortcode emoji",
        "chore(release): 1.0.0\n\nBody text.",
        "Merge branch 'main' into feat/x",
        'Revert "feat: something"',
        "fixup! fix: something",
        "fix: subject\n\n# Please enter the commit message\n# ------------------------ >8 ------------------------\ndiff --git a b",
    ],
)
def test_valid_messages(message: str) -> None:
    assert validate(message=message) is None


@pytest.mark.parametrize(
    argnames=("message", "reason"),
    argvalues=[
        ("small fix", "Conventional Commits"),
        ("feature: add something", "Conventional Commits"),
        ("feat:missing space", "Conventional Commits"),
        ("WIP feat: something", "Conventional Commits"),
        ("feat: " + "x" * 120, "characters"),
        ("feat: subject\nbody right after", "second line"),
        ("", "empty"),
    ],
)
def test_invalid_messages(message: str, reason: str) -> None:
    error: str | None = validate(message=message)
    assert error is not None
    assert reason in error
