"""Find tables in a PDF and join the ones that continue over a page break."""

from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber

from pdf_tables.values import CellValue, parse_cell


@dataclass
class Table:
    header: list[str]
    rows: list[list[CellValue]] = field(default_factory=list)
    total: list[CellValue] | None = None
    pages: list[int] = field(default_factory=list)


@dataclass
class Extraction:
    tables: list[Table]
    pages_without_text: list[int]


def is_total_row(row: list[CellValue]) -> bool:
    first = next((value for value in row if value is not None), None)
    return isinstance(first, str) and first.rstrip(":").lower() in {"total", "grand total"}


def add_raw_table(tables: list[Table], raw: list[list[str | None]], page_number: int) -> None:
    """Add a table, or continue the last one if it has the same header and no total yet."""
    if len(raw) < 2:
        return
    header = [" ".join((cell or "").split()) for cell in raw[0]]

    previous = tables[-1] if tables else None
    continues = (
        previous is not None
        and previous.header == header
        and previous.total is None
        and previous.pages[-1] == page_number - 1
    )
    table = previous if continues else Table(header=header)
    if not continues:
        tables.append(table)
    table.pages.append(page_number)

    body = [[parse_cell(cell) for cell in raw_row] for raw_row in raw[1:]]
    if body and is_total_row(body[-1]):
        table.total = body.pop()
    table.rows.extend(row for row in body if any(value is not None for value in row))


def extract_tables(pdf_path: Path) -> Extraction:
    tables: list[Table] = []
    pages_without_text: list[int] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            if not page.chars:
                pages_without_text.append(page_number)
                continue
            for raw in page.extract_tables():
                add_raw_table(tables, raw, page_number)
    return Extraction(tables=tables, pages_without_text=pages_without_text)
