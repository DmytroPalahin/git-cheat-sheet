"""Build the PDFs and the website from the Markdown sources.

    python -m tools.build html [--lang en ...]   print-ready HTML only (no browser needed)
    python -m tools.build pdf  [--lang en ...]   HTML, then PDF with headless Chrome or Chromium
    python -m tools.build site                   the website, PDFs included

Outputs go to dist/ (or --out). The version comes from $CHEATSHEET_VERSION, else from a clean checkout of a
release tag, else it is the pyproject.toml version marked -dev. The date comes from $SOURCE_DATE_EPOCH, else
today. Set $CHROME to use a specific browser binary.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import datetime as dt
import html
import os
from pathlib import Path
import shutil
from string import Template
import subprocess
import sys
import tempfile
import tomllib

from tools import GIT_VERSION, REPO_URL, ROOT, SITE_URL
from tools.languages import LANGUAGES, Language, by_code
from tools.markdown import Document, extract_tagline, extract_title, read_source

THEME = ROOT / "theme"
CHROME_CANDIDATES = (
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
)
# a smaller file is an empty or broken PDF, not the cheat sheet
MIN_PDF_BYTES = 10_000
MARGIN_FONT = (
    '600 7.2pt "Inter", -apple-system, "Segoe UI", "Noto Sans", Arial, sans-serif'
)


# --------------------------------------------------------------------------- metadata


def _git(*args: str) -> str | None:
    git = shutil.which("git")
    if git is None:
        return None
    try:
        # git by its full path, with arguments written in this module
        result = subprocess.run(  # noqa: S603
            [git, *args], cwd=ROOT, capture_output=True, text=True, check=False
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
    """The tag for a release build, otherwise the upcoming version marked as a development build."""
    if from_env := os.environ.get("CHEATSHEET_VERSION"):
        return from_env
    if (
        tag := _git("describe", "--tags", "--exact-match", "--match", "v[0-9]*")
    ) and not _git("status", "--porcelain", "--untracked-files=no"):
        return tag
    commit = _git("rev-parse", "--short", "HEAD")
    return f"v{project_version()}-dev" + (f"+{commit}" if commit else "")


def build_date() -> str:
    if epoch := os.environ.get("SOURCE_DATE_EPOCH"):
        return dt.datetime.fromtimestamp(int(epoch), dt.UTC).date().isoformat()
    return dt.datetime.now(dt.UTC).date().isoformat()


@dataclass(frozen=True)
class Meta:
    language: Language
    title: str
    tagline: str
    version: str
    date: str


def meta_for(language: Language, release: str, date: str) -> Meta:
    readme = read_source(language.readme)
    return Meta(language, extract_title(readme), extract_tagline(readme), release, date)


def document_for(language: Language) -> Document:
    document = Document(language.labels)
    document.add(language.readme)
    document.add(
        language.guide,
        number_prefix="A",
        title=extract_title(read_source(language.guide)),
    )
    return document


# --------------------------------------------------------------------------- HTML pieces


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def css_string(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def read_theme(*names: str) -> str:
    return "\n".join((THEME / name).read_text(encoding="utf-8") for name in names)


def page(
    meta: Meta,
    *,
    body: str,
    css: str,
    body_class: str,
    head: str = "",
    body_attrs: str = "",
    script: str = "",
) -> str:
    template = Template((THEME / "page.html").read_text(encoding="utf-8"))
    return template.substitute(
        lang=meta.language.code,
        title=esc(meta.title),
        description=esc(meta.tagline),
        version=esc(meta.version),
        head=head,
        css=css,
        body_class=body_class,
        body_attrs=body_attrs,
        body=body,
        script=script,
    )


def toc_items(document: Document, *, link_class: str = "") -> str:
    """Chapters as <ol> lists; an appendix starts a new list under its own label."""
    labels = document.labels
    out = ["<ol>"]
    for heading in document.toc():
        if heading.level == 1:
            out.append("</ol>")
            out.append(
                f'<p class="toc-part"><span>{esc(labels["appendix"])}</span>'
                f'<a href="#{heading.anchor}">{heading.html}</a></p>'
            )
            out.append("<ol>")
            continue
        css_class = f' class="{link_class}"' if link_class else ""
        out.append(
            f'<li><a{css_class} href="#{heading.anchor}"><span class="num">{esc(heading.number)}</span>'
            f'<span class="t">{heading.html}</span></a></li>'
        )
    out.append("</ol>")
    return "\n".join(out)


def cover_graph() -> str:
    """A decorative commit graph: main, a feature branch and a fix branch merged back."""
    main, feature, fix = "#f05032", "#60a5fa", "#34d399"
    node = 'r="11" fill="#0f172a" stroke-width="5"'
    return f"""<svg class="cover-graph" viewBox="0 0 640 240" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <g fill="none" stroke-width="5" stroke-linecap="round">
    <path d="M20 130 H620" stroke="{main}"/>
    <path d="M130 130 C180 130 180 50 230 50 H390 C440 50 440 130 490 130" stroke="{feature}"/>
    <path d="M270 130 C305 130 305 205 340 205 H380 C415 205 415 130 450 130" stroke="{fix}"/>
  </g>
  <g>
    <circle cx="60" cy="130" {node} stroke="{main}"/>
    <circle cx="130" cy="130" {node} stroke="{main}"/>
    <circle cx="230" cy="50" {node} stroke="{feature}"/>
    <circle cx="310" cy="50" {node} stroke="{feature}"/>
    <circle cx="390" cy="50" {node} stroke="{feature}"/>
    <circle cx="270" cy="130" {node} stroke="{main}"/>
    <circle cx="340" cy="205" {node} stroke="{fix}"/>
    <circle cx="380" cy="205" {node} stroke="{fix}"/>
    <circle cx="450" cy="130" {node} stroke="{main}"/>
    <circle cx="490" cy="130" {node} stroke="{main}"/>
    <circle cx="580" cy="130" r="15" fill="{main}" stroke="#fff" stroke-width="5"/>
  </g>
</svg>"""


# --------------------------------------------------------------------------- print (PDF) document


def print_html(meta: Meta) -> str:
    labels = meta.language.labels
    document = document_for(meta.language)
    content = document.render()
    cover = f"""<section class="cover">
  <div class="cover-kicker">Git · {esc(meta.language.name)}</div>
  {cover_graph()}
  <h1 class="cover-title">{esc(meta.title)}</h1>
  <p class="cover-tagline">{esc(meta.tagline)}</p>
  <div class="cover-meta">
    <div><span>{esc(labels["version"])}</span><strong>{esc(meta.version)}</strong></div>
    <div><span>{esc(labels["updated"])}</span><strong>{esc(meta.date)}</strong></div>
    <div><span>Git</span><strong>{esc(GIT_VERSION)}</strong></div>
  </div>
  <div class="cover-footer"><span>{esc(labels["license"])}</span>
    <a href="{REPO_URL}">{esc(REPO_URL.removeprefix("https://"))}</a></div>
</section>"""
    toc = f"""<nav class="toc"><div class="toc-title">{esc(labels["contents"])}</div>
{toc_items(document)}
</nav>"""
    footer = css_string(f"{meta.title} · {meta.version}")
    page_rules = f"""@page {{
  size: A4;
  margin: 16mm 15mm 18mm;
  @bottom-left {{ content: {footer}; color: #94a3b8; font: {MARGIN_FONT}; }}
  @bottom-right {{ content: counter(page) " / " counter(pages); color: #94a3b8; font: {MARGIN_FONT}; }}
}}
@page :first {{
  margin: 0;
  @bottom-left {{ content: none; }}
  @bottom-right {{ content: none; }}
}}"""
    body = f'{cover}\n{toc}\n<main class="content">\n{content}\n</main>'
    return page(
        meta,
        body=body,
        css=read_theme("base.css", "print.css") + "\n" + page_rules,
        body_class="print",
    )


# --------------------------------------------------------------------------- website page


def site_path(language: Language) -> str:
    return "" if language is LANGUAGES[0] else f"{language.code}/"


def screen_html(meta: Meta) -> str:
    language = meta.language
    labels = language.labels
    up = "../" if site_path(language) else ""
    document = document_for(language)
    content = document.render()
    nav = "\n".join(
        f'<a href="{up}{site_path(other)}" hreflang="{other.code}" lang="{other.code}"'
        f"{' aria-current="page"' if other is language else ''}>{esc(other.name)}</a>"
        for other in LANGUAGES
    )
    pdf = f"{up}downloads/{language.pdf_name}"
    body = f"""<header class="topbar">
  <a class="brand" href="{up}{site_path(language)}">📋 {esc(meta.title)}</a>
  <nav aria-label="Languages">{nav}</nav>
  <a class="button" href="{pdf}">📄 {esc(labels["download"])}</a>
</header>
<div class="layout">
  <aside class="sidebar"><div class="toc-title">{esc(labels["contents"])}</div>
{toc_items(document)}
  </aside>
  <main>
    <section class="hero">
      <h1>{esc(meta.title)}</h1>
      <p>{esc(meta.tagline)}</p>
      <div class="meta">
        <a class="button" href="{pdf}">📄 {esc(labels["download"])}</a>
        <a class="button ghost" href="{REPO_URL}">⭐ {esc(labels["source"])}</a>
        <span>{esc(labels["version"])} {esc(meta.version)} · {esc(labels["updated"])} {esc(meta.date)}</span>
      </div>
    </section>
    <div class="content">
{content}
    </div>
    <footer class="site-footer"><a href="{REPO_URL}">{esc(REPO_URL.removeprefix("https://"))}</a>
      · <a href="{REPO_URL}/blob/main/LICENSE">{esc(labels["license"])}</a>
      · <a href="{REPO_URL}/blob/main/CHANGELOG.md">{esc(meta.version)}</a></footer>
  </main>
</div>"""
    alternates = "\n".join(
        f'    <link rel="alternate" hreflang="{other.code}" href="{SITE_URL}{site_path(other)}">'
        for other in LANGUAGES
    )
    head = f"""    <link rel="canonical" href="{SITE_URL}{site_path(language)}">
{alternates}
    <link rel="alternate" hreflang="x-default" href="{SITE_URL}">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{esc(meta.title)}">
    <meta property="og:description" content="{esc(meta.tagline)}">
    <meta property="og:url" content="{SITE_URL}{site_path(language)}">"""
    script = f"<script>\n{read_theme('site.js')}\n</script>"
    attrs = f' data-copy="{esc(labels["copy"])}" data-copied="{esc(labels["copied"])}"'
    return page(
        meta,
        body=body,
        css=read_theme("base.css", "screen.css"),
        body_class="screen",
        head=head,
        body_attrs=attrs,
        script=script,
    )


# --------------------------------------------------------------------------- PDF printing


def find_chrome() -> str:
    if from_env := os.environ.get("CHROME"):
        return from_env
    for candidate in CHROME_CANDIDATES:
        if found := shutil.which(candidate):
            return found
        if Path(candidate).is_file():
            return candidate
    raise SystemExit(
        "error: Chrome or Chromium is needed to print PDFs; set CHROME=/path/to/chrome"
    )


def print_pdf(chrome: str, source: Path, target: Path) -> None:
    target.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="cheatsheet-chrome-") as profile:
        command = [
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
        result = subprocess.run(  # noqa: S603
            command, capture_output=True, text=True, timeout=300, check=False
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
    return [by_code(code) for code in codes] if codes else list(LANGUAGES)


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def build_html(
    languages: list[Language], out: Path, release: str, date: str
) -> list[Path]:
    return [
        write(
            out / "html" / f"{lang.code}.html",
            print_html(meta_for(lang, release, date)),
        )
        for lang in languages
    ]


def build_pdf(
    languages: list[Language], out: Path, release: str, date: str
) -> list[Path]:
    chrome = find_chrome()
    pdfs = []
    for source, language in zip(
        build_html(languages, out, release, date), languages, strict=True
    ):
        target = out / "pdf" / language.pdf_name
        target.parent.mkdir(parents=True, exist_ok=True)
        print_pdf(chrome, source, target)
        print(
            f"✓ {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}"
        )
        pdfs.append(target)
    return pdfs


def build_site(out: Path, release: str, date: str, *, with_pdf: bool) -> Path:
    site = out / "site"
    if site.exists():
        shutil.rmtree(site)
    for language in LANGUAGES:
        write(
            site / site_path(language) / "index.html",
            screen_html(meta_for(language, release, date)),
        )
    if with_pdf:
        for pdf in build_pdf(list(LANGUAGES), out, release, date):
            (site / "downloads").mkdir(parents=True, exist_ok=True)
            shutil.copy2(pdf, site / "downloads" / pdf.name)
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
    parser.add_argument("--no-pdf", action="store_true", help="site: skip the PDFs")
    args = parser.parse_args(argv)
    release, date = version(), build_date()
    if args.target == "html":
        for path in build_html(selected(args.lang), args.out, release, date):
            print(f"✓ {path}")
    elif args.target == "pdf":
        build_pdf(selected(args.lang), args.out, release, date)
    else:
        build_site(args.out, release, date, with_pdf=not args.no_pdf)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
