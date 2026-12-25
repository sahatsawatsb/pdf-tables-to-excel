import argparse
import sys
from pathlib import Path

from pdf_tables.checks import check_totals
from pdf_tables.extract import extract_tables
from pdf_tables.workbook import write_workbook


def main(argv: list[str] | None = None) -> int:
    """Return 0 when all is well, 1 when a total differs, 2 when nothing was written."""
    parser = argparse.ArgumentParser(
        prog="pdf_tables", description="Turn the tables in a PDF into a checked Excel workbook."
    )
    parser.add_argument("pdf", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="default: the PDF name with .xlsx")
    args = parser.parse_args(argv)

    if not args.pdf.is_file():
        print(f"File not found: {args.pdf}", file=sys.stderr)
        return 2

    extraction = extract_tables(args.pdf)
    if extraction.pages_without_text:
        pages = ", ".join(map(str, extraction.pages_without_text))
        print(f"No text on page {pages}. If it is a scan, run OCR first.", file=sys.stderr)
    if not extraction.tables:
        print("No tables found, so no file was written.", file=sys.stderr)
        return 2

    checks = check_totals(extraction.tables)
    output = args.output or args.pdf.with_suffix(".xlsx")
    write_workbook(extraction.tables, checks, output)

    for number, table in enumerate(extraction.tables, start=1):
        pages = ", ".join(map(str, table.pages))
        print(f"Table {number}: {len(table.rows)} rows from page {pages}")
    for check in checks:
        result = "match" if check.matches else f"DIFFERENT, PDF says {check.printed:,}"
        print(f"Table {check.table_number}, {check.column}: {check.calculated:,} ({result})")
    print(f"Saved {output}")
    return 0 if all(check.matches for check in checks) else 1
