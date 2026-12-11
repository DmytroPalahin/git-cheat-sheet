"""The PDFs: the page each one is printed from, and what the build reads and writes in the file.

A PDF is the website on paper: its cover is the top of a page of the website, its contents give the
page of each chapter, and each of its links leads somewhere. No test prints one: the browser is
replaced by a file written the way it writes one.
"""

from collections.abc import Callable
import html
from pathlib import Path
import re
from urllib.parse import quote, unquote

import pytest

from tools import GIT_VERSION, LICENSE_URL, REPO_URL, ROOT, SITE_URL, build
from tools.build import (
    CONTENTS_ID,
    MARGIN_TEXT,
    build_pdf,
    chapter_pages,
    chapters_at,
    description_of,
    document_for,
    history,
    meta_for,
    print_html,
    print_text,
    screen_html,
    short_ids,
    site_path,
    title_of,
    toc_items,
)
from tools.languages import LANGUAGES, Language
from tools.markdown import Document
from tools.pdf import UnreadableError, describe, pages_of, table_of, text

PRINT: str = (ROOT / "theme" / "print.css").read_text(encoding="utf-8")
# the longest name a PDF gives a place: 127 bytes
NAME_LIMIT = 127
HEADER = b"%PDF-1.4\n%\xd3\xeb\xe9\xe1\n"
BROWSER = (
    b"<</Title (Old title)\n/Creator (Mozilla/5.0 \\(X11; Linux x86_64\\) HeadlessChrome/1.0)\n"
    b"/Producer (Skia/PDF m1)\n/CreationDate (D:20260101120000+00'00')\n"
    b"/ModDate (D:20260101120000+00'00')>>"
)


def written(objects: dict[int, bytes], *, root: int, info: int = 1) -> bytes:
    """A PDF as the browser writes one: objects one after the other, a table, where it starts."""
    data: bytes = HEADER
    offsets: dict[int, int] = {}
    for number, entries in objects.items():
        offsets[number] = len(data)
        data += b"%d 0 obj\n%s\nendobj\n" % (number, entries)
    count: int = max(objects) + 1
    table: int = len(data)
    data += b"xref\n0 %d\n0000000000 65535 f \n" % count
    for number in range(1, count):
        data += (
            b"%010d 00000 n \n" % offsets[number]
            if number in offsets
            else b"0000000000 00001 f \n"
        )
    data += b"trailer\n<</Size %d\n/Root %d 0 R\n/Info %d 0 R>>\n" % (count, root, info)
    return data + b"startxref\n%d\n%%%%EOF\n" % table


def printed(places: dict[str, int], *, pages: int = 6) -> bytes:
    """A printed file of some pages, with named places: each name, and the page it is on.

    The pages hang under two nodes of a tree, and their numbers are not in the order they are read:
    the order of a file is the one of its tree.
    """
    first: int = 10
    numbers: list[int] = [first + pages - 1 - rank for rank in range(pages)]
    half: int = pages // 2
    objects: dict[int, bytes] = {1: BROWSER}
    for number in numbers:
        objects[number] = b"<</Type /Page\n/Parent 3 0 R>>"

    def kids(group: list[int]) -> bytes:
        return b" ".join(b"%d 0 R" % number for number in group)

    objects[3] = b"<</Type /Pages\n/Count %d\n/Kids [%s]\n/Parent 5 0 R>>" % (
        half,
        kids(numbers[:half]),
    )
    objects[4] = b"<</Type /Pages\n/Count %d\n/Kids [%s]\n/Parent 5 0 R>>" % (
        pages - half,
        kids(numbers[half:]),
    )
    objects[5] = b"<</Type /Pages\n/Count %d\n/Kids [3 0 R 4 0 R]>>" % pages
    objects[6] = (
        b"<<"
        + b"\n".join(
            b"/%s [%d 0 R /XYZ 0 841.91998 0]" % (name.encode(), numbers[page - 1])
            for name, page in places.items()
        )
        + b">>"
    )
    objects[7] = b"<</Type /Catalog\n/Pages 5 0 R\n/Dests 6 0 R\n/Lang (en)>>"
    return written(objects=dict(sorted(objects.items())), root=7)


def file_of(tmp_path: Path, data: bytes) -> Path:
    pdf: Path = tmp_path / "sheet.pdf"
    pdf.write_bytes(data)
    return pdf


def meta(language: Language) -> build.Meta:
    return meta_for(language=language, release="v9.9.9", date="2026-01-01")


# --------------------------------------------------------------------------- the file


def test_a_pdf_says_the_page_of_each_named_place(tmp_path: Path) -> None:
    places: dict[str, int] = {"toc": 2, "h1": 3, "h12": 6, "h13": 6}
    assert (
        pages_of(pdf=file_of(tmp_path=tmp_path, data=printed(places=places))) == places
    )


def test_a_name_of_a_pdf_is_read_with_its_codes(tmp_path: Path) -> None:
    """A browser writes a character that is no letter of a name as its code: #2D is a hyphen."""
    data: bytes = printed(places={"caf#C3#A9#2Dau#2Dlait": 4})
    assert pages_of(pdf=file_of(tmp_path=tmp_path, data=data)) == {"café-au-lait": 4}


@pytest.mark.parametrize(
    argnames=("broken", "said"),
    argvalues=[
        (lambda data: data.replace(b"startxref", b"startxrfe"), "startxref"),
        (lambda data: data.replace(b"xref\n0 ", b"xref\n1 "), "one table"),
        (lambda data: data.replace(b"trailer\n", b"trailers\n"), "trailer"),
        (lambda data: data.replace(b"/Dests 6 0 R", b"/Destz 6 0 R"), "/Dests"),
        (lambda data: data.replace(b"/Root 7 0 R", b"/Root 7 1 R"), "/Root"),
        (lambda data: data.replace(b"5 0 obj\n", b"5 0 jbo\n"), "object 5"),
        (
            lambda data: data.replace(b"/Kids [3 0 R 4 0 R]", b"/Kidz [3 0 R 4 0 R]"),
            "/Kids",
        ),
        (lambda data: data.replace(b"/toc [14 0 R", b"/toc [99 0 R"), "does not have"),
        (
            lambda data: data.replace(b"/toc [14 0 R /XYZ 0 841.91998 0]", b" " * 32),
            "no place",
        ),
        (
            lambda data: data.replace(b" 00000 n \n", b" 00001 n \n", 1),
            "more than once",
        ),
    ],
)
def test_a_file_written_another_way_is_refused(
    tmp_path: Path, broken: Callable[[bytes], bytes], said: str
) -> None:
    """Nothing is guessed in a file that is not the one the browser of the build writes."""
    data: bytes = printed(places={"toc": 2})
    changed: bytes = broken(data)
    # one thing is wrong in the file: nothing moved, and its table still says where the rest is
    assert changed != data
    assert len(changed) == len(data) or said == "trailer"
    with pytest.raises(expected_exception=UnreadableError, match=said):
        pages_of(pdf=file_of(tmp_path=tmp_path, data=changed))


def test_a_row_of_the_table_is_twenty_bytes(tmp_path: Path) -> None:
    data: bytes = printed(places={"toc": 2})
    short: bytes = data.replace(b"0000000000 65535 f \n", b"0000000000 65535 f\n")
    with pytest.raises(expected_exception=UnreadableError, match="row 0"):
        pages_of(pdf=file_of(tmp_path=tmp_path, data=short))


def test_a_string_of_a_description_is_written_for_a_reader_of_pdfs() -> None:
    assert text(value="Git Cheat Sheet") == b"(Git Cheat Sheet)"
    # what would close the string, or escape what follows, is escaped
    assert text(value=r"a (b) \ c") == rb"(a \(b\) \\ c)"
    # a string of another alphabet is UTF-16, after its mark
    assert text(value="Git — è") == b"<FEFF004700690074002020140020" + b"00E8>"
    assert (
        bytes.fromhex(text(value="Шпаргалка")[1:-1].decode()).decode(encoding="utf-16")
        == "Шпаргалка"
    )


def test_the_description_of_a_pdf_is_written_again(tmp_path: Path) -> None:
    places: dict[str, int] = {"toc": 2, "h1": 3, "h2": 5}
    pdf: Path = file_of(tmp_path=tmp_path, data=printed(places=places))
    entries: dict[str, str] = {
        "Title": "Шпаргалка по Git",
        "Author": "Git Cheat Sheet",
        "Subject": "From the first commit (to history surgery)",
        "Keywords": "Git, Branches",
        "Creator": "git-cheat-sheet v9.9.9",
    }
    describe(pdf=pdf, entries=entries, date="2026-12-31")
    data: bytes = pdf.read_bytes()
    table = table_of(data=data)
    start: int = table.offsets[1]
    description: bytes = data[start : data.index(b"\nendobj\n", start)]
    assert description == (
        b"1 0 obj\n<</Title " + text(value="Шпаргалка по Git") + b"\n"
        b"/Author (Git Cheat Sheet)\n"
        b"/Subject (From the first commit \\(to history surgery\\))\n"
        b"/Keywords (Git, Branches)\n"
        b"/Creator (git-cheat-sheet v9.9.9)\n"
        b"/Producer (Skia/PDF m1)\n"
        b"/CreationDate (D:20261231000000Z)\n"
        b"/ModDate (D:20261231000000Z)>>"
    )
    # the name of the browser and the time of the print are gone from the file
    assert b"Mozilla" not in data
    assert b"D:20260101120000" not in data
    # every object is where the table says, and the file says the same places
    for number, offset in table.offsets.items():
        assert data.startswith(b"%d 0 obj\n" % number, offset)
    assert pages_of(pdf=pdf) == places
    # a row of an object that is not in use is kept as it is
    assert data.count(b"0000000000 00001 f \n") == printed(places=places).count(
        b"0000000000 00001 f \n"
    )
    # written a second time, the file does not change: a description has nothing of its build
    describe(pdf=pdf, entries=entries, date="2026-12-31")
    assert pdf.read_bytes() == data


def test_a_description_without_a_producer_is_written(tmp_path: Path) -> None:
    data: bytes = printed(places={"toc": 2}).replace(b"/Producer (Skia/PDF m1)\n", b"")
    # the objects after the description moved: the file is written again from its objects
    objects: dict[int, bytes] = {
        int(found[1]): found[2]
        for found in re.finditer(
            pattern=rb"(?s)(\d+) 0 obj\n(.*?)\nendobj\n", string=data
        )
    }
    pdf: Path = file_of(tmp_path=tmp_path, data=written(objects=objects, root=7))
    describe(pdf=pdf, entries={"Title": "T"}, date="2026-12-31")
    assert b"/Producer" not in pdf.read_bytes()
    assert b"<</Title (T)\n/CreationDate (D:20261231000000Z)" in pdf.read_bytes()


# --------------------------------------------------------------------------- the page a PDF is printed from


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_cover_is_the_top_of_a_page_of_the_website(language: Language) -> None:
    page: str = print_html(meta=meta(language=language))
    cover: str = page[page.index('<section class="cover">') : page.index("</section>")]
    website: str = screen_html(meta=meta(language=language))
    labels: dict[str, str] = language.labels
    title: str = meta(language=language).title
    # its title, its sentence, its history and its line of version are the ones of the website
    assert f'<h1 class="cover-title">{title}</h1>' in cover
    sentence: re.Match[str] | None = re.search(
        pattern=r'<p class="lead">(.*?)</p>', string=website
    )
    assert sentence
    assert f'<p class="cover-tagline">{sentence[1]}</p>' in cover
    assert history() in cover
    assert history() in website
    line: re.Match[str] | None = re.search(
        pattern=r'<p class="meta">(.*?)</p>', string=website
    )
    assert line
    assert f'<p class="cover-meta">{line[1]}</p>' in cover
    assert f"Git {GIT_VERSION}" in line[1]
    # its bar: the mark and the title, then each language as a link to its PDF on the website
    assert f'<span class="cover-brand">{build.MARK}{title}</span>' in cover
    for other in LANGUAGES:
        current: str = ' aria-current="page"' if other is language else ""
        assert (
            f'<a href="{SITE_URL}downloads/{other.pdf_name}" hreflang="{other.code}"'
            f' lang="{other.code}"{current}>{other.name}</a>'
        ) in cover
    assert cover.count('aria-current="page"') == 1
    # what to do next: read it online, in its language, or open its source
    online: str = f"{SITE_URL}{site_path(language=language)}"
    assert f'<a href="{online}">{labels["online"]}{build.ARROW_RIGHT}</a>' in cover
    assert f'<a href="{REPO_URL}">{labels["source"]}{build.ARROW_RIGHT}</a>' in cover
    # its foot: the licence, and the address of the website for a reader of paper
    assert f'<a href="{LICENSE_URL}">{labels["license"]}</a>' in cover
    shown: str = online.removeprefix("https://").rstrip("/")
    assert f'<a href="{online}">{shown}</a>' in cover
    assert "/" in shown
    assert not shown.endswith("/")


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_contents_of_a_pdf_are_those_of_the_website(language: Language) -> None:
    """A commit graph, as beside a page of the website: one line, a commit for each chapter."""
    document: Document = document_for(language=language)
    page: str = print_html(meta=meta(language=language))
    contents: str = page[page.index('<nav class="toc"') :]
    contents = contents[: contents.index("</nav>")]
    # the lists of the chapters stand in one block, which the style sheet cuts in two columns
    block: str = contents[contents.index('<div class="toc-list">') :]
    assert block.count("<ol>") == block.count("</ol>") > 0
    assert block.rstrip().endswith("</ol>\n</div>")
    # its titles are the ones of the contents of the website: no emoji before one
    in_contents = r'<span class="t">(.*?)</span>'
    titles: list[str] = re.findall(pattern=in_contents, string=block)
    website: str = screen_html(meta=meta(language=language))
    assert titles == re.findall(pattern=in_contents, string=website)
    assert len(titles) == len(document.toc()) - 1
    assert all(title[0].isalnum() or title[0] == "." for title in titles)


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_every_link_of_a_pdf_leads_somewhere(language: Language) -> None:
    page: str = print_html(meta=meta(language=language))
    body: str = page[page.index("<body") :]
    links: list[str] = re.findall(pattern=r'<a\b[^>]*\bhref="([^"]*)"', string=body)
    inside: list[str] = [link for link in links if link.startswith("#")]
    outside: list[str] = [link for link in links if not link.startswith("#")]
    assert len(inside) + len(outside) == len(links) > 0
    # a link to a place of the file: a heading, or the contents, has that name
    names: list[str] = re.findall(pattern=r'\bid="([^"]*)"', string=body)
    assert len(names) == len(set(names))
    assert not [
        link for link in inside if unquote(string=link.removeprefix("#")) not in names
    ]
    assert CONTENTS_ID in names
    # a link out of the file is a whole address
    assert not [link for link in outside if not link.startswith("https://")]
    # a link to the website: a page it has, or a heading of one of its pages
    pages: dict[str, str] = chapter_pages(meta=meta(language=language))
    website: dict[str, str] = {
        f"{SITE_URL}{site_path(language=language)}": screen_html(
            meta=meta(language=language)
        ),
        **{
            f"{SITE_URL}{site_path(language=language, address=address)}": text_of_page
            for address, text_of_page in pages.items()
        },
    }
    files: set[str] = {f"{SITE_URL}downloads/{other.pdf_name}" for other in LANGUAGES}
    to_website: list[str] = [link for link in outside if link.startswith(SITE_URL)]
    assert len(to_website) > len(pages)
    for link in to_website:
        if link in files:
            continue
        address, _, place = link.partition("#")
        assert address in website, link
        if place:
            assert f'id="{unquote(string=place)}"' in website[address], link


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_chapter_of_a_pdf_leads_to_the_website_and_back_to_the_contents(
    language: Language,
) -> None:
    document: Document = document_for(language=language)
    content: str = print_text(document=document, language=language)
    label: str = language.labels["contents"]
    # the way back holds no text: the outline of a PDF lists the titles, and reads this one alone
    back: str = f'<a class="up" href="#{CONTENTS_ID}" data-label="{label}" aria-label="{label}"></a>'
    assert content.count(back) == len(document.toc())
    assert ".content .up::before" in PRINT
    assert 'content: attr(data-label) " ↑";' in PRINT
    root: str = f"{SITE_URL}{site_path(language=language)}"
    *chapters, (guide, appendix) = chapters_at(document=document).items()
    for address, chapter in chapters:
        heading = chapter.heading
        start, space, last = title_of(heading=heading).rpartition(" ")
        assert (
            f'<h2 id="{heading.anchor}" data-num="{heading.number}">{back}'
            f'<a href="{root}{address}/">{start}{space}'
            f'<span class="end">{last}{build.ARROW_RIGHT}</span></a></h2>'
        ) in content
    # the appendix is one page of the website: its title leads there, a chapter of it to its place
    assert re.search(
        pattern=(
            rf'<h1 class="part-title" id="{re.escape(pattern=appendix.heading.anchor)}">'
            rf'<span class="part-label">[^<]+</span>{re.escape(pattern=back)}'
            rf'<a href="{re.escape(pattern=root + guide)}/">'
        ),
        string=content,
    )
    assert len(appendix.sections) > 0
    for section in appendix.sections:
        assert (
            f'<h2 id="{section.anchor}" data-num="{section.number}">{back}'
            f'<a href="{root}{guide}/#{quote(string=section.anchor)}">'
        ) in content
    # no title starts with an emoji, as on the website
    titles: list[str] = re.findall(
        pattern=r"<h[1-6]\b[^>]*>(?:<span[^>]*>[^<]*</span>)?(?:<a[^>]*>(?:</a>)?)*([^<])",
        string=content,
    )
    assert len(titles) > len(document.toc())
    assert not [first for first in titles if not (first.isalnum() or first in ".`")]


def test_a_heading_named_as_the_contents_is_refused(tmp_path: Path) -> None:
    """A way back would lead to that heading, and not to the contents."""
    source: Path = tmp_path / "sheet.md"
    source.write_text(
        data="<!-- start:content -->\n## Toc\n\nA word.\n<!-- end:content -->\n",
        encoding="utf-8",
    )
    document = Document(labels=LANGUAGES[0].labels)
    document.add(source=source)
    assert document.anchors() == [CONTENTS_ID]
    with pytest.raises(expected_exception=ValueError, match="anchor of the contents"):
        print_text(document=document, language=LANGUAGES[0])


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_place_of_a_pdf_has_a_short_name(language: Language) -> None:
    """A PDF names a place with the anchor of its heading, in at most 127 bytes.

    A browser writes a letter of a Cyrillic anchor in twelve bytes: the names of the Russian and
    the Ukrainian files were too long, and a reader of PDFs said so.
    """
    document: Document = document_for(language=language)
    ids: dict[str, str] = short_ids(document=document)
    assert list(ids) == document.anchors()
    assert len(set(ids.values())) == len(ids) > len(document.toc())
    assert all(re.fullmatch(pattern=r"h\d+", string=short) for short in ids.values())
    assert CONTENTS_ID not in ids.values()
    page: str = print_html(meta=meta(language=language))
    names: list[str] = re.findall(pattern=r'\bid="([^"]*)"', string=page)
    assert sorted(names) == sorted([CONTENTS_ID, *ids.values()])
    # as a browser writes it in a file: each byte of what is not a letter of a name, six bytes
    longest: int = max(len(quote(string=name)) * 2 for name in names)
    assert longest <= NAME_LIMIT
    if language.code in {"ru", "uk"}:
        assert max(len(quote(string=anchor)) for anchor in ids) > NAME_LIMIT


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_the_contents_of_a_pdf_give_the_page_of_each_chapter(
    language: Language,
) -> None:
    document: Document = document_for(language=language)
    ids: dict[str, str] = short_ids(document=document)
    pages: dict[str, int] = {
        heading.anchor: 3 + 2 * rank for rank, heading in enumerate(document.toc())
    }
    page: str = print_html(meta=meta(language=language), pages=pages)
    contents: str = page[page.index(f'<nav class="toc" id="{CONTENTS_ID}">') :]
    contents = contents[: contents.index("</nav>")]
    lines: list[tuple[str, str]] = re.findall(
        pattern=r'<a href="#([^"]+)">.*?<span class="page">(\d+)</span></a>',
        string=contents,
    )
    assert lines == [
        (ids[heading.anchor], str(pages[heading.anchor])) for heading in document.toc()
    ]
    # before the chapters are laid out, a line has no page; the website never has one
    assert '<span class="page">' not in print_html(meta=meta(language=language))
    assert '<span class="page">' not in toc_items(document=document, glyphs=False)
    assert '<span class="page">' not in screen_html(meta=meta(language=language))
    # the contents keep the room of a page: a line is as long with it as without it
    assert (
        "grid-template-columns: 6.5mm 8mm minmax(0, 1fr) auto;"
        in PRINT[PRINT.index(".toc li a {") :]
    )


def test_the_foot_of_a_page_takes_the_palette() -> None:
    assert MARGIN_TEXT == "color: var(--muted); font: 500 7.2pt var(--font-sans);"
    page: str = print_html(meta=meta(language=LANGUAGES[0]))
    assert page.count(MARGIN_TEXT) == 2
    assert '@bottom-right { content: counter(page) " / " counter(pages); ' in page
    # the cover has no foot
    assert "@page :first {\n  margin: 0;" in page


def test_the_style_of_a_pdf_writes_no_colour_of_its_own() -> None:
    """Each colour of a PDF is one of the palette: the mask of the history alone names a colour,
    the black that shows what it masks."""
    colours: list[str] = re.findall(
        pattern=r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(", string=PRINT
    )
    assert colours == ["#000"]
    assert "mask-image: linear-gradient(to right, transparent, #000 45%);" in PRINT


@pytest.mark.parametrize(
    argnames="language", argvalues=LANGUAGES, ids=lambda language: language.code
)
def test_a_pdf_describes_itself(language: Language) -> None:
    document: Document = document_for(language=language)
    said: dict[str, str] = description_of(
        meta=meta(language=language), document=document
    )
    assert list(said) == ["Title", "Author", "Subject", "Keywords", "Creator"]
    assert said["Title"] == meta(language=language).title
    assert said["Subject"] == meta(language=language).tagline
    # as on the website, the author is the project: a file names no person
    assert said["Author"] == meta(language=LANGUAGES[0]).title
    holder: re.Match[str] | None = re.search(
        pattern=r"Copyright \(c\) [\d-]+ (.+)",
        string=(ROOT / "LICENSE").read_text(encoding="utf-8"),
    )
    assert holder
    assert not [value for value in said.values() if holder[1] in value]
    # its keywords: Git, then the title of each chapter, as a reader writes it: no emoji in front,
    # no tag, and a character where the page has its entity
    chapters: list[str] = [
        html.unescape(s=title_of(heading=heading)) for heading in document.toc()
    ]
    assert said["Keywords"] == ", ".join(["Git", *chapters])
    assert len(chapters) > len(LANGUAGES)
    assert not [title for title in chapters if "<" in title or "&amp;" in title]
    assert all(title[0].isalnum() or title[0] == "." for title in chapters)
    assert said["Creator"] == f"git-cheat-sheet v9.9.9 ({REPO_URL})"


# --------------------------------------------------------------------------- the build of a PDF


def places_of(source: Path, *, moved: int = 0) -> dict[str, int]:
    """Where a browser would put each place of a page: the contents on page 2, a heading on each
    page after it."""
    names: list[str] = re.findall(
        pattern=r'\bid="(h\d+)"', string=source.read_text(encoding="utf-8")
    )
    return {CONTENTS_ID: 2} | {
        name: 3 + rank + moved for rank, name in enumerate(names)
    }


def test_a_pdf_is_printed_twice_and_described(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    language: Language = LANGUAGES[0]
    sources: list[str] = []

    def browser(chrome: str, source: Path, target: Path) -> None:
        assert chrome == "a browser"
        sources.append(source.read_text(encoding="utf-8"))
        places: dict[str, int] = places_of(source=source)
        target.write_bytes(printed(places=places, pages=max(places.values())))

    monkeypatch.setattr(target=build, name="find_chrome", value=lambda: "a browser")
    monkeypatch.setattr(target=build, name="print_pdf", value=browser)
    (pdf,) = build_pdf(
        languages=[language], out=tmp_path, release="v9.9.9", date="2026-01-01"
    )
    assert pdf == tmp_path / "pdf" / language.pdf_name
    first, second = sources
    # the first print has no page; the second one has the page the first one gave each chapter
    assert '<span class="page">' not in first
    document: Document = document_for(language=language)
    ids: dict[str, str] = short_ids(document=document)
    given: list[str] = re.findall(
        pattern=r'<a href="#(h\d+)">.*?<span class="page">(\d+)</span></a>',
        string=second,
    )
    pages: dict[str, int] = places_of(source=tmp_path / "html" / "en.html")
    assert given == [
        (ids[heading.anchor], str(pages[ids[heading.anchor]]))
        for heading in document.toc()
    ]
    # the page it was printed from stays in dist/html, with its pages
    assert (tmp_path / "html" / "en.html").read_text(encoding="utf-8") == second
    # the file is described: the project, its sentence, the day of the build
    data: bytes = pdf.read_bytes()
    assert b"/Author (Git Cheat Sheet)" in data
    assert b"/Creator (git-cheat-sheet v9.9.9 (" not in data
    assert b"/Creator (git-cheat-sheet v9.9.9 \\(" in data
    assert b"/CreationDate (D:20260101000000Z)" in data
    assert b"Mozilla" not in data


def test_a_chapter_the_contents_moved_stops_the_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The pages of the contents are the ones of the first print: the second one has to agree."""
    prints: list[Path] = []

    def browser(chrome: str, source: Path, target: Path) -> None:
        assert chrome == "a browser"
        prints.append(source)
        places: dict[str, int] = places_of(source=source, moved=len(prints) - 1)
        target.write_bytes(printed(places=places, pages=max(places.values())))

    monkeypatch.setattr(target=build, name="find_chrome", value=lambda: "a browser")
    monkeypatch.setattr(target=build, name="print_pdf", value=browser)
    with pytest.raises(
        expected_exception=SystemExit, match="not on the page its contents give"
    ):
        build_pdf(
            languages=[LANGUAGES[0]], out=tmp_path, release="v9.9.9", date="2026-01-01"
        )
    assert len(prints) == 2
