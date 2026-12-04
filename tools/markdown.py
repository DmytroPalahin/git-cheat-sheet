"""Markdown to HTML for the PDFs and the website.

The Markdown files are written for GitHub, so the renderer reproduces what matters on GitHub: heading
anchors, alerts (``> [!TIP]``) and links between files. It adds what a printed cheat sheet needs: command
blocks become a two-column "command / description" table, chapters are numbered, and links to files that
are part of the same document become internal links.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import html
import re
from typing import TYPE_CHECKING, cast
from urllib.parse import urlsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token
from pygments import highlight as pygments_highlight
from pygments.formatters.html import HtmlFormatter
from pygments.lexer import RegexLexer, bygroups, inherit
from pygments.lexers import get_lexer_by_name
from pygments.lexers.shell import BashLexer
from pygments.lexers.special import TextLexer
from pygments.token import Comment, Name, Operator, String, Text
from pygments.util import ClassNotFound

from tools import REPO_URL, ROOT
from tools.slug import Slugger

if TYPE_CHECKING:
    from pathlib import Path

    from markdown_it.renderer import RendererHTML

CONTENT_MARKERS = re.compile(
    r"<!-- start:content -->\n(?P<content>.*?)<!-- end:content -->", re.DOTALL
)
TITLE = re.compile(r"^# (?P<title>.+)$", re.MULTILINE)
TAGLINE = re.compile(r"^\*\*(?P<tagline>[^*].*?)\*\*\s*$", re.MULTILINE)
CALLOUT = re.compile(r"^\[!(?P<kind>NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]$")
# A trailing comment: at least one space, "#", a space. "#42" inside a command is not a comment.
TRAILING_COMMENT = re.compile(r"^(?P<command>.*?\S)\s+#\s(?P<comment>.*)$")
FULL_LINE_COMMENT = re.compile(r"^\s*#(?:\s(?P<comment>.*))?$")
SHELL_LANGUAGES = {"bash", "sh", "shell", "zsh", "console"}
# the `## ` headings are the numbered chapters
CHAPTER_LEVEL = 2
CALLOUT_ICONS = {
    "note": "\u2139\ufe0f",
    "tip": "💡",
    "important": "❗",
    "warning": "⚠️",
    "caution": "🛑",
}


# --------------------------------------------------------------------------- syntax highlighting


class CommandLexer(BashLexer):
    """Bash, plus the conventions of the cheat sheet: <placeholders>, --options and the program name.

    Bash builtins are not highlighted: in `git config set` or `git help`, "set" and "help" are arguments.
    """

    name = "Cheat sheet commands"
    # plain class attributes, as in pygments: a ClassVar cannot override them
    aliases = ["cheatsheet-commands"]  # noqa: RUF012
    filenames = []  # noqa: RUF012
    tokens = {  # noqa: RUF012
        "root": [
            (r"<[A-Za-z][\w./:@-]*>(?:\.\.\.)?", Name.Variable.Magic),
            (r"(?<![\w./~^-])--?[A-Za-z][\w-]*", Name.Attribute),
            (r"^(?:git|gh|ssh-keygen|ssh|curl|cp|brew|pip)\b", Name.Function),
            (r"(?<=&& )(?:git|gh)\b", Name.Function),
            inherit,
        ],
    }

    def get_tokens_unprocessed(self, text, stack=("root",)):
        for index, token, value in super().get_tokens_unprocessed(text, stack):
            yield index, (Text if token in Name.Builtin else token), value


class GitPatternLexer(RegexLexer):
    """.gitignore and .gitattributes: comments, patterns, negations and attributes."""

    name = "Git patterns"
    # plain class attributes, as in pygments: a ClassVar cannot override them
    aliases = ["gitignore", "gitattributes"]  # noqa: RUF012
    filenames = []  # noqa: RUF012
    tokens = {  # noqa: RUF012
        "root": [
            (r"^\s*#.*?$", Comment.Single),
            (r"^!", Operator),
            (
                r"(\s+)([-!]?[A-Za-z][\w-]*)(=)(\S+)",
                bygroups(Text.Whitespace, Name.Attribute, Operator, String),
            ),
            (r"(\s+)([-!]?[A-Za-z][\w-]*)", bygroups(Text.Whitespace, Name.Attribute)),
            (r"\S+", Name.Tag),
            (r"\s+", Text.Whitespace),
        ],
    }


FORMATTER = HtmlFormatter(nowrap=True)


def _lexer(language: str):
    if language in SHELL_LANGUAGES:
        return CommandLexer()
    if language in {"gitignore", "gitattributes"}:
        return GitPatternLexer()
    if not language or language == "text":
        return TextLexer()
    try:
        return get_lexer_by_name(language)
    except ClassNotFound:
        return TextLexer()


def _highlight_inline(code: str, language: str) -> str:
    return pygments_highlight(code, _lexer(language), FORMATTER).rstrip("\n")


def split_commands(code: str) -> list[tuple[str, str]] | None:
    """Split a shell block into (command, description) rows, or None if it is not a commented listing."""
    rows: list[tuple[str, str]] = []
    commented = 0
    for line in code.rstrip("\n").split("\n"):
        if not line.strip():
            continue
        if full := FULL_LINE_COMMENT.match(line):
            rows.append(("", full["comment"] or ""))
            commented += 1
        elif trailing := TRAILING_COMMENT.match(line):
            rows.append((trailing["command"], trailing["comment"]))
            commented += 1
        else:
            rows.append((line.rstrip(), ""))
    if not rows or commented * 2 < len(rows):
        return None
    return rows


def highlight(code: str, language: str, _attrs: str) -> str:
    language = (language or "").strip().lower()
    if language in SHELL_LANGUAGES and (rows := split_commands(code)) is not None:
        body = []
        for command, description in rows:
            description_html = html.escape(description)
            if command:
                body.append(
                    f'<tr><td class="cmd"><code>{_highlight_inline(command, language)}</code></td>'
                    f'<td class="desc">{description_html}</td></tr>'
                )
            else:
                body.append(
                    f'<tr class="note"><td colspan="2">{description_html}</td></tr>'
                )
        return f'<table class="commands"><tbody>{"".join(body)}</tbody></table>'
    return (
        f'<pre class="code" data-lang="{html.escape(language or "text")}"><code>'
        f"{pygments_highlight(code, _lexer(language), FORMATTER)}</code></pre>"
    )


# --------------------------------------------------------------------------- documents


def read_source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_content(text: str, path: Path | None = None) -> str:
    match = CONTENT_MARKERS.search(text)
    if match is None:
        where = f" in {path}" if path else ""
        raise ValueError(
            f"missing <!-- start:content --> / <!-- end:content --> markers{where}"
        )
    return match["content"]


def extract_title(text: str) -> str:
    """The H1 of a file without its leading emoji."""
    match = TITLE.search(text)
    if match is None:
        raise ValueError("missing H1 title")
    return strip_leading_emoji(match["title"].strip())


def extract_tagline(text: str) -> str:
    match = TAGLINE.search(text)
    return match["tagline"].strip() if match else ""


def strip_leading_emoji(text: str) -> str:
    head, _, rest = text.partition(" ")
    return rest if rest and not any(char.isalnum() for char in head) else text


def _render_fence(_renderer, tokens: list[Token], index: int, _options, _env) -> str:
    token = tokens[index]
    language = token.info.strip().split(maxsplit=1)[0] if token.info.strip() else ""
    return highlight(token.content, language, "") + "\n"


def new_parser() -> MarkdownIt:
    parser = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])
    parser.add_render_rule("fence", _render_fence)
    parser.add_render_rule("table_open", lambda *_: '<div class="table-wrap"><table>\n')
    parser.add_render_rule("table_close", lambda *_: "</table></div>\n")
    return parser


@dataclass
class Heading:
    level: int
    anchor: str
    html: str
    number: str = ""


@dataclass
class Part:
    source: Path
    tokens: list[Token]
    number_prefix: str
    title: str | None
    anchor: str = ""
    local_anchors: dict[str, str] = field(default_factory=dict)


class Document:
    """Several Markdown files rendered as one HTML document with unique anchors and a table of contents."""

    def __init__(self, labels: dict[str, str]) -> None:
        self.labels = labels
        self.parser = new_parser()
        self.slugger = Slugger()
        self.parts: list[Part] = []
        self.headings: list[Heading] = []

    def add(
        self, source: Path, *, number_prefix: str = "", title: str | None = None
    ) -> None:
        content = extract_content(read_source(source), source)
        tokens = self.parser.parse(content, {})
        self.parts.append(Part(source.resolve(), tokens, number_prefix, title))

    # ---- pass 1: anchors

    def _assign_anchors(self) -> None:
        for part in self.parts:
            if part.title:
                part.anchor = self.slugger.slug(part.title)
                self.headings.append(Heading(1, part.anchor, html.escape(part.title)))
            local = Slugger()
            chapter = 0
            for index, token in enumerate(part.tokens):
                if token.type != "heading_open":
                    continue
                inline = part.tokens[index + 1]
                text = "".join(
                    child.content
                    for child in inline.children or []
                    if child.type in {"text", "code_inline"}
                )
                anchor = self.slugger.slug(text)
                part.local_anchors[local.slug(text)] = anchor
                token.attrSet("id", anchor)
                level = int(token.tag[1])
                number = ""
                if level == CHAPTER_LEVEL:
                    chapter += 1
                    number = (
                        f"{part.number_prefix}{chapter}"
                        if part.number_prefix
                        else f"{chapter:02d}"
                    )
                    token.attrSet("data-num", number)
                if not part.anchor:
                    part.anchor = anchor
                renderer = cast("RendererHTML", self.parser.renderer)
                rendered = renderer.renderInline(
                    inline.children or [], self.parser.options, {}
                )
                self.headings.append(Heading(level, anchor, rendered, number))

    # ---- pass 2: links and callouts

    def _resolve_link(self, part: Part, href: str) -> str:
        parsed = urlsplit(href)
        if parsed.scheme or href.startswith("//"):
            return href
        if not parsed.path:
            return f"#{part.local_anchors.get(parsed.fragment, parsed.fragment)}"
        target = (part.source.parent / parsed.path).resolve()
        for other in self.parts:
            if other.source == target:
                if parsed.fragment:
                    return (
                        f"#{other.local_anchors.get(parsed.fragment, parsed.fragment)}"
                    )
                return f"#{other.anchor}"
        try:
            relative = target.relative_to(ROOT).as_posix()
        except ValueError:
            return href
        fragment = f"#{parsed.fragment}" if parsed.fragment else ""
        return f"{REPO_URL}/blob/main/{relative}{fragment}"

    def _rewrite(self, part: Part) -> None:
        tokens = part.tokens
        result: list[Token] = []
        index = 0
        while index < len(tokens):
            token = tokens[index]
            if token.type == "inline":
                for child in token.children or []:
                    if child.type == "link_open":
                        href = child.attrGet("href")
                        if isinstance(href, str):
                            child.attrSet("href", self._resolve_link(part, href))
            if token.type == "blockquote_open" and (
                kind := self._callout_kind(tokens, index)
            ):
                inline = tokens[index + 2]
                children = (inline.children or [])[1:]
                if children and children[0].type == "softbreak":
                    children = children[1:]
                inline.children = children
                token.attrSet("class", f"callout callout-{kind}")
                result.append(token)
                title = Token("html_block", "", 0, block=True)
                label = html.escape(self.labels.get(kind, kind.title()))
                title.content = f'<p class="callout-title"><span class="callout-icon">{CALLOUT_ICONS[kind]}</span>{label}</p>\n'
                result.append(title)
                index += 1
                continue
            result.append(token)
            index += 1
        part.tokens = result

    @staticmethod
    def _callout_kind(tokens: list[Token], index: int) -> str | None:
        """The kind of the GitHub alert (note, tip...) that opens at tokens[index], or None."""
        if index + 2 >= len(tokens) or tokens[index + 1].type != "paragraph_open":
            return None
        children = tokens[index + 2].children or []
        if not children or children[0].type != "text":
            return None
        match = CALLOUT.match(children[0].content)
        return match["kind"].lower() if match else None

    # ---- render

    def render(self) -> str:
        self._assign_anchors()
        chunks = []
        for part in self.parts:
            self._rewrite(part)
            if part.title:
                chunks.append(
                    f'<section class="part"><h1 class="part-title" id="{part.anchor}">'
                    f'<span class="part-label">{html.escape(self.labels["appendix"])}</span>'
                    f"{html.escape(part.title)}</h1>"
                )
            else:
                chunks.append('<section class="part">')
            chunks.append(
                self.parser.renderer.render(part.tokens, self.parser.options, {})
            )
            chunks.append("</section>")
        return "\n".join(chunks)

    def toc(self) -> list[Heading]:
        return [heading for heading in self.headings if heading.level <= CHAPTER_LEVEL]
