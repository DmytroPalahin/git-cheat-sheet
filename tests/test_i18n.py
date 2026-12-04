from typing import LiteralString

from tools.i18n import check, normalize_code, skeleton

SOURCE = """## 🔧 Setup

```bash
git config --global user.name "Your Name"   # name in your commits
```

| Command | Effect |
| --- | --- |
| `git status` | show changes |

> [!TIP]
> A tip.

- one
- two
"""


def test_comments_and_placeholders_in_prose_may_change() -> None:
    translated: LiteralString = SOURCE.replace("Setup", "Configuration").replace(
        "name in your commits", "nom dans vos commits"
    )
    translated: LiteralString = translated.replace("show changes", "afficher").replace(
        "A tip.", "Une astuce."
    )
    assert [(item.kind, item.value) for item in skeleton(content=SOURCE)] == [
        (item.kind, item.value) for item in skeleton(content=translated)
    ]


def test_a_changed_command_is_detected() -> None:
    translated: LiteralString = SOURCE.replace("--global", "--local")
    assert skeleton(content=SOURCE) != skeleton(content=translated)


def test_a_missing_list_item_is_detected() -> None:
    assert [i.value for i in skeleton(content=SOURCE)] != [
        i.value for i in skeleton(content=SOURCE.replace("- two\n", ""))
    ]


def test_text_blocks_compare_by_line_count() -> None:
    assert normalize_code(code="a\nb\n", language="text") == normalize_code(
        code="x\ny\n", language="text"
    )
    assert normalize_code(code="a\nb\n", language="text") != normalize_code(
        code="a\n", language="text"
    )


def test_the_repository_translations_are_in_sync() -> None:
    assert check() == []
