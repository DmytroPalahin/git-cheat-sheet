from pathlib import Path
from typing import LiteralString

import pytest

from tools import i18n
from tools.i18n import PARSER, check, compare, main, normalize_code, skeleton
from tools.languages import LANGUAGES, Language

SOURCE = """## 🔧 Setup

```bash
git config --global user.name "Your Name"   # name in your commits
```

| Command | Effect |
| --- | --- |
| `git status` | show changes |

> [!TIP]
> A tip: `git status -sb` is shorter.

Run `git add -p`, then `git commit`.

- one
- two, with `git diff`
"""


def test_comments_and_placeholders_in_prose_may_change() -> None:
    translated: LiteralString = SOURCE.replace("Setup", "Configuration").replace(
        "name in your commits", "nom dans vos commits"
    )
    translated: LiteralString = translated.replace("show changes", "afficher").replace(
        "A tip: `git status -sb` is shorter.",
        "Astuce : `git status -sb` est plus court.",
    )
    assert [(item.kind, item.value) for item in skeleton(content=SOURCE)] == [
        (item.kind, item.value) for item in skeleton(content=translated)
    ]


def test_a_changed_command_is_detected() -> None:
    translated: LiteralString = SOURCE.replace("--global", "--local")
    assert skeleton(content=SOURCE) != skeleton(content=translated)


def test_a_missing_list_item_is_detected() -> None:
    shorter: LiteralString = SOURCE.replace("- two, with `git diff`\n", "")
    assert shorter != SOURCE
    assert "bullet x2" in [item.value for item in skeleton(content=SOURCE)]
    assert "bullet x1" in [item.value for item in skeleton(content=shorter)]


def test_text_blocks_compare_by_line_count() -> None:
    assert normalize_code(code="a\nb\n", language="text") == normalize_code(
        code="x\ny\n", language="text"
    )
    assert normalize_code(code="a\nb\n", language="text") != normalize_code(
        code="a\n", language="text"
    )


# the widest diagram that the PDFs of a release print on one line (the French one, v1.1.1);
# a longer line wraps, and the arrows of a diagram no longer stand under each other
DIAGRAM_COLUMNS = 103


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_diagram_fits_the_width_of_a_page(language: Language) -> None:
    """Text blocks are compared by their number of lines: nothing else sees their width."""
    too_wide: list[str] = [
        f"{path.name}: {len(line)} columns: {line}"
        for path in language.sources
        for token in PARSER.parse(src=path.read_text(encoding="utf-8"))
        if token.type == "fence" and token.info.strip() == "text"
        for line in token.content.splitlines()
        if len(line) > DIAGRAM_COLUMNS
    ]
    assert not too_wide, "\n".join(too_wide)


def test_the_repository_translations_are_in_sync() -> None:
    assert check() == []


@pytest.mark.parametrize(
    argnames=("original", "translated"),
    argvalues=[
        ("Run `git add -p`, then `git commit`.", "Lancez `git add -p`, puis validez."),
        (
            "A tip: `git status -sb` is shorter.",
            "Une astuce : `git status` est plus court.",
        ),
        ("- two, with `git diff`", "- deux, avec git diff"),
    ],
    ids=["paragraph", "callout", "list"],
)
def test_a_command_lost_in_the_prose_is_detected(
    original: str, translated: str
) -> None:
    assert original in SOURCE
    assert [(item.kind, item.value) for item in skeleton(content=SOURCE)] != [
        (item.kind, item.value)
        for item in skeleton(content=SOURCE.replace(original, translated))
    ]


def test_a_sentence_may_reorder_its_commands() -> None:
    reordered: LiteralString = SOURCE.replace(
        "Run `git add -p`, then `git commit`.", "`git commit` vient après `git add -p`."
    )
    assert [(item.kind, item.value) for item in skeleton(content=SOURCE)] == [
        (item.kind, item.value) for item in skeleton(content=reordered)
    ]


LINK = "\nSee https://git-scm.com/docs for more.\n"


def page(content: str) -> str:
    return f"# Title\n\n<!-- start:content -->\n{content}<!-- end:content -->\n"


@pytest.fixture
def pair(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """A source and its translation, in a folder taken for the root of the repository."""
    monkeypatch.setattr(target=i18n, name="ROOT", value=tmp_path)
    source: Path = tmp_path / "README.md"
    translation: Path = tmp_path / "README.fr.md"
    source.write_text(data=page(content=SOURCE + LINK), encoding="utf-8")
    translation.write_text(data=page(content=SOURCE + LINK), encoding="utf-8")
    return source, translation


def test_two_equal_files_have_no_problem(pair: tuple[Path, Path]) -> None:
    source, translation = pair
    assert compare(source=source, translation=translation) == []


def test_the_first_block_that_differs_is_named_with_its_line(
    pair: tuple[Path, Path],
) -> None:
    source, translation = pair
    translation.write_text(
        data=page(content=SOURCE.replace("--global", "--local") + LINK),
        encoding="utf-8",
    )
    found: list[str] = compare(source=source, translation=translation)
    assert len(found) == 1
    assert found[0].startswith("README.fr.md: block 2 differs\n    expected code[bash]")
    assert "(line 3, under '🔧 Setup')" in found[0]


def test_a_missing_block_and_a_missing_link_are_reported(
    pair: tuple[Path, Path],
) -> None:
    source, translation = pair
    translation.write_text(
        data=page(content=SOURCE.replace("- one\n- two, with `git diff`\n", "")),
        encoding="utf-8",
    )
    found: list[str] = compare(source=source, translation=translation)
    assert "README.fr.md: 5 blocks, expected 6 as in README.md" in found
    assert (
        "README.fr.md: links missing compared to the source: ['https://git-scm.com/docs']"
        in found
    )


def test_a_link_of_the_translation_alone_is_reported(pair: tuple[Path, Path]) -> None:
    source, translation = pair
    translation.write_text(
        data=page(content=SOURCE + LINK + "\nhttps://example.com/fr\n"),
        encoding="utf-8",
    )
    assert compare(source=source, translation=translation) == [
        "README.fr.md: links not in the source: ['https://example.com/fr']"
    ]


def test_a_missing_file_and_missing_markers_are_reported(
    pair: tuple[Path, Path],
) -> None:
    source, translation = pair
    translation.write_text(data=SOURCE, encoding="utf-8")
    assert (
        "missing <!-- start:content -->"
        in compare(source=source, translation=translation)[0]
    )
    translation.unlink()
    assert compare(source=source, translation=translation) == [
        "README.fr.md: missing file"
    ]


def test_the_command_exits_with_1_and_counts_the_problems(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main() == 0
    assert capsys.readouterr().out.startswith("✓")
    monkeypatch.setattr(target=i18n, name="check", value=lambda: ["README.fr.md: x"])
    assert main() == 1
    assert capsys.readouterr().err.endswith("✗ 1 translation problem(s)\n")
