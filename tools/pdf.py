"""Read a PDF the browser printed, without a PDF library.

Chrome writes a PDF the plain way (PDF 1.4): objects one after the other, then a table that says
where each one starts. pages_of() gives the page each named place of such a file is on: the contents
of a PDF give the page of each chapter, and only the printed file knows it.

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
