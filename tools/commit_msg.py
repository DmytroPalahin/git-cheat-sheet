"""commit-msg hook: Conventional Commits, optionally preceded by one emoji.

    ✨ feat(pdf): add a cover page
    fix: correct the tag rename example
    ✨💥 feat(site)!: move the website to a new address

Merge, revert, fixup!, squash! and amend! messages written by Git itself are accepted.
An emoji is made of symbols: a word in another alphabet is not one.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

TYPES = (
    "feat",
    "fix",
    "perf",
    "refactor",
    "docs",
    "test",
    "style",
    "ci",
    "build",
    "chore",
    "revert",
)
HEADER: re.Pattern[str] = re.compile(
    pattern=r"^(?:(?:(?:(?!\w)[^\x00-\x7F])+|:[a-z0-9_+-]+:) )*"
    rf"(?P<type>{'|'.join(TYPES)})"
    r"(?:\((?P<scope>[\w./-]+)\))?(?P<breaking>!)?: (?P<subject>\S.*)$"
)
GENERATED: re.Pattern[str] = re.compile(
    pattern=r"^(?:Merge (?:branch|branches|commit|pull request|remote-tracking branch|tag) "
    r"|Merge [0-9a-f]{7,40} into |Revert \"|(?:fixup|squash|amend)! )"
)
MAX_HEADER = 100


def validate(message: str) -> str | None:
    """Return an error message, or None if the commit message is valid."""
    lines: list[str] = [
        line for line in message.splitlines() if not line.startswith("#")
    ]
    while (
        lines and not lines[0].strip()
    ):  # git drops the empty lines before the subject
        del lines[0]
    header: str = lines[0].strip() if lines else ""
    if not header:
        return "the commit message is empty"
    if GENERATED.match(string=header):
        return None
    if len(header) > MAX_HEADER:
        return f"the first line has {len(header)} characters; {MAX_HEADER} at most"
    if not HEADER.match(string=header):
        return (
            f"'{header}' does not follow Conventional Commits.\n"
            f"Expected: [emoji ]<type>[(scope)][!]: <subject>, with type in {', '.join(TYPES)}\n"
            "Example:  ✨ feat(pdf): add a cover page"
        )
    if len(lines) > 1 and lines[1].strip():
        return "leave the second line empty between the subject and the body"
    return None


def main(argv: list[str] | None = None) -> int:
    args: list[str] = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print(
            "usage: python -m tools.commit_msg <commit-message-file>", file=sys.stderr
        )
        return 2
    error: str | None = validate(message=Path(args[0]).read_text(encoding="utf-8"))
    if error:
        print(f"✗ {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
