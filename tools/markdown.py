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
from markdown_it.common.utils import escapeHtml
from markdown_it.token import Token
from pygments import format as pygments_format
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
    from collections.abc import Iterable, Iterator
    from pathlib import Path
    from urllib.parse import SplitResult

    from markdown_it.renderer import RendererHTML
    from markdown_it.utils import EnvType, OptionsDict
    from pygments.lexer import Lexer
    from pygments.token import _TokenType

CONTENT_MARKERS: re.Pattern[str] = re.compile(
    pattern=r"<!-- start:content -->\n(?P<content>.*?)<!-- end:content -->",
    flags=re.DOTALL,
)
TITLE: re.Pattern[str] = re.compile(pattern=r"^# (?P<title>.+)$", flags=re.MULTILINE)
TAGLINE: re.Pattern[str] = re.compile(
    pattern=r"^\*\*(?P<tagline>[^*].*?)\*\*\s*$", flags=re.MULTILINE
)
CALLOUT: re.Pattern[str] = re.compile(
    pattern=r"^\[!(?P<kind>NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]$"
)
# A trailing comment: at least one space, "#", a space. "#42" inside a command is not a comment.
TRAILING_COMMENT: re.Pattern[str] = re.compile(
    pattern=r"^(?P<command>.*?\S)\s+#\s(?P<comment>.*)$"
)
FULL_LINE_COMMENT: re.Pattern[str] = re.compile(pattern=r"^\s*#(?:\s(?P<comment>.*))?$")
SHELL_LANGUAGES = {"bash", "sh", "shell", "zsh", "console"}
# A word of code is what stands between two spaces. A browser may end a line inside one that has
# anything but letters and digits: after the hyphens of --no-edit, after the slash of origin/<branch>.
SPACES: re.Pattern[str] = re.compile(pattern=r"(\s+)")
CUT: re.Pattern[str] = re.compile(pattern=r"\W.|.\W")
# The theme keeps a marked word on one line. A line of a command holds 27 characters on a phone
# 320 px wide: a word longer than this, an address or a path, is marked as long, and the theme
# lets a line end inside it.
LONG_WORD = 24
WORD_OPEN = '<span class="word">'
LONG_OPEN = '<span class="word long">'
WORD_CLOSE = "</span>"
# Where a word starts and ends in the tokens given to Pygments, which writes the HTML: characters
# kept for private use, which no source has, replaced by their tags once the HTML is written.
MARKS: dict[str, str] = {
    WORD_OPEN: "\ue000",
    LONG_OPEN: "\ue001",
    WORD_CLOSE: "\ue002",
}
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

    def get_tokens_unprocessed(
        self, text: str, stack: tuple[str, ...] = ("root",)
    ) -> Iterator[tuple[int, _TokenType, str]]:
        for index, token, value in super().get_tokens_unprocessed(
            text=text, stack=stack
        ):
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


def word_open(word: str) -> str:
    """The tag that opens a word a browser could cut, or nothing: no line ends inside the others."""
    if CUT.search(string=word) is None:
        return ""
    return LONG_OPEN if len(word) > LONG_WORD else WORD_OPEN


def tag_words(text: str) -> str:
    """Escaped text, with a tag around each word a browser could cut."""
    pieces: list[str] = []
    for piece in SPACES.split(string=text):
        opening: str = word_open(word=piece)
        escaped: str = escapeHtml(raw=piece)
        pieces.append(f"{opening}{escaped}{WORD_CLOSE}" if opening else escaped)
    return "".join(pieces)


def mark_words(
    tokens: Iterable[tuple[_TokenType, str]],
) -> Iterator[tuple[_TokenType, str]]:
    """The tokens of a piece of code, with a mark around each word a browser could cut.

    A word is made of every token between two spaces: origin/<branch> is one word, of two tokens. A
    token with spaces, such as a quoted string, is as many words. A comment is prose, left as it is.
    """
    word: list[tuple[_TokenType, str]] = []

    def closed() -> list[tuple[_TokenType, str]]:
        whole: list[tuple[_TokenType, str]] = list(word)
        if opening := word_open(word="".join(value for _, value in word)):
            whole = [(Text, MARKS[opening]), *word, (Text, MARKS[WORD_CLOSE])]
        word.clear()
        return whole

    for token, value in tokens:
        if token in Comment:
            yield from closed()
            yield token, value
            continue
        for piece in SPACES.split(string=value):
            if piece.isspace():
                yield from closed()
                yield token, piece
            elif piece:
                word.append((token, piece))
    yield from closed()


def _lexer(language: str) -> Lexer:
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


def _highlight(code: str, language: str) -> str:
    """The HTML of Pygments for a piece of code, with a tag around each word a browser could cut."""
    if any(mark in code for mark in MARKS.values()):
        raise ValueError("the code has a character kept for the marks of its words")
    lexer: Lexer = _lexer(language=language)
    tokens: Iterable[tuple[_TokenType, str]] = lexer.get_tokens(text=code)
    # plain text is a diagram or an output: it keeps its lines, and no line ends inside a word
    if not isinstance(lexer, TextLexer):
        tokens = mark_words(tokens=tokens)
    written: str = pygments_format(tokens=tokens, formatter=FORMATTER)
    for tag, mark in MARKS.items():
        written = written.replace(mark, tag)
    return written


def _highlight_inline(code: str, language: str) -> str:
    return _highlight(code=code, language=language).rstrip("\n")


def split_commands(code: str) -> list[tuple[str, str]] | None:
    """Split a shell block into (command, description) rows, or None if it is not a commented listing."""
    rows: list[tuple[str, str]] = []
    commented = 0
    for line in code.rstrip("\n").split(sep="\n"):
        if not line.strip():
            continue
        if full := FULL_LINE_COMMENT.match(string=line):
            rows.append(("", full["comment"] or ""))
            commented += 1
        elif trailing := TRAILING_COMMENT.match(string=line):
            rows.append((trailing["command"], trailing["comment"]))
            commented += 1
        else:
            rows.append((line.rstrip(), ""))
    if not rows or commented * 2 < len(rows):
        return None
    return rows


def highlight(code: str, language: str, _attrs: str) -> str:
    language = (language or "").strip().lower()
    if language in SHELL_LANGUAGES and (rows := split_commands(code=code)) is not None:
        body: list[str] = []
        for command, description in rows:
            description_html: str = html.escape(s=description)
            if command:
                body.append(
                    f'<tr><td class="cmd"><code>{_highlight_inline(code=command, language=language)}</code></td>'
                    f'<td class="desc">{description_html}</td></tr>'
                )
            else:
                body.append(
                    f'<tr class="note"><td colspan="2">{description_html}</td></tr>'
                )
        return f'<table class="commands"><tbody>{"".join(body)}</tbody></table>'
    return (
        f'<pre class="code" data-lang="{html.escape(s=language or "text")}"><code>'
        f"{_highlight(code=code, language=language)}</code></pre>"
    )


# --------------------------------------------------------------------------- documents


def read_source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_content(text: str, path: Path | None = None) -> str:
    match: re.Match[str] | None = CONTENT_MARKERS.search(string=text)
    if match is None:
        where: str = f" in {path}" if path else ""
        raise ValueError(
            f"missing <!-- start:content --> / <!-- end:content --> markers{where}"
        )
    return match["content"]


def extract_title(text: str) -> str:
    """The H1 of a file without its leading emoji."""
    match: re.Match[str] | None = TITLE.search(string=text)
    if match is None:
        raise ValueError("missing H1 title")
    return strip_leading_emoji(text=match["title"].strip())


def extract_tagline(text: str) -> str:
    match: re.Match[str] | None = TAGLINE.search(string=text)
    return match["tagline"].strip() if match else ""


def strip_leading_emoji(text: str) -> str:
    head, _, rest = text.partition(" ")
    return rest if rest and not any(char.isalnum() for char in head) else text


def _render_fence(
    _renderer: RendererHTML,
    tokens: list[Token],
    index: int,
    _options: OptionsDict,
    _env: EnvType,
) -> str:
    token: Token = tokens[index]
    language: str = (
        token.info.strip().split(maxsplit=1)[0] if token.info.strip() else ""
    )
    return highlight(code=token.content, language=language, _attrs="") + "\n"


def _render_code_inline(
    renderer: RendererHTML,
    tokens: list[Token],
    index: int,
    _options: OptionsDict,
    _env: EnvType,
) -> str:
    """The code of a sentence, as markdown-it writes it, with the tags of its words."""
    token: Token = tokens[index]
    return f"<code{renderer.renderAttrs(token=token)}>{tag_words(text=token.content)}</code>"


def new_parser() -> MarkdownIt:
    parser: MarkdownIt = MarkdownIt(
        config="commonmark", options_update={"html": True}
    ).enable(names=["table", "strikethrough"])
    parser.add_render_rule(name="fence", function=_render_fence)
    parser.add_render_rule(name="code_inline", function=_render_code_inline)
    parser.add_render_rule(
        name="table_open", function=lambda *_: '<div class="table-wrap"><table>\n'
    )
    parser.add_render_rule(name="table_close", function=lambda *_: "</table></div>\n")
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


@dataclass
class Chapter:
    """What a page of its own holds: a chapter, or a whole part that has a title."""

    heading: Heading
    html: str
    # every anchor of the text, the one of the heading first
    anchors: tuple[str, ...]
    # the chapters of a part that is one page
    sections: tuple[Heading, ...] = ()


def raised(token: Token) -> Token:
    """A heading one level up, any other token as it is."""
    if token.type not in {"heading_open", "heading_close"}:
        return token
    return token.copy(tag=f"h{int(token.tag[1]) - 1}")


class Document:
    """Several Markdown files rendered as one HTML document with unique anchors and a table of contents.

    The same files are also cut into chapters, each the text of a page of its own.
    """

    def __init__(self, labels: dict[str, str]) -> None:
        self.labels = labels
        self.parser: MarkdownIt = new_parser()
        self.slugger = Slugger()
        self.parts: list[Part] = []
        self.headings: list[Heading] = []
        self._prepared = False

    def add(
        self, source: Path, *, number_prefix: str = "", title: str | None = None
    ) -> None:
        content: str = extract_content(text=read_source(path=source), path=source)
        tokens: list[Token] = self.parser.parse(src=content, env={})
        self.parts.append(
            Part(
                source=source.resolve(),
                tokens=tokens,
                number_prefix=number_prefix,
                title=title,
            )
        )

    # ---- pass 1: anchors

    def _assign_anchors(self) -> None:
        for part in self.parts:
            if part.title:
                part.anchor = self.slugger.slug(text=part.title)
                self.headings.append(
                    Heading(level=1, anchor=part.anchor, html=html.escape(s=part.title))
                )
            local = Slugger()
            chapter = 0
            for index, token in enumerate(part.tokens):
                if token.type != "heading_open":
                    continue
                inline: Token = part.tokens[index + 1]
                text: str = "".join(
                    child.content
                    for child in inline.children or []
                    if child.type in {"text", "code_inline"}
                )
                anchor: str = self.slugger.slug(text=text)
                part.local_anchors[local.slug(text=text)] = anchor
                token.attrSet(name="id", value=anchor)
                level: int = int(token.tag[1])
                number = ""
                if level == CHAPTER_LEVEL:
                    chapter += 1
                    number = (
                        f"{part.number_prefix}{chapter}"
                        if part.number_prefix
                        else f"{chapter:02d}"
                    )
                    token.attrSet(name="data-num", value=number)
                if not part.anchor:
                    part.anchor = anchor
                renderer: RendererHTML = cast(
                    typ="RendererHTML", val=self.parser.renderer
                )
                rendered: str = renderer.renderInline(
                    tokens=inline.children or [], options=self.parser.options, env={}
                )
                self.headings.append(
                    Heading(level=level, anchor=anchor, html=rendered, number=number)
                )

    # ---- pass 2: links and callouts

    def _resolve_link(self, part: Part, href: str) -> str:
        parsed: SplitResult = urlsplit(url=href)
        if parsed.scheme or href.startswith("//"):
            return href
        if not parsed.path:
            return f"#{part.local_anchors.get(parsed.fragment, parsed.fragment)}"
        target: Path = (part.source.parent / parsed.path).resolve()
        for other in self.parts:
            if other.source == target:
                if parsed.fragment:
                    return (
                        f"#{other.local_anchors.get(parsed.fragment, parsed.fragment)}"
                    )
                return f"#{other.anchor}"
        try:
            relative: str = target.relative_to(ROOT).as_posix()
        except ValueError:
            return href
        fragment: str = f"#{parsed.fragment}" if parsed.fragment else ""
        return f"{REPO_URL}/blob/main/{relative}{fragment}"

    def _rewrite(self, part: Part) -> None:
        tokens: list[Token] = part.tokens
        result: list[Token] = []
        index = 0
        while index < len(tokens):
            token: Token = tokens[index]
            if token.type == "inline":
                for child in token.children or []:
                    if child.type == "link_open":
                        href: str | int | float | None = child.attrGet(name="href")
                        if isinstance(href, str):
                            child.attrSet(
                                name="href",
                                value=self._resolve_link(part=part, href=href),
                            )
            if token.type == "blockquote_open" and (
                kind := self._callout_kind(tokens=tokens, index=index)
            ):
                inline: Token = tokens[index + 2]
                children: list[Token] = (inline.children or [])[1:]
                if children and children[0].type == "softbreak":
                    children = children[1:]
                inline.children = children
                token.attrSet(name="class", value=f"callout callout-{kind}")
                result.append(token)
                title = Token(type="html_block", tag="", nesting=0, block=True)
                label: str = html.escape(s=self.labels.get(kind, kind.title()))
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
        children: list[Token] = tokens[index + 2].children or []
        if not children or children[0].type != "text":
            return None
        match: re.Match[str] | None = CALLOUT.match(string=children[0].content)
        return match["kind"].lower() if match else None

    # ---- render

    def _prepare(self) -> None:
        """Both passes, once: a document is rendered whole, cut into chapters, or both."""
        if self._prepared:
            return
        self._assign_anchors()
        for part in self.parts:
            self._rewrite(part=part)
        self._prepared = True

    def _written(self, tokens: list[Token]) -> str:
        return self.parser.renderer.render(
            tokens=tokens, options=self.parser.options, env={}
        )

    def _title(self, part: Part) -> str:
        """The heading of a part that has a title: the appendix, under its label."""
        return (
            f'<h1 class="part-title" id="{part.anchor}">'
            f'<span class="part-label">{html.escape(s=self.labels["appendix"])}</span>'
            f"{html.escape(s=part.title or '')}</h1>"
        )

    def render(self) -> str:
        self._prepare()
        chunks: list[str] = []
        for part in self.parts:
            title: str = self._title(part=part) if part.title else ""
            chunks.append(f'<section class="part">{title}')
            chunks.append(self._written(tokens=part.tokens))
            chunks.append("</section>")
        return "\n".join(chunks)

    def toc(self) -> list[Heading]:
        self._prepare()
        return [heading for heading in self.headings if heading.level <= CHAPTER_LEVEL]

    def anchors(self) -> list[str]:
        """The anchor of every heading, in the order of the document."""
        self._prepare()
        return [heading.anchor for heading in self.headings]

    def chapters(self) -> list[Chapter]:
        """The document cut into pages: each chapter of a part, and a part with a title as a whole.

        A page has one first heading. A chapter is the one of its page, so each of its headings moves
        up by one level; a part with a title already has it.
        """
        self._prepare()
        named: dict[str, Heading] = {
            heading.anchor: heading for heading in self.headings
        }
        chapters: list[Chapter] = []
        for part in self.parts:
            anchors: list[str] = [
                str(token.attrGet(name="id"))
                for token in part.tokens
                if token.type == "heading_open"
            ]
            starts: list[int] = [
                index
                for index, token in enumerate(part.tokens)
                if token.type == "heading_open" and token.tag == f"h{CHAPTER_LEVEL}"
            ]
            if part.title:
                chapters.append(
                    Chapter(
                        heading=named[part.anchor],
                        html=f"{self._title(part=part)}\n{self._written(tokens=part.tokens)}",
                        anchors=(part.anchor, *anchors),
                        sections=tuple(
                            named[str(part.tokens[index].attrGet(name="id"))]
                            for index in starts
                        ),
                    )
                )
                continue
            if part.tokens and starts[:1] != [0]:
                raise ValueError(
                    f"{part.source.name} has text before its first chapter: no page would hold it"
                )
            for start, end in zip(starts, [*starts[1:], len(part.tokens)], strict=True):
                tokens: list[Token] = part.tokens[start:end]
                own: list[str] = [
                    str(token.attrGet(name="id"))
                    for token in tokens
                    if token.type == "heading_open"
                ]
                chapters.append(
                    Chapter(
                        heading=named[own[0]],
                        html=self._written(
                            tokens=[raised(token=token) for token in tokens]
                        ),
                        anchors=tuple(own),
                    )
                )
        return chapters
