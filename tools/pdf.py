"""Read and complete a PDF the browser printed, without a PDF library.

Chrome writes a PDF the plain way (PDF 1.4): objects one after the other, then a table that says
where each one starts. Two things are done on such a file:

- pages_of(): the page each named place of the file is on. The contents of a PDF give the page of
  each chapter, and only the printed file knows it;
- describe(): the description of the document, written again. A browser gives a title, its own
  name and the time of the print. The build gives the author, the subject and the keywords, names
  the cheat sheet as what made the file, and dates it from the commit: nothing in the file tells
  the day or the hour of its build.

A file written another way is refused, with what was expected: nothing is guessed.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

# the end of a file: where its table starts
END: re.Pattern[bytes] = re.compile(pattern=rb"startxref\n(?P<start>\d+)\n%%EOF\n?\Z")
# the table: a row of 20 bytes for each object, from object 0, then what the file is made of
TABLE: re.Pattern[bytes] = re.compile(pattern=rb"xref\n0 (?P<count>\d+)\n")
ROW: re.Pattern[bytes] = re.compile(
    pattern=rb"(?P<offset>\d{10}) (?P<generation>\d{5}) (?P<kind>[nf]) \n"
)
ROW_SIZE = 20
TRAILER: re.Pattern[bytes] = re.compile(
    pattern=rb"trailer\n(?P<entries><<.*?>>)\n", flags=re.DOTALL
)
# a named place: its name, then the page it is on
PLACE: re.Pattern[bytes] = re.compile(
    pattern=rb"/(?P<name>[^\s/\[\]<>()]+) \[(?P<page>\d+) 0 R"
)
PRODUCER: re.Pattern[bytes] = re.compile(
    pattern=rb"/Producer (?P<name>\((?:[^()\\]|\\.)*\))"
)
# a character of a name written as its code, #2D
CODE: re.Pattern[bytes] = re.compile(pattern=rb"#(?P<hex>[0-9A-Fa-f]{2})")


class UnreadableError(ValueError):
    """A PDF that is not written the way the browser of the build writes one."""


@dataclass(frozen=True)
class Table:
    """Where the objects of a file are: the start of the table, of its rows, and of each object."""

    start: int
    rows: int
    count: int
    offsets: dict[int, int]
    trailer: bytes


def table_of(data: bytes) -> Table:
    end: re.Match[bytes] | None = END.search(string=data)
    if not end:
        raise UnreadableError(
            "the file does not end with the place of its table (startxref)"
        )
    start = int(end["start"])
    head: re.Match[bytes] | None = TABLE.match(string=data, pos=start)
    if not head:
        raise UnreadableError(
            "the table of the file is not one table from object 0 (xref)"
        )
    rows: int = head.end()
    count = int(head["count"])
    offsets: dict[int, int] = {}
    for number in range(count):
        row: re.Match[bytes] | None = ROW.match(
            string=data, pos=rows + number * ROW_SIZE
        )
        if not row:
            raise UnreadableError(
                f"row {number} of the table is not 20 bytes of an offset"
            )
        if row["kind"] == b"n":
            if row["generation"] != b"00000":
                raise UnreadableError(f"object {number} was written more than once")
            offsets[number] = int(row["offset"])
    trailer: re.Match[bytes] | None = TRAILER.match(
        string=data, pos=rows + count * ROW_SIZE
    )
    if not trailer:
        raise UnreadableError("no trailer follows the table")
    return Table(
        start=start, rows=rows, count=count, offsets=offsets, trailer=trailer["entries"]
    )


def opening(number: int) -> bytes:
    return b"%d 0 obj\n" % number


def span(data: bytes, table: Table, number: int) -> tuple[int, int]:
    """Where an object without a stream starts, and where the next thing of the file does."""
    start: int | None = table.offsets.get(number)
    if start is None or not data.startswith(opening(number=number), start):
        raise UnreadableError(f"object {number} is not where the table says")
    close = b"\nendobj\n"
    return start, data.index(close, start) + len(close)


def body(data: bytes, table: Table, number: int) -> bytes:
    start, end = span(data=data, table=table, number=number)
    return data[start + len(opening(number=number)) : end - len(b"\nendobj\n")]


def reference(entries: bytes, key: bytes) -> int:
    """The object an entry of a dictionary leads to: `/Key 12 0 R`."""
    found: re.Match[bytes] | None = re.search(
        pattern=rb"/" + key + rb" (\d+) 0 R", string=entries
    )
    if not found:
        raise UnreadableError(f"no /{key.decode()} leads to an object")
    return int(found[1])


def page_order(data: bytes, table: Table, node: int) -> list[int]:
    """The pages under a node of the tree of pages, in the order they are read."""
    entries: bytes = body(data=data, table=table, number=node)
    if b"/Type /Pages" not in entries:
        return [node]
    kids: re.Match[bytes] | None = re.search(
        pattern=rb"/Kids \[([^\]]*)\]", string=entries
    )
    if not kids:
        raise UnreadableError(f"node {node} of the tree of pages has no /Kids")
    return [
        page
        for kid in re.findall(pattern=rb"(\d+) 0 R", string=kids[1])
        for page in page_order(data=data, table=table, node=int(kid))
    ]


def pages_of(pdf: Path) -> dict[str, int]:
    """The page of each named place of a PDF, from 1: a place is what a link of the file leads to."""
    data: bytes = pdf.read_bytes()
    table: Table = table_of(data=data)
    catalog: bytes = body(
        data=data, table=table, number=reference(entries=table.trailer, key=b"Root")
    )
    order: list[int] = page_order(
        data=data, table=table, node=reference(entries=catalog, key=b"Pages")
    )
    places: bytes = body(
        data=data, table=table, number=reference(entries=catalog, key=b"Dests")
    )
    pages: dict[str, int] = {}
    for place in PLACE.finditer(string=places):
        name: str = CODE.sub(
            repl=lambda code: bytes([int(code["hex"], 16)]), string=place["name"]
        ).decode(encoding="utf-8")
        if int(place["page"]) not in order:
            raise UnreadableError(
                f"the place «{name}» is on a page the file does not have"
            )
        pages[name] = order.index(int(place["page"])) + 1
    if not pages:
        raise UnreadableError("the file names no place")
    return pages


def text(value: str) -> bytes:
    """A string of a description: as it is when it is ASCII, else UTF-16 with its mark, in hexadecimal."""
    if value.isascii() and value.isprintable():
        return (
            b"("
            + re.sub(pattern=rb"([\\()])", repl=rb"\\\1", string=value.encode())
            + b")"
        )
    return (
        b"<"
        + (b"\xfe\xff" + value.encode(encoding="utf-16-be")).hex().upper().encode()
        + b">"
    )


def describe(pdf: Path, *, entries: dict[str, str], date: str) -> None:
    """Write the description of a PDF again: the entries given, what printed it, and one date.

    The entries are the ones of a description: Title, Author, Subject, Keywords, Creator. The date
    is a day (2026-12-31), for the creation and the last change. The object of the description is
    replaced where it stands; every object after it moves, and the table says so.
    """
    data: bytes = pdf.read_bytes()
    table: Table = table_of(data=data)
    number: int = reference(entries=table.trailer, key=b"Info")
    start, end = span(data=data, table=table, number=number)
    written: list[bytes] = [
        b"/" + key.encode() + b" " + text(value=value) for key, value in entries.items()
    ]
    if producer := PRODUCER.search(string=data, pos=start, endpos=end):
        written.append(b"/Producer " + producer["name"])
    day: bytes = text(value=f"D:{date.replace('-', '')}000000Z")
    written += [b"/CreationDate " + day, b"/ModDate " + day]
    described: bytes = (
        opening(number=number) + b"<<" + b"\n".join(written) + b">>\nendobj\n"
    )
    moved: int = len(described) - (end - start)
    rows: list[bytes] = []
    for other in range(table.count):
        offset: int = table.offsets.get(other, -1)
        if offset < 0:
            # a row of an object that is not in use is kept as it is
            at: int = table.rows + other * ROW_SIZE
            rows.append(data[at : at + ROW_SIZE])
            continue
        rows.append(b"%010d 00000 n \n" % (offset + (moved if offset > start else 0)))
    after: int = table.rows + table.count * ROW_SIZE
    result: bytes = (
        data[:start]
        + described
        + data[end : table.rows]
        + b"".join(rows)
        + END.sub(
            repl=b"startxref\n%d\n%%%%EOF\n" % (table.start + moved),
            string=data[after:],
        )
    )
    # what was written is read again: every object is where the table says
    again: Table = table_of(data=result)
    for other, offset in again.offsets.items():
        if not result.startswith(opening(number=other), offset):
            raise UnreadableError(
                f"after the description, object {other} is not where the table says"
            )
    pdf.write_bytes(result)
