"""Check that every translation has the same structure and the same commands as the English source.

    python -m tools.i18n

Compared, in order: headings (level and leading emoji), fenced code blocks (commands without their
comments; text blocks by line count), tables (shape and inline code), callouts, lists (item counts) and
external links. Only prose and comments may differ between languages.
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

URL = re.compile(r"https?://[^\s)<>\"']+")
PARSER = MarkdownIt("commonmark").enable("table")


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
    kept = []
    for line in code.rstrip("\n").split("\n"):
        if FULL_LINE_COMMENT.match(line):
            continue
        trailing = TRAILING_COMMENT.match(line)
        kept.append((trailing["command"] if trailing else line).rstrip())
    return "\n".join(kept)


def leading_symbol(text: str) -> str:
    head = text.split(" ", 1)[0]
    return head if head and not any(char.isalnum() for char in head) else ""


def inline_code(tokens: list[Token]) -> list[str]:
    return [
        child.content
        for token in tokens
        for child in token.children or []
        if child.type == "code_inline"
    ]


def skeleton(content: str) -> list[Item]:
    tokens = PARSER.parse(content)
    items: list[Item] = []
    context = "(start)"
    index = 0
    while index < len(tokens):
        token = tokens[index]
        line = (token.map[0] + 1) if token.map else 0
        if token.type == "heading_open":
            text = tokens[index + 1].content
            context = text
            items.append(
                Item(
                    "heading",
                    f"h{token.tag[1]} {leading_symbol(text)}".rstrip(),
                    line,
                    context,
                )
            )
        elif token.type == "fence":
            language = token.info.strip().split(" ", 1)[0] if token.info.strip() else ""
            items.append(
                Item(
                    f"code[{language}]",
                    normalize_code(token.content, language),
                    line,
                    context,
                )
            )
        elif token.type == "table_open":
            end = next(
                i for i in range(index, len(tokens)) if tokens[i].type == "table_close"
            )
            table = tokens[index:end]
            rows = sum(1 for t in table if t.type == "tr_open")
            columns = sum(1 for t in table if t.type == "th_open")
            code = " | ".join(inline_code([t for t in table if t.type == "inline"]))
            items.append(Item("table", f"{rows}x{columns} {code}", line, context))
            index = end
        elif token.type == "blockquote_open":
            inline = tokens[index + 2] if index + 2 < len(tokens) else None
            first = inline.children[0].content if inline and inline.children else ""
            kind = match["kind"] if (match := CALLOUT.match(first)) else "quote"
            items.append(Item("callout", kind, line, context))
        elif (
            token.type in {"bullet_list_open", "ordered_list_open"} and token.level == 0
        ):
            depth, count, cursor = 0, 0, index
            while True:
                current = tokens[cursor]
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
                Item("list", f"{token.type.split('_')[0]} x{count}", line, context)
            )
        index += 1
    return items


def external_links(text: str) -> Counter[str]:
    return Counter(URL.findall(text))


def compare(source: Path, translation: Path) -> list[str]:
    if not translation.is_file():
        return [f"{translation.relative_to(ROOT)}: missing file"]
    source_text, translation_text = read_source(source), read_source(translation)
    name = translation.relative_to(ROOT)
    try:
        expected = skeleton(extract_content(source_text, source))
        actual = skeleton(extract_content(translation_text, translation))
    except ValueError as error:
        return [f"{name}: {error}"]
    problems = []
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
    missing = external_links(source_text) - external_links(translation_text)
    extra = external_links(translation_text) - external_links(source_text)
    if missing:
        problems.append(
            f"{name}: links missing compared to the source: {sorted(missing)}"
        )
    if extra:
        problems.append(f"{name}: links not in the source: {sorted(extra)}")
    return problems


def check(translations: tuple[Language, ...] = TRANSLATIONS) -> list[str]:
    problems = []
    for language in translations:
        for source, translation in zip(SOURCE.sources, language.sources, strict=True):
            problems.extend(compare(source, translation))
    return problems


def main() -> int:
    problems = check()
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"\n✗ {len(problems)} translation problem(s)", file=sys.stderr)
        return 1
    files = sum(len(language.sources) for language in TRANSLATIONS)
    print(f"✓ {files} translated files match the English structure")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
