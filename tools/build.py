"""Build the PDFs and the website from the Markdown sources.

    python -m tools.build html [--lang en ...]   print-ready HTML only (no browser needed)
    python -m tools.build pdf  [--lang en ...]   HTML, then PDF with headless Chrome or Chromium
    python -m tools.build site [--no-pdf]        the website, PDFs included: the cheat sheet on one
                                                 page, and a page for each of its chapters

Outputs go to dist/ (or --out). The version comes from $CHEATSHEET_VERSION, else from a clean checkout of a
release tag, else it is the pyproject.toml version, the last release, marked -dev. The date comes from
$SOURCE_DATE_EPOCH, else from the commit that is built, else it is today: the same commit always gives the
same date. Set $CHROME to use a specific browser binary.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import datetime as dt
from functools import cache, partial
import html
import json
import os
from pathlib import Path
import re
import shutil
from string import Template
import subprocess
import sys
import tempfile
import tomllib
from typing import TYPE_CHECKING
from urllib.parse import quote, unquote

from tools import (
    GIT_VERSION,
    LICENSE_URL,
    PUBLISHED,
    REPO_URL,
    ROOT,
    SITE_URL,
)
from tools.chrome import find_chrome
from tools.languages import LANGUAGES, Language, by_code
from tools.markdown import (
    Document,
    extract_tagline,
    extract_title,
    read_source,
    strip_leading_emoji,
)
from tools.pdf import describe, pages_of
from tools.slug import slugify
from tools.social import THEMES, image_of, png_size

if TYPE_CHECKING:
    from collections.abc import Iterable

    from tools.markdown import Chapter, Heading

THEME: Path = ROOT / "theme"
# the image a shared link to the website shows: the social preview of the repository, as the site serves it
SHARED_IMAGE: Path = image_of(theme=THEMES[0])
SHARED_IMAGE_NAME = "social-preview.png"
# the list of the pages, for a search engine: it is given this address once, by hand (see CONTRIBUTING.md)
SITEMAP_NAME = "sitemap.xml"
SITEMAP_NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
# the anchor of the text of a page, where its first link leads past the top bar and the contents
MAIN_ID = "main"
# below this width the contents are a block above the text (screen.css), closed until asked for
NARROW = "(max-width: 960px)"
# what Git is, for a machine: its website, and its entry in Wikidata
GIT_IS: tuple[str, ...] = (
    "https://git-scm.com/",
    "https://www.wikidata.org/wiki/Q186055",
)
COMMAND_CELL = '<td class="cmd">'
# a command of the text: its cell, and the code in it
COMMAND: re.Pattern[str] = re.compile(
    pattern=re.escape(pattern=COMMAND_CELL) + r"<code>(?P<code>.*?)</code>",
    flags=re.DOTALL,
)
# what a line of code calls: the program and its command, «git stash», «gh pr»
CALLED: re.Pattern[str] = re.compile(
    pattern=r"(?P<program>git|gh)\s+(?P<command>[a-z][a-z-]*)"
)
# what a result of a search shows of a description before it cuts it
SUMMARY_LIMIT = 160
# the themes of the website: screen.css has a palette for each
SITE_THEMES: tuple[str, ...] = ("light", "dark")
# what a reader chooses with the switch of the top bar, in its order: a theme, or the one of the system
THEME_CHOICES: tuple[str, ...] = (*SITE_THEMES, "system")
# the name under which a browser keeps the theme a reader chose
THEME_KEY = "theme"
# A choice of the switch, drawn with one line in a square of 16: a sun, a moon, a screen on its foot.
THEME_ICONS: dict[str, str] = {
    "light": (
        '<circle cx="8" cy="8" r="2.75"/><path d="M8 1.25v1.25M8 13.5v1.25M1.25 8H2.5M13.5 8h1.25'
        'M3.23 3.23l.88.88M11.89 11.89l.88.88M3.23 12.77l.88-.88M11.89 4.11l.88-.88"/>'
    ),
    "dark": '<path d="M13.25 9.75A5.75 5.75 0 1 1 6.25 2.75a5 5 0 0 0 7 7z"/>',
    "system": (
        '<rect x="1.75" y="2.75" width="12.5" height="8.5" rx="1.75"/>'
        '<path d="M5.75 13.75h4.5M8 11.25v2.5"/>'
    ),
}
# a heading of the READMEs starts with an emoji, for GitHub: the website and the PDFs leave it out
GLYPH: re.Pattern[str] = re.compile(pattern=r"(?P<open>^|<h[1-6]\b[^>]*>)[^\s<>&\w]+\s")
# The mark of the website: two commits on a line, and a branch whose last commit is orange. In the
# top bar it takes the ink of the theme; as the icon of a tab, the one of the system.
MARK_PATH = "M6 5.9v8.2M14 7.4C14 11 6 9.5 6 13"
MARK = (
    '<svg class="mark" viewBox="0 0 20 20" aria-hidden="true">'
    f'<path d="{MARK_PATH}"/><circle cx="6" cy="4" r="1.9"/><circle cx="6" cy="16" r="1.9"/>'
    '<circle class="head" cx="14" cy="5.5" r="1.9"/></svg>'
)
ICON = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'>"
    "<style>g{stroke:#1d1d1f}@media (prefers-color-scheme:dark){g{stroke:#f5f5f7}}</style>"
    "<g fill='none' stroke-width='1.8' stroke-linecap='round'>"
    f"<path d='{MARK_PATH}'/><circle cx='6' cy='4' r='1.9'/><circle cx='6' cy='16' r='1.9'/></g>"
    "<circle cx='14' cy='5.5' r='2.4' fill='#f05032'/></svg>"
)
ARROW_DOWN = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2.5v8M4.5 7.5 8 11l3.5-3.5M3 13.5h10"/></svg>'
ARROW_RIGHT = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m6 3.5 4.5 4.5L6 12.5"/></svg>'
TAG: re.Pattern[str] = re.compile(pattern=r"<[^>]+>")
# a link of the text to an anchor of the cheat sheet
FRAGMENT: re.Pattern[str] = re.compile(pattern=r'href="#(?P<anchor>[^"]*)"')
# a smaller file is an empty or broken PDF, not the cheat sheet
MIN_PDF_BYTES = 10_000
# the line at the foot of a page of a PDF: the grey and the font of the palette (theme/base.css)
MARGIN_TEXT = "color: var(--muted); font: 500 7.2pt var(--font-sans);"
# the contents of a PDF, where each chapter leads back
CONTENTS_ID = "toc"


# --------------------------------------------------------------------------- metadata


def _git(*args: str) -> str | None:
    git: str | None = shutil.which(cmd="git")
    if git is None:
        return None
    try:
        # git by its full path, with arguments written in this module; it only reads, and
        # takes no lock: a build may run inside a hook, while git holds the index
        result: subprocess.CompletedProcess[str] = subprocess.run(
            args=[git, "--no-optional-locks", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    return (
        result.stdout.strip()
        if result.returncode == 0 and result.stdout.strip()
        else None
    )


def project_version() -> str:
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]["version"]


def version() -> str:
    """The tag for a release build, otherwise the last release marked as a development build."""
    if from_env := os.environ.get("CHEATSHEET_VERSION"):
        return from_env
    if (
        tag := _git("describe", "--tags", "--exact-match", "--match", "v[0-9]*")
    ) and not _git("status", "--porcelain", "--untracked-files=no"):
        return tag
    commit: str | None = _git("rev-parse", "--short", "HEAD")
    return f"v{project_version()}-dev" + (f"+{commit}" if commit else "")


def build_date() -> str:
    """Day (UTC) of $SOURCE_DATE_EPOCH, else of the commit that is built, else today."""
    epoch: str | None = os.environ.get("SOURCE_DATE_EPOCH") or _git(
        "log", "-1", "--format=%ct"
    )
    moment: dt.datetime = (
        dt.datetime.fromtimestamp(timestamp=int(epoch), tz=dt.UTC)
        if epoch
        else dt.datetime.now(tz=dt.UTC)
    )
    return moment.date().isoformat()


@dataclass(frozen=True)
class Meta:
    language: Language
    title: str
    tagline: str
    version: str
    date: str


def meta_for(language: Language, release: str, date: str) -> Meta:
    readme: str = read_source(path=language.readme)
    return Meta(
        language=language,
        title=extract_title(text=readme),
        tagline=extract_tagline(text=readme),
        version=release,
        date=date,
    )


def document_for(language: Language) -> Document:
    document = Document(labels=language.labels)
    document.add(source=language.readme)
    document.add(
        source=language.guide,
        number_prefix="A",
        title=extract_title(text=read_source(path=language.guide)),
    )
    return document


# --------------------------------------------------------------------------- HTML pieces


def esc(text: str) -> str:
    return html.escape(s=text, quote=True)


def css_string(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def read_theme(*names: str) -> str:
    return "\n".join((THEME / name).read_text(encoding="utf-8") for name in names)


def icon_address() -> str:
    """The icon of a tab, written in its own address: no space, no brace, as a validator reads it."""
    return "data:image/svg+xml," + quote(string=ICON, safe="/:=;,'-._~!*()")


def page(
    meta: Meta,
    *,
    body: str,
    css: str,
    body_class: str,
    title: str = "",
    description: str = "",
    head: str = "",
    body_attrs: str = "",
) -> str:
    template = Template(template=(THEME / "page.html").read_text(encoding="utf-8"))
    return template.substitute(
        lang=meta.language.tag,
        title=esc(text=title or meta.title),
        description=esc(text=description or meta.tagline),
        version=esc(text=meta.version),
        icon=icon_address(),
        head=head,
        css=css,
        body_class=body_class,
        body_attrs=body_attrs,
        body=body,
    )


def title_of(heading: Heading) -> str:
    """The title of a chapter as the website writes it: without the emoji it starts with."""
    return GLYPH.sub(repl="", string=heading.html, count=1)


def toc_items(
    document: Document,
    *,
    link_class: str = "",
    glyphs: bool = True,
    links: dict[str, str] | None = None,
    here: str = "",
    pages: dict[str, int] | None = None,
) -> str:
    """Chapters as <ol> lists; an appendix starts a new list under its own label.

    Without glyphs, a title loses the emoji it starts with. A line leads to the anchor of its
    chapter, or where the links say. On the page of a chapter (here, its anchor) the line of that
    chapter says so, and the ones before it are marked as read. On paper a line ends with the page
    of its chapter (pages, by anchor), once the chapters are laid out.
    """
    labels: dict[str, str] = document.labels
    headings: list[Heading] = document.toc()
    reached: int = next(
        (index for index, heading in enumerate(headings) if heading.anchor == here), -1
    )
    out: list[str] = ["<ol>"]
    for index, heading in enumerate(headings):
        title: str = heading.html if glyphs else title_of(heading=heading)
        href: str = (links or {}).get(heading.anchor, f"#{heading.anchor}")
        classes: list[str] = [link_class] if link_class and heading.level > 1 else []
        current: str = ""
        if index < reached:
            classes.append("done")
        elif index == reached:
            classes.append("active")
            current = ' aria-current="page"'
        attrs: str = (f' class="{" ".join(classes)}"' if classes else "") + current
        page_of_chapter: str = (
            f'<span class="page">{pages[heading.anchor]}</span>' if pages else ""
        )
        if heading.level == 1:
            out.append("</ol>")
            out.append(
                f'<p class="toc-part"><span>{esc(text=labels["appendix"])}</span>'
                f'<a{attrs} href="{href}">{title}{page_of_chapter}</a></p>'
            )
            out.append("<ol>")
            continue
        out.append(
            f'<li><a{attrs} href="{href}"><span class="num">{esc(text=heading.number)}</span>'
            f'<span class="t">{title}</span>{page_of_chapter}</a></li>'
        )
    out.append("</ol>")
    return "\n".join(out)


# --------------------------------------------------------------------------- print (PDF) document


def cover(meta: Meta) -> str:
    """The first page of a PDF, drawn as the top of a page of the website.

    Its bar holds the mark and the languages: each one leads to its PDF on the website, which is
    always the last one built. Under the title, the way to the cheat sheet online and to its source.
    """
    language: Language = meta.language
    labels: dict[str, str] = language.labels
    online: str = f"{SITE_URL}{site_path(language=language)}"
    languages: str = "\n".join(
        f'      <a href="{SITE_URL}downloads/{other.pdf_name}" hreflang="{other.tag}" lang="{other.tag}"'
        f"{' aria-current="page"' if other is language else ''}>{esc(text=other.name)}</a>"
        for other in LANGUAGES
    )
    return f"""<section class="cover">
  <header class="cover-bar">
    <span class="cover-brand">{MARK}{esc(text=meta.title)}</span>
    <nav class="cover-languages" aria-label="{esc(text=labels["languages"])}">
{languages}
    </nav>
  </header>
  <div class="cover-top">
    <h1 class="cover-title">{esc(text=meta.title)}</h1>
    <p class="cover-tagline">{esc(text=meta.tagline)}</p>
    <p class="cover-links">
      <a href="{online}">{esc(text=labels["online"])}{ARROW_RIGHT}</a>
      <a href="{REPO_URL}">{esc(text=labels["source"])}{ARROW_RIGHT}</a>
    </p>
    {history()}
    <p class="cover-meta"><span>{esc(text=labels["version"])} {esc(text=meta.version)} ·</span> <span>{esc(text=labels["updated"])} {esc(text=meta.date)} ·</span> <span>Git {esc(text=GIT_VERSION)}</span></p>
  </div>
  <footer class="cover-footer">
    <a href="{LICENSE_URL}">{esc(text=labels["license"])}</a>
    <a href="{online}">{esc(text=online.removeprefix("https://").rstrip("/"))}</a>
  </footer>
</section>"""


def title_of_anchor(anchor: str) -> re.Pattern[str]:
    """The title that has an anchor, in the text of the cheat sheet: what opens it, its words, what closes it.

    The label above the title of the appendix is part of what opens it.
    """
    return re.compile(
        pattern=(
            rf'(?P<open><h[12]\b[^>]*\bid="{re.escape(pattern=anchor)}"[^>]*>'
            r'(?:<span class="part-label">[^<]*</span>)?)'
            r"(?P<title>.*?)(?P<close></h[12]>)"
        ),
        flags=re.DOTALL,
    )


def online_of(language: Language, chapters: dict[str, Chapter]) -> dict[str, str]:
    """Where the website has each title of the contents, by its anchor.

    A chapter is a page there. A chapter of the appendix is a place in the page of the appendix.
    """
    root: str = f"{SITE_URL}{site_path(language=language)}"
    places: dict[str, str] = {}
    for address, chapter in chapters.items():
        places[chapter.heading.anchor] = f"{root}{address}/"
        for section in chapter.sections:
            places[section.anchor] = f"{root}{address}/#{quote(string=section.anchor)}"
    return places


def print_text(document: Document, *, language: Language) -> str:
    """The text of a PDF: no emoji before a title, and two links at the top of each chapter.

    Its title leads to the chapter on the website, where a command is copied with a button. On the
    line of its number, a link leads back to the contents. That one holds no text, and the style
    sheet writes its label: a reader of PDFs lists the titles of a file (its outline), and the
    title of a chapter stands there alone.
    """
    label: str = esc(text=language.labels["contents"])
    back: str = f'<a class="up" href="#{CONTENTS_ID}" data-label="{label}" aria-label="{label}"></a>'
    content: str = GLYPH.sub(repl=r"\g<open>", string=document.render())
    if f'id="{CONTENTS_ID}"' in content:
        raise ValueError(
            f"a heading has the anchor of the contents, «{CONTENTS_ID}»: a way back would lead to it"
        )
    places: dict[str, str] = online_of(
        language=language, chapters=chapters_at(document=document)
    )
    for anchor, href in places.items():
        content, found = title_of_anchor(anchor=anchor).subn(
            repl=lambda title, href=href: title_link(found=title, href=href).replace(
                title["open"], title["open"] + back, 1
            ),
            string=content,
        )
        if found != 1:
            raise ValueError(
                f"the title «{anchor}» is {found} times in the text: one leads to the website"
            )
    return content


def short_ids(document: Document) -> dict[str, str]:
    """A short name for each heading of a PDF, by its anchor: `h` and its rank in the document.

    An anchor is the title of its heading, as GitHub writes it. A PDF names with it each place a
    link leads to, such a name may be 127 bytes long, and a letter of a Cyrillic title takes
    twelve: a reader of PDFs warned about the Russian and the Ukrainian files.
    """
    return {
        anchor: f"h{rank}" for rank, anchor in enumerate(document.anchors(), start=1)
    }


def shortened(markup: str, *, ids: dict[str, str]) -> str:
    """The page of a PDF where each heading has its short name, and each link to it leads there."""
    for anchor, short in ids.items():
        markup, found = re.subn(
            pattern=rf'\bid="{re.escape(pattern=anchor)}"',
            repl=f'id="{short}"',
            string=markup,
        )
        if found != 1:
            raise ValueError(
                f"the anchor «{anchor}» is {found} times in the page: one heading has it"
            )
    return FRAGMENT.sub(
        repl=lambda link: (
            f'href="#{ids.get(unquote(string=link["anchor"]), link["anchor"])}"'
        ),
        string=markup,
    )


def print_html(meta: Meta, *, pages: dict[str, int] | None = None) -> str:
    """The page a PDF is printed from: the cover, the contents, then each chapter on a new page.

    The contents give the page of each chapter once the chapters are laid out (pages, by anchor).
    """
    labels: dict[str, str] = meta.language.labels
    document: Document = document_for(language=meta.language)
    toc: str = f"""<nav class="toc" id="{CONTENTS_ID}"><div class="toc-title">{esc(text=labels["contents"])}</div>
<div class="toc-list">
{toc_items(document=document, glyphs=False, pages=pages)}
</div>
</nav>"""
    footer: str = css_string(text=f"{meta.title} · {meta.version}")
    page_rules: str = f"""@page {{
  size: A4;
  margin: 16mm 15mm 18mm;
  @bottom-left {{ content: {footer}; {MARGIN_TEXT} }}
  @bottom-right {{ content: counter(page) " / " counter(pages); {MARGIN_TEXT} }}
}}
@page :first {{
  margin: 0;
  @bottom-left {{ content: none; }}
  @bottom-right {{ content: none; }}
}}"""
    body: str = shortened(
        markup=(
            f"{cover(meta=meta)}\n{toc}\n"
            f'<main class="content">\n{print_text(document=document, language=meta.language)}\n</main>'
        ),
        ids=short_ids(document=document),
    )
    return page(
        meta=meta,
        body=body,
        css=read_theme("base.css", "print.css") + "\n" + page_rules,
        body_class="print",
    )


# --------------------------------------------------------------------------- website page


def history() -> str:
    """A history drawn at the top of a page: main, two branches merged back, and HEAD in orange.

    Each commit says where it stands along the line (--at, from 0 to 1): the style sheet shows it when
    the line, drawn from the left, reaches it. On a narrow screen the left of the drawing leaves.
    """
    lines: tuple[str, ...] = (
        "M0 60H958",
        "M40 60C80 60 80 22 120 22H200C240 22 240 60 280 60",
        "M330 60C360 60 360 86 390 86H440C470 86 470 60 500 60",
        "M560 60C600 60 600 22 640 22H780C820 22 820 60 860 60",
    )
    commits: tuple[tuple[int, int], ...] = (
        (40, 60),
        (130, 22),
        (190, 22),
        (280, 60),
        (330, 60),
        (415, 86),
        (500, 60),
        (560, 60),
        (655, 22),
        (715, 22),
        (775, 22),
        (860, 60),
        (912, 60),
    )
    head_x, head_y = 958, 60
    drawn: str = "".join(f'<path pathLength="1" d="{line}"/>' for line in lines)
    points: str = "".join(
        f'<circle cx="{x}" cy="{y}" r="4.5" style="--at:{x / 1000:.2f}"/>'
        for x, y in commits
    )
    return (
        '<svg class="history" viewBox="0 0 1000 96" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">'
        f"{drawn}{points}"
        f'<circle class="halo" cx="{head_x}" cy="{head_y}" r="11" style="--at:1"/>'
        f'<circle class="head" cx="{head_x}" cy="{head_y}" r="5.5" style="--at:1"/></svg>'
    )


def stored_theme() -> str:
    """The theme a reader chose, put on <html> before the page is drawn: no flash of another one."""
    names: str = json.dumps(obj=list(SITE_THEMES))
    return (
        f'<script>try {{ const theme = localStorage.getItem("{THEME_KEY}"); '
        f"if ({names}.includes(theme)) document.documentElement.dataset.theme = theme; }} catch {{}}</script>"
    )


def site_path(language: Language, address: str = "") -> str:
    """Where a page is under the root of the website: the cheat sheet of a language, or one of its chapters."""
    return ("" if language is LANGUAGES[0] else f"{language.code}/") + (
        f"{address}/" if address else ""
    )


def shared_link(
    meta: Meta, *, address: str = "", title: str = "", description: str = ""
) -> str:
    """What a chat or a social network shows for a link to a page: Open Graph, and the card of X.

    The page of the cheat sheet is a website; the page of a chapter, at its address, an article
    with its own title and description.
    """
    language: Language = meta.language
    width, height = png_size(path=SHARED_IMAGE)
    site_name: str = extract_title(text=read_source(path=LANGUAGES[0].readme))
    properties: list[tuple[str, str]] = [
        ("og:type", "article" if address else "website"),
        ("og:site_name", site_name),
        ("og:title", title or meta.title),
        ("og:description", description or meta.tagline),
        ("og:url", f"{SITE_URL}{site_path(language=language, address=address)}"),
        ("og:locale", language.locale),
        *(
            ("og:locale:alternate", other.locale)
            for other in LANGUAGES
            if other is not language
        ),
        ("og:image", f"{SITE_URL}{SHARED_IMAGE_NAME}"),
        ("og:image:type", "image/png"),
        ("og:image:width", str(object=width)),
        ("og:image:height", str(object=height)),
        ("og:image:alt", f"{meta.title}: {meta.tagline}"),
    ]
    lines: list[str] = [
        f'    <meta property="{name}" content="{esc(text=content)}">'
        for name, content in properties
    ]
    lines.append('    <meta name="twitter:card" content="summary_large_image">')
    return "\n".join(lines)


def search_result(meta: Meta, content: str) -> tuple[str, str]:
    """The title and the description a search engine shows for the page.

    The commands are counted, then rounded down to ten: «330+» stays true when one is added.
    """
    labels: dict[str, str] = meta.language.labels
    commands: int = content.count(COMMAND_CELL) // 10 * 10
    return (
        labels["headline"].format(title=meta.title),
        labels["summary"].format(commands=commands, languages=len(LANGUAGES)),
    )


def plain(markup: str) -> str:
    """The words of a heading: no tag, no entity, no emoji in front."""
    return strip_leading_emoji(
        text=html.unescape(s=TAG.sub(repl="", string=markup)).strip()
    )


def commands_of(markup: str) -> list[str]:
    """The Git commands a text gives, each named once, in the order of the text: «git stash», «gh pr»."""
    named: dict[str, None] = {}
    for cell in COMMAND.finditer(string=markup):
        line: str = html.unescape(s=TAG.sub(repl="", string=cell["code"]))
        if called := CALLED.match(string=line):
            named[f"{called['program']} {called['command']}"] = None
    return list(named)


def chapter_result(meta: Meta, chapter: Chapter) -> tuple[str, str]:
    """The title and the description a search engine shows for the page of a chapter.

    The title starts with the chapter: a result cuts the end of a long one. The description names
    the Git commands of the chapter, as many as it has room for; a chapter without a command says
    what it is a chapter of.
    """
    labels: dict[str, str] = meta.language.labels
    name: str = plain(markup=chapter.heading.html)
    commands: list[str] = commands_of(markup=chapter.html)
    summary: str = labels["chapter_plain"].format(
        chapter=name, languages=len(LANGUAGES)
    )
    for count in range(len(commands), 0, -1):
        listed: str = ", ".join(commands[:count]) + (
            "." if count == len(commands) else "…"
        )
        summary = labels["chapter_summary"].format(
            chapter=name, commands=listed, languages=len(LANGUAGES)
        )
        if len(summary) <= SUMMARY_LIMIT:
            break
    return f"{name} — {meta.title}", summary


def address_of(title: str) -> str:
    """The address of a page, from the words of its title: lower case, one hyphen between two of them."""
    return re.sub(pattern=r"-+", repl="-", string=slugify(text=title)).strip("-")


@cache
def addresses() -> tuple[str, ...]:
    """The address of the page of each chapter: the words of its English title, in every language.

    An address is a promise: a link on another website and a result of a search engine lead to it.
    """
    found: tuple[str, ...] = tuple(
        address_of(title=plain(markup=chapter.heading.html))
        for chapter in document_for(language=LANGUAGES[0]).chapters()
    )
    # what the root of the website already holds beside its pages
    taken: set[str] = {"downloads", ""}
    for language in LANGUAGES:
        taken.update((language.code, *language.former))
    if len(set(found)) < len(found) or taken.intersection(found):
        raise ValueError(f"two pages would have one address: {', '.join(found)}")
    return found


def moved() -> dict[str, tuple[Language, str]]:
    """The addresses a language had under a former code, each with the page that answers today.

    An address is a promise here too: a PDF already downloaded, another website and a result of a
    search engine still lead to the page.
    """
    return {
        f"{code}/" + (f"{address}/" if address else ""): (language, address)
        for language in LANGUAGES
        for code in language.former
        for address in ("", *addresses())
    }


def forwarding(meta: Meta, *, old: str, address: str = "") -> str:
    """The page left at a former address (old), which sends to the page of today.

    A browser goes there at once, with the anchor it asked for when it runs scripts; a search
    engine reads which address to keep; a reader without either has a link.
    """
    new: str = site_path(language=meta.language, address=address)
    template = Template(template=(THEME / "moved.html").read_text(encoding="utf-8"))
    return template.substitute(
        lang=meta.language.tag,
        title=esc(text=meta.title),
        canonical=f"{SITE_URL}{new}",
        there="../" * old.count("/") + new,
    )


def article_id(language: Language, address: str = "") -> str:
    return f"{SITE_URL}{site_path(language=language, address=address)}#article"


def sections_of(headings: Iterable[Heading], *, page: str) -> list[dict[str, str]]:
    """What a page holds, for a machine: each heading an element of the page, at its anchor."""
    return [
        {
            "@type": "WebPageElement",
            "name": plain(markup=heading.html),
            "url": f"{page}#{heading.anchor}",
        }
        for heading in headings
    ]


def structured_data(
    meta: Meta,
    *,
    description: str,
    parts: list[dict[str, str]],
    address: str = "",
    headline: str = "",
    position: int = 0,
) -> str:
    """A page described for a machine: JSON-LD, with the words of schema.org.

    What a search engine cannot read in the text: that the page is a technical article about Git,
    since when and under which licence, what it holds (parts), and which pages are its
    translations. The page of the cheat sheet has its PDF. The page of a chapter, at its address
    and under its headline, is a part of that cheat sheet, at its position. The first language is
    the work, the others translate it. The author is the project, with the address of its
    repository: a page names no person.
    """
    language: Language = meta.language
    url: str = f"{SITE_URL}{site_path(language=language, address=address)}"
    width, height = png_size(path=SHARED_IMAGE)
    site_name: str = extract_title(text=read_source(path=LANGUAGES[0].readme))
    project: dict[str, str] = {
        "@type": "Organization",
        "name": site_name,
        "url": REPO_URL,
    }
    whole: str = article_id(language=language) if address else f"{SITE_URL}#website"
    article: dict[str, object] = {
        "@type": "TechArticle",
        "@id": article_id(language=language, address=address),
        "url": url,
        "mainEntityOfPage": url,
        "isPartOf": {"@id": whole},
        "headline": headline or meta.title,
        "description": description,
        "inLanguage": language.tag,
        "image": {
            "@type": "ImageObject",
            "url": f"{SITE_URL}{SHARED_IMAGE_NAME}",
            "width": width,
            "height": height,
        },
        "datePublished": PUBLISHED,
        "dateModified": meta.date,
        "version": meta.version.removeprefix("v"),
        "author": project,
        "publisher": project,
        "license": LICENSE_URL,
        "isAccessibleForFree": True,
        "about": {"@type": "Thing", "name": "Git", "sameAs": list(GIT_IS)},
        "dependencies": f"Git {GIT_VERSION}",
    }
    if address:
        article["position"] = position
    else:
        article["encoding"] = {
            "@type": "MediaObject",
            "contentUrl": f"{SITE_URL}downloads/{language.pdf_name}",
            "encodingFormat": "application/pdf",
        }
    if parts:
        article["hasPart"] = parts
    others: list[dict[str, str]] = [
        {"@id": article_id(language=other, address=address)}
        for other in LANGUAGES
        if other is not language
    ]
    if language is LANGUAGES[0]:
        article["workTranslation"] = others
    else:
        article["translationOfWork"] = {
            "@id": article_id(language=LANGUAGES[0], address=address)
        }
    graph: dict[str, object] = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}#website",
                "url": SITE_URL,
                "name": site_name,
                "inLanguage": [other.tag for other in LANGUAGES],
            },
            article,
        ],
    }
    # in a script, «<» could end the block: written as its escape, it is the same JSON
    written: str = json.dumps(obj=graph, ensure_ascii=False, indent=2).replace(
        "<", "\\u003c"
    )
    return f'<script type="application/ld+json">\n{written}\n    </script>'


def way_up(language: Language, address: str = "") -> str:
    """From a page, the way back to the root of the website."""
    return "../" * site_path(language=language, address=address).count("/")


def download_link(meta: Meta, *, address: str = "") -> str:
    """The pill that gives the PDF of the language of a page."""
    language: Language = meta.language
    pdf: str = (
        f"{way_up(language=language, address=address)}downloads/{language.pdf_name}"
    )
    return f'<a class="button" href="{pdf}">{esc(text=language.labels["download"])}{ARROW_DOWN}</a>'


def top_bar(meta: Meta, *, address: str = "") -> str:
    """The bar of a page: the cheat sheet, the same page in each language, the themes and the PDF."""
    language: Language = meta.language
    labels: dict[str, str] = language.labels
    up: str = way_up(language=language, address=address)
    nav: str = "\n".join(
        f'<a href="{up}{site_path(language=other, address=address)}" hreflang="{other.tag}" lang="{other.tag}"'
        f"{' aria-current="page"' if other is language else ''}>{esc(text=other.name)}</a>"
        for other in LANGUAGES
    )
    choices: str = "\n".join(
        f'    <button type="button" class="theme" data-theme="{name}" aria-pressed="false"'
        f' aria-label="{esc(text=labels[name])}" title="{esc(text=labels[name])}">'
        f'<svg viewBox="0 0 16 16" aria-hidden="true">{THEME_ICONS[name]}</svg></button>'
        for name in THEME_CHOICES
    )
    return f"""<header class="topbar">
  <a class="brand" href="{up}{site_path(language=language)}">{MARK}{esc(text=meta.title)}</a>
  <nav aria-label="{esc(text=labels["languages"])}">{nav}</nav>
  <div class="themes" role="group" aria-label="{esc(text=labels["theme"])}" hidden>
{choices}
  </div>
  {download_link(meta=meta, address=address)}
</header>"""


def side_bar(labels: dict[str, str], *, items: str, above: str = "") -> str:
    """The contents beside the text, under what a page puts above them.

    A line of script closes them on a narrow screen, before the text is drawn.
    """
    return f"""  <nav class="sidebar" aria-label="{esc(text=labels["contents"])}">
    <details open>
      <summary class="toc-title">{esc(text=labels["contents"])}</summary>
{above}{items}
    </details>
    <script>document.currentScript.previousElementSibling.open = !matchMedia("{NARROW}").matches;</script>
  </nav>"""


def site_footer(meta: Meta) -> str:
    """The last line of a page: the repository, the licence, and the version with what changed in it."""
    return f"""<footer class="site-footer"><a href="{REPO_URL}">{esc(text=REPO_URL.removeprefix("https://"))}</a>
      · <a href="{REPO_URL}/blob/main/LICENSE">{esc(text=meta.language.labels["license"])}</a>
      · <a href="{REPO_URL}/blob/main/CHANGELOG.md">{esc(text=meta.version)}</a></footer>"""


def head_of(
    meta: Meta, *, data: str, address: str = "", title: str = "", description: str = ""
) -> str:
    """What a page says of itself before its text: the theme to take, its address, the same page in
    each language, what a shared link shows, and what a machine reads (data)."""
    lines: list[str] = [
        stored_theme(),
        # a search engine may show the image of the page large, in a feed of recommendations as well
        '    <meta name="robots" content="max-image-preview:large">',
        f'    <link rel="canonical" href="{SITE_URL}{site_path(language=meta.language, address=address)}">',
        *(
            f'    <link rel="alternate" hreflang="{other.tag}"'
            f' href="{SITE_URL}{site_path(language=other, address=address)}">'
            for other in LANGUAGES
        ),
        (
            f'    <link rel="alternate" hreflang="x-default"'
            f' href="{SITE_URL}{site_path(language=LANGUAGES[0], address=address)}">'
        ),
        shared_link(meta=meta, address=address, title=title, description=description),
        f"    {data}",
    ]
    return "\n".join(lines)


def framed(
    meta: Meta,
    *,
    side: str,
    main: str,
    head: str,
    title: str,
    description: str,
    address: str = "",
) -> str:
    """A page of the website: the top bar, the contents beside the text, and the script."""
    labels: dict[str, str] = meta.language.labels
    body: str = f"""<a class="skip" href="#{MAIN_ID}">{esc(text=labels["skip"])}</a>
{top_bar(meta=meta, address=address)}
<div class="layout">
{side}
{main}
</div>"""
    script: str = f"<script>\n{read_theme('site.js')}\n</script>"
    attrs: str = f'data-copy="{esc(text=labels["copy"])}" data-copied="{esc(text=labels["copied"])}"'
    return page(
        meta=meta,
        body=f"{body}\n    {script}",
        css=read_theme("base.css", "screen.css"),
        body_class="screen",
        title=title,
        description=description,
        head=head,
        body_attrs=attrs,
    )


def chapters_at(document: Document) -> dict[str, Chapter]:
    """Each chapter of a document, by the address of its page."""
    return dict(zip(addresses(), document.chapters(), strict=True))


def title_link(found: re.Match[str], *, href: str) -> str:
    """A title as a link to a page, with the arrow that says it is one.

    The arrow stays on the line of the last word: a browser ends a line before a drawing even
    after a space that does not break, so the two are in one piece that does not wrap. A last word
    that holds a tag is left alone, and the arrow follows the title as it can.
    """
    start, space, last = found["title"].rpartition(" ")
    if "<" in last or ">" in last:
        start, space, last = found["title"], "", ""
    return (
        f'{found["open"]}<a href="{href}">{start}{space}'
        f'<span class="end">{last}{ARROW_RIGHT}</span></a>{found["close"]}'
    )


def titles_linked(content: str, *, chapters: dict[str, Chapter]) -> str:
    """The text of the whole cheat sheet, where the title of each chapter leads to its page.

    The label above the title of the appendix stays out of the link.
    """
    for address, chapter in chapters.items():
        content, found = title_of_anchor(anchor=chapter.heading.anchor).subn(
            repl=partial(title_link, href=f"{address}/"), string=content
        )
        if found != 1:
            raise ValueError(
                f"the title of «{address}» is {found} times in the text: one leads to its page"
            )
    return content


def pages_named(
    language: Language, chapters: dict[str, Chapter]
) -> list[dict[str, str]]:
    """What the cheat sheet holds, for a machine: each chapter an article, at the address of its page."""
    return [
        {
            "@type": "TechArticle",
            "@id": article_id(language=language, address=address),
            "name": plain(markup=chapter.heading.html),
            "url": f"{SITE_URL}{site_path(language=language, address=address)}",
        }
        for address, chapter in chapters.items()
    ]


def screen_html(meta: Meta) -> str:
    """The page of the whole cheat sheet in a language."""
    labels: dict[str, str] = meta.language.labels
    document: Document = document_for(language=meta.language)
    chapters: dict[str, Chapter] = chapters_at(document=document)
    content: str = titles_linked(
        content=GLYPH.sub(repl=r"\g<open>", string=document.render()),
        chapters=chapters,
    )
    title, description = search_result(meta=meta, content=content)
    main: str = f"""  <main id="{MAIN_ID}">
    <section class="hero">
      <h1>{esc(text=meta.title)}</h1>
      <p class="lead">{esc(text=meta.tagline)}</p>
      <div class="actions">
        {download_link(meta=meta)}
        <a class="more" href="{REPO_URL}">{esc(text=labels["source"])}{ARROW_RIGHT}</a>
      </div>
      {history()}
      <p class="meta"><span>{esc(text=labels["version"])} {esc(text=meta.version)} ·</span> <span>{esc(text=labels["updated"])} {esc(text=meta.date)} ·</span> <span>Git {esc(text=GIT_VERSION)}</span></p>
    </section>
    <div class="content">
{content}
    </div>
    {site_footer(meta=meta)}
  </main>"""
    return framed(
        meta=meta,
        side=side_bar(labels=labels, items=toc_items(document=document, glyphs=False)),
        main=main,
        head=head_of(
            meta=meta,
            data=structured_data(
                meta=meta,
                description=description,
                parts=pages_named(language=meta.language, chapters=chapters),
            ),
        ),
        title=title,
        description=description,
    )


def links_from(chapters: dict[str, Chapter], *, here: str) -> dict[str, str]:
    """Where each anchor of the cheat sheet is, seen from the page of a chapter (here, its address).

    The first heading of a chapter is its page. Any other anchor is a fragment: of the page being
    read, or of the page of the chapter that holds it.
    """
    links: dict[str, str] = {}
    for address, chapter in chapters.items():
        page_of_chapter: str = f"../{address}/"
        for anchor in chapter.anchors:
            if anchor == chapter.heading.anchor:
                links[anchor] = page_of_chapter
            elif address == here:
                links[anchor] = f"#{anchor}"
            else:
                links[anchor] = f"{page_of_chapter}#{anchor}"
    return links


def chapter_text(chapter: Chapter, *, links: dict[str, str]) -> str:
    """The text of the page of a chapter: no emoji before a title, and a link to an anchor of the
    cheat sheet leads where that anchor is."""
    return FRAGMENT.sub(
        repl=lambda link: (
            f'href="{links.get(unquote(string=link["anchor"]), "#" + link["anchor"])}"'
        ),
        string=GLYPH.sub(repl=r"\g<open>", string=chapter.html),
    )


def pager(
    labels: dict[str, str],
    *,
    before: Heading | None,
    after: Heading | None,
    links: dict[str, str],
) -> str:
    """The end of the page of a chapter: the way to the chapter before, and to the next one."""
    ways: list[str] = []
    for way, heading in (("previous", before), ("next", after)):
        if heading is None:
            continue
        number: str = (
            f'<span class="num">{esc(text=heading.number)}</span>'
            if heading.number
            else ""
        )
        ways.append(
            f'  <a class="{way}" rel="{way[:4]}" href="{links[heading.anchor]}">'
            f'<span class="way">{esc(text=labels[way])}</span>'
            f'<span class="t">{number}{title_of(heading=heading)}</span></a>'
        )
    return "\n".join(
        [
            f'<nav class="pager" aria-label="{esc(text=labels["neighbours"])}">',
            *ways,
            "</nav>",
        ]
    )


def chapter_pages(meta: Meta) -> dict[str, str]:
    """The page of each chapter of a language, by its address under the one of the language.

    Around the text of the chapter: the contents, where each chapter leads to its page and the way
    to the whole cheat sheet stands first, and at the end the chapter before and the next one.
    """
    labels: dict[str, str] = meta.language.labels
    document: Document = document_for(language=meta.language)
    chapters: dict[str, Chapter] = chapters_at(document=document)
    headings: list[Heading | None] = [
        None,
        *(chapter.heading for chapter in chapters.values()),
        None,
    ]
    pages: dict[str, str] = {}
    for index, (address, chapter) in enumerate(chapters.items(), start=1):
        links: dict[str, str] = links_from(chapters=chapters, here=address)
        title, description = chapter_result(meta=meta, chapter=chapter)
        # the whole cheat sheet opens at this chapter: who leaves the page keeps their place
        whole: str = (
            f'<p class="toc-whole"><a href="../#{esc(text=chapter.heading.anchor)}">'
            f"{esc(text=labels['whole'])}{ARROW_RIGHT}</a></p>\n"
        )
        data: str = structured_data(
            meta=meta,
            description=description,
            parts=sections_of(
                headings=chapter.sections,
                page=f"{SITE_URL}{site_path(language=meta.language, address=address)}",
            ),
            address=address,
            headline=plain(markup=chapter.heading.html),
            position=index,
        )
        main: str = f"""  <main id="{MAIN_ID}">
    <div class="content chapter">
{chapter_text(chapter=chapter, links=links)}
    </div>
{pager(labels=labels, before=headings[index - 1], after=headings[index + 1], links=links)}
    {site_footer(meta=meta)}
  </main>"""
        pages[address] = framed(
            meta=meta,
            address=address,
            side=side_bar(
                labels=labels,
                items=toc_items(
                    document=document,
                    glyphs=False,
                    links=links,
                    here=chapter.heading.anchor,
                ),
                above=whole,
            ),
            main=main,
            head=head_of(
                meta=meta,
                address=address,
                title=title,
                description=description,
                data=data,
            ),
            title=title,
            description=description,
        )
    return pages


def sitemap(date: str) -> str:
    """Each page of the website and the day it last changed, the date the cheat sheet prints.

    The cheat sheet of a language, then its chapters, in the order they are read. A page names
    its translations itself (hreflang), so the sitemap does not repeat them. A former address
    (moved) is not a page: it is not listed.
    """
    urls: str = "\n".join(
        f"  <url>\n"
        f"    <loc>{esc(text=SITE_URL + site_path(language=language, address=address))}</loc>\n"
        f"    <lastmod>{esc(text=date)}</lastmod>\n"
        f"  </url>"
        for language in LANGUAGES
        for address in ("", *addresses())
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="{SITEMAP_NAMESPACE}">\n{urls}\n</urlset>\n'
    )


# --------------------------------------------------------------------------- PDF printing


def print_pdf(chrome: str, source: Path, target: Path) -> None:
    target.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="cheatsheet-chrome-") as profile:
        command: list[str] = [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
            "--hide-scrollbars",
            f"--user-data-dir={profile}",
            "--no-pdf-header-footer",
            "--generate-pdf-document-outline",
            f"--print-to-pdf={target}",
            source.resolve().as_uri(),
        ]
        if os.environ.get("CI"):
            command.insert(1, "--no-sandbox")
        # the browser found above, with arguments built here
        result: subprocess.CompletedProcess[str] = subprocess.run(
            args=command, capture_output=True, text=True, timeout=300, check=False
        )
    if (
        result.returncode != 0
        or not target.is_file()
        or target.stat().st_size < MIN_PDF_BYTES
    ):
        sys.stderr.write(result.stderr[-4000:])
        raise SystemExit(f"error: printing {source.name} to PDF failed")


# --------------------------------------------------------------------------- commands


def selected(codes: list[str] | None) -> list[Language]:
    return [by_code(code=code) for code in codes] if codes else list(LANGUAGES)


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data=text, encoding="utf-8")
    return path


def build_html(
    languages: list[Language], out: Path, release: str, date: str
) -> list[Path]:
    return [
        write(
            path=out / "html" / f"{lang.code}.html",
            text=print_html(meta=meta_for(language=lang, release=release, date=date)),
        )
        for lang in languages
    ]


def pages_of_chapters(pdf: Path, document: Document) -> dict[str, int]:
    """The page of each chapter of a printed PDF, by its anchor."""
    places: dict[str, int] = pages_of(pdf=pdf)
    ids: dict[str, str] = short_ids(document=document)
    return {heading.anchor: places[ids[heading.anchor]] for heading in document.toc()}


def description_of(meta: Meta, document: Document) -> dict[str, str]:
    """What a PDF says of itself: its title, the project as its author, its sentence, its chapters.

    As on the website, the author is the project and no person. What made the file is the cheat
    sheet at its version, where a browser writes its own name.
    """
    return {
        "Title": meta.title,
        "Author": extract_title(text=read_source(path=LANGUAGES[0].readme)),
        "Subject": meta.tagline,
        "Keywords": ", ".join(
            ["Git", *(plain(markup=heading.html) for heading in document.toc())]
        ),
        "Creator": f"git-cheat-sheet {meta.version} ({REPO_URL})",
    }


def build_pdf(
    languages: list[Language], out: Path, release: str, date: str
) -> list[Path]:
    """Print the PDF of each language, twice: the contents give the page of each chapter.

    The first print lays the chapters out, and the file says where each one starts. The second one
    writes those pages in the contents, in room the first print already kept: a chapter that is
    then on another page stops the build.
    """
    chrome: str = find_chrome()
    pdfs: list[Path] = []
    for source, language in zip(
        build_html(languages=languages, out=out, release=release, date=date),
        languages,
        strict=True,
    ):
        target: Path = out / "pdf" / language.pdf_name
        target.parent.mkdir(parents=True, exist_ok=True)
        meta: Meta = meta_for(language=language, release=release, date=date)
        document: Document = document_for(language=language)
        print_pdf(chrome=chrome, source=source, target=target)
        pages: dict[str, int] = pages_of_chapters(pdf=target, document=document)
        write(path=source, text=print_html(meta=meta, pages=pages))
        print_pdf(chrome=chrome, source=source, target=target)
        if pages_of_chapters(pdf=target, document=document) != pages:
            raise SystemExit(
                f"error: {target.name}: a chapter is not on the page its contents give"
            )
        describe(
            pdf=target,
            entries=description_of(meta=meta, document=document),
            date=meta.date,
        )
        print(
            f"✓ {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}"
        )
        pdfs.append(target)
    return pdfs


def build_site(out: Path, release: str, date: str, *, with_pdf: bool) -> Path:
    site: Path = out / "site"
    if site.exists():
        shutil.rmtree(path=site)
    metas: dict[str, Meta] = {}
    for language in LANGUAGES:
        meta: Meta = meta_for(language=language, release=release, date=date)
        metas[language.code] = meta
        write(
            path=site / site_path(language=language) / "index.html",
            text=screen_html(meta=meta),
        )
        for address, chapter in chapter_pages(meta=meta).items():
            write(
                path=site
                / site_path(language=language, address=address)
                / "index.html",
                text=chapter,
            )
    for old, (language, address) in moved().items():
        write(
            path=site / old / "index.html",
            text=forwarding(meta=metas[language.code], old=old, address=address),
        )
    shutil.copy2(src=SHARED_IMAGE, dst=site / SHARED_IMAGE_NAME)
    write(path=site / SITEMAP_NAME, text=sitemap(date=date))
    if with_pdf:
        downloads: Path = site / "downloads"
        downloads.mkdir(parents=True, exist_ok=True)
        for pdf in build_pdf(
            languages=list(LANGUAGES), out=out, release=release, date=date
        ):
            shutil.copy2(src=pdf, dst=downloads / pdf.name)
        # a PDF already downloaded links to the file of each language under the name of its day
        for language in LANGUAGES:
            for name in language.former_pdf_names:
                shutil.copy2(src=downloads / language.pdf_name, dst=downloads / name)
    print(f"✓ {site.relative_to(ROOT) if site.is_relative_to(ROOT) else site}/")
    return site


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.build",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("target", choices=["html", "pdf", "site"])
    parser.add_argument(
        "--lang",
        action="append",
        choices=[lang.code for lang in LANGUAGES],
        help="language to build (repeatable, default: all)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "dist",
        help="output directory (default: dist)",
    )
    parser.add_argument(
        "--no-pdf",
        action="store_true",
        help="site: the pages only, for a quick look; their PDF links then lead nowhere",
    )
    args: argparse.Namespace = parser.parse_args(args=argv)
    if args.target == "site" and args.lang:
        parser.error(message="--lang goes with html or pdf: a site has every language")
    if args.target != "site" and args.no_pdf:
        parser.error(message="--no-pdf goes with site")
    release: str = version()
    date: str = build_date()
    if args.target == "html":
        for path in build_html(
            languages=selected(codes=args.lang),
            out=args.out,
            release=release,
            date=date,
        ):
            print(f"✓ {path}")
    elif args.target == "pdf":
        build_pdf(
            languages=selected(codes=args.lang),
            out=args.out,
            release=release,
            date=date,
        )
    else:
        build_site(out=args.out, release=release, date=date, with_pdf=not args.no_pdf)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
