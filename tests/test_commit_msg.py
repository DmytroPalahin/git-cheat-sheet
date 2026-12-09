from pathlib import Path

import pytest

from tools.commit_msg import MAX_HEADER, main, validate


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
        "Merge pull request #26 from DmytroPalahin/docs/manual",
        "Merge 67c0e36 into 2c1de86",
        "\n\nfix: a subject after empty lines",
        "feat: " + "x" * (MAX_HEADER - len("feat: ")),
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
        ("feat: " + "x" * (MAX_HEADER + 1 - len("feat: ")), "100 at most"),
        ("Привет мир feat: a word is not an emoji", "Conventional Commits"),
        ("Merge the two tables of the guide", "Conventional Commits"),
        ("\n# only a comment\n", "empty"),
        ("feat: subject\nbody right after", "second line"),
        ("", "empty"),
    ],
)
def test_invalid_messages(message: str, reason: str) -> None:
    error: str | None = validate(message=message)
    assert error is not None
    assert reason in error


def test_the_hook_exits_with_0_1_or_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    message: Path = tmp_path / "COMMIT_EDITMSG"
    message.write_text(
        data="🐛 fix(en): correct the tag rename example\n", encoding="utf-8"
    )
    assert main(argv=[str(object=message)]) == 0
    assert capsys.readouterr().err == ""
    message.write_text(data="small fix\n", encoding="utf-8")
    assert main(argv=[str(object=message)]) == 1
    assert capsys.readouterr().err.startswith("✗ 'small fix' does not follow")
    assert main(argv=[]) == 2
    assert capsys.readouterr().err.startswith("usage:")
