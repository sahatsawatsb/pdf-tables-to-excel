"""Write the tables to Excel: one sheet per table, plus a sheet of checks."""

from datetime import date
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook
from openpyxl.cell import Cell
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from pdf_tables.checks import TotalCheck
from pdf_tables.extract import Table
from pdf_tables.values import CellValue

HEADER_FILL = PatternFill("solid", fgColor="1F6F54")
HEADER_FONT = Font(name="Calibri", bold=True, color="FFFFFF")
MISMATCH_FILL = PatternFill("solid", fgColor="F8D0CC")
MAX_COLUMN_WIDTH = 50


def write_value(cell: Cell, value: CellValue) -> None:
    cell.value = value
    if isinstance(value, str):
        # Text from the PDF must never run as a formula, even if it starts with "=".
        cell.data_type = "s"
    elif isinstance(value, Decimal):
        # Show as many decimals as the PDF does: 32.00 stays 32.00, and 7 stays 7.
        decimals = -value.as_tuple().exponent
        cell.number_format = "#,##0" + ("." + "0" * decimals if decimals else "")
    elif isinstance(value, date):
        cell.number_format = "yyyy-mm-dd"
        cell.alignment = Alignment(horizontal="left")


def write_header(sheet: Worksheet, header: list[str]) -> None:
    for column, title in enumerate(header, start=1):
        cell = sheet.cell(row=1, column=column)
        write_value(cell, title)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center")
    sheet.freeze_panes = "A2"


def fit_columns(sheet: Worksheet) -> None:
    for index, column in enumerate(sheet.iter_cols(), start=1):
        texts = [f"{c.value:,.2f}" if isinstance(c.value, Decimal) else str(c.value or "")
                 for c in column if c.data_type != "f"]
        width = max(map(len, texts), default=0) + 3
        sheet.column_dimensions[get_column_letter(index)].width = min(width, MAX_COLUMN_WIDTH)


def write_table(sheet: Worksheet, table: Table) -> None:
    write_header(sheet, table.header)
    for row_number, row in enumerate(table.rows, start=2):
        for column, value in enumerate(row, start=1):
            write_value(sheet.cell(row=row_number, column=column), value)

    if table.total:
        last_row = len(table.rows) + 1
        for column, value in enumerate(table.total, start=1):
            cell = sheet.cell(row=last_row + 1, column=column)
            write_value(cell, value)
            if isinstance(value, Decimal) and table.rows:
                letter = get_column_letter(column)
                cell.value = f"=SUM({letter}2:{letter}{last_row})"
            cell.font = Font(name="Calibri", bold=True)
    fit_columns(sheet)


def write_checks(sheet: Worksheet, checks: list[TotalCheck]) -> None:
    write_header(sheet, ["Sheet", "Column", "Total in PDF", "Sum of rows", "Result"])
    for row_number, check in enumerate(checks, start=2):
        values = [
            f"Table {check.table_number}",
            check.column,
            check.printed,
            check.calculated,
            "Match" if check.matches else "Different",
        ]
        for column, value in enumerate(values, start=1):
            cell = sheet.cell(row=row_number, column=column)
            write_value(cell, value)
            if not check.matches:
                cell.fill = MISMATCH_FILL
    fit_columns(sheet)


def write_workbook(tables: list[Table], checks: list[TotalCheck], output: Path) -> None:
    workbook = Workbook()
    workbook.remove(workbook.active)
    for number, table in enumerate(tables, start=1):
        write_table(workbook.create_sheet(f"Table {number}"), table)
    write_checks(workbook.create_sheet("Checks"), checks)
    workbook.save(output)
