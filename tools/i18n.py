"""Check that every translation has the same structure and the same commands as the English source.

    python -m tools.i18n

Compared, in order: headings (level and leading emoji), fenced code blocks (commands without their
comments; text blocks by line count), tables (shape and inline code), callouts, lists (item counts), the
inline code of the prose of each section (paragraphs, lists and callouts, in any order) and external
links. Only prose and comments may differ between languages.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re
import sys
from typing import TYPE_CHECKING

from markdown_it import MarkdownIt

from tools import ROOT
from tools.languages import SOURCE, TRANSLATIONS, Language
from tools.markdown import (
    CALLOUT,
    FULL_LINE_COMMENT,
    TRAILING_COMMENT,
    extract_content,
    read_source,
)

if TYPE_CHECKING:
    from pathlib import Path

    from markdown_it.token import Token

URL: re.Pattern[str] = re.compile(pattern=r"https?://[^\s)<>\"']+")
PARSER: MarkdownIt = MarkdownIt(config="commonmark").enable(names="table")


@dataclass(frozen=True)
class Item:
    kind: str
    value: str
    line: int
    context: str

    def describe(self) -> str:
        return f"{self.kind} {self.value!r} (line {self.line}, under {self.context!r})"


def normalize_code(code: str, language: str) -> str:
    """The parts of a code block that must not be translated."""
    if language == "text":
        return f"{len(code.rstrip().splitlines())} lines"
    kept: list[str] = []
    for line in code.rstrip("\n").split(sep="\n"):
        if FULL_LINE_COMMENT.match(string=line):
            continue
        trailing: re.Match[str] | None = TRAILING_COMMENT.match(string=line)
        kept.append((trailing["command"] if trailing else line).rstrip())
    return "\n".join(kept)


def leading_symbol(text: str) -> str:
    head: str = text.split(sep=" ", maxsplit=1)[0]
    return head if head and not any(char.isalnum() for char in head) else ""


def inline_code(tokens: list[Token]) -> list[str]:
    return [
        child.content
        for token in tokens
        for child in token.children or []
        if child.type == "code_inline"
    ]


def skeleton(content: str) -> list[Item]:
    tokens: list[Token] = PARSER.parse(src=content)
    items: list[Item] = []
    context = "(start)"
    section_line = 0
    prose_code: list[str] = []

    def close_section() -> None:
        """One item for the inline code of the prose of a section: a sentence may reorder it."""
        if prose_code:
            items.append(
                Item(
                    kind="inline code",
                    value=" | ".join(sorted(prose_code)),
                    line=section_line,
                    context=context,
                )
            )
            prose_code.clear()

    index = 0
    while index < len(tokens):
        token: Token = tokens[index]
        line: int = (token.map[0] + 1) if token.map else 0
        if token.type == "inline":  # the inline code of a table is part of its own item
            prose_code.extend(inline_code(tokens=[token]))
        elif token.type == "heading_open":
            close_section()
            text: str = tokens[index + 1].content
            context = text
            section_line = line
            items.append(
                Item(
                    kind="heading",
                    value=f"h{token.tag[1]} {leading_symbol(text=text)}".rstrip(),
                    line=line,
                    context=context,
                )
            )
        elif token.type == "fence":
            language: str = (
                token.info.strip().split(sep=" ", maxsplit=1)[0]
                if token.info.strip()
                else ""
            )
            items.append(
                Item(
                    kind=f"code[{language}]",
                    value=normalize_code(code=token.content, language=language),
                    line=line,
                    context=context,
                )
            )
        elif token.type == "table_open":
            end: int = next(
                i for i in range(index, len(tokens)) if tokens[i].type == "table_close"
            )
            table: list[Token] = tokens[index:end]
            rows: int = sum(1 for t in table if t.type == "tr_open")
            columns: int = sum(1 for t in table if t.type == "th_open")
            code: str = " | ".join(
                inline_code(tokens=[t for t in table if t.type == "inline"])
            )
            items.append(
                Item(
                    kind="table",
                    value=f"{rows}x{columns} {code}",
                    line=line,
                    context=context,
                )
            )
            index = end
        elif token.type == "blockquote_open":
            inline: Token | None = (
                tokens[index + 2] if index + 2 < len(tokens) else None
            )
            first: str = (
                inline.children[0].content if inline and inline.children else ""
            )
            kind: str = (
                match["kind"] if (match := CALLOUT.match(string=first)) else "quote"
            )
            items.append(Item(kind="callout", value=kind, line=line, context=context))
        elif (
            token.type in {"bullet_list_open", "ordered_list_open"} and token.level == 0
        ):
            depth, count, cursor = 0, 0, index
            while True:
                current: Token = tokens[cursor]
                if current.type in {"bullet_list_open", "ordered_list_open"}:
                    depth += 1
                elif current.type in {"bullet_list_close", "ordered_list_close"}:
                    depth -= 1
                    if depth == 0:
                        break
                elif current.type == "list_item_open" and depth == 1:
                    count += 1
                cursor += 1
            items.append(
                Item(
                    kind="list",
                    value=f"{token.type.split(sep='_')[0]} x{count}",
                    line=line,
                    context=context,
                )
            )
        index += 1
    close_section()
    return items


def external_links(text: str) -> Counter[str]:
    return Counter(URL.findall(string=text))


def compare(source: Path, translation: Path) -> list[str]:
    if not translation.is_file():
        return [f"{translation.relative_to(ROOT)}: missing file"]
    source_text: str = read_source(path=source)
    translation_text: str = read_source(path=translation)
    name: Path = translation.relative_to(ROOT)
    try:
        expected: list[Item] = skeleton(
            content=extract_content(text=source_text, path=source)
        )
        actual: list[Item] = skeleton(
            content=extract_content(text=translation_text, path=translation)
        )
    except ValueError as error:
        return [f"{name}: {error}"]
    problems: list[str] = []
    for position, (want, got) in enumerate(
        zip(expected, actual, strict=False), start=1
    ):
        if (want.kind, want.value) != (got.kind, got.value):
            problems.append(
                f"{name}: block {position} differs\n    expected {want.describe()}\n    found    {got.describe()}"
            )
            break  # later blocks are shifted; the first difference is the useful one
    if len(expected) != len(actual):
        problems.append(
            f"{name}: {len(actual)} blocks, expected {len(expected)} as in {source.relative_to(ROOT)}"
        )
    missing: Counter[str] = external_links(text=source_text) - external_links(
        text=translation_text
    )
    extra: Counter[str] = external_links(text=translation_text) - external_links(
        text=source_text
    )
    if missing:
        problems.append(
            f"{name}: links missing compared to the source: {sorted(missing)}"
        )
    if extra:
        problems.append(f"{name}: links not in the source: {sorted(extra)}")
    return problems


def check(translations: tuple[Language, ...] = TRANSLATIONS) -> list[str]:
    problems: list[str] = []
    for language in translations:
        for source, translation in zip(SOURCE.sources, language.sources, strict=True):
            problems.extend(compare(source=source, translation=translation))
    return problems


def main() -> int:
    problems: list[str] = check()
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"\n✗ {len(problems)} translation problem(s)", file=sys.stderr)
        return 1
    files: int = sum(len(language.sources) for language in TRANSLATIONS)
    print(f"✓ {files} translated files match the English structure")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
