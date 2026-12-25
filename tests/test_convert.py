from decimal import Decimal
from pathlib import Path

import pytest
from openpyxl import load_workbook

from pdf_tables.checks import check_totals
from pdf_tables.cli import main
from pdf_tables.extract import Table, add_raw_table, extract_tables
from pdf_tables.workbook import write_workbook

SAMPLE = Path(__file__).parent.parent / "samples" / "sample.pdf"


def test_joins_a_table_split_over_two_pages():
    orders, refunds = extract_tables(SAMPLE).tables
    assert orders.pages == [1, 2]
    assert [row[0] for row in orders.rows] == [f"{n:05d}" for n in range(1, 46)]
    assert refunds.pages == [3]


def test_does_not_join_after_a_total():
    tables: list[Table] = []
    add_raw_table(tables, [["Item", "Amount"], ["A", "1"], ["Total", "1"]], 1)
    add_raw_table(tables, [["Item", "Amount"], ["B", "2"], ["Total", "2"]], 2)
    assert [len(table.rows) for table in tables] == [1, 1]


def test_writes_workbook_with_matching_totals(tmp_path):
    output = tmp_path / "out.xlsx"
    assert main([str(SAMPLE), "-o", str(output)]) == 0

    workbook = load_workbook(output)
    assert workbook.sheetnames == ["Table 1", "Table 2", "Checks"]
    assert workbook["Table 1"]["A2"].value == "00001"
    assert workbook["Table 1"]["F47"].value == "=SUM(F2:F46)"
    assert workbook["Table 1"]["E4"].number_format == "#,##0.00"
    assert workbook["Table 1"]["D4"].number_format == "#,##0"
    assert workbook["Table 2"]["D2"].value == pytest.approx(-45.75)
    assert [row[4] for row in workbook["Checks"].values][1:] == ["Match", "Match"]


def test_reports_a_total_that_does_not_match():
    table = Table(["Item", "Amount"], [["A", Decimal("10")]], ["Total", Decimal("11")], [1])
    [check] = check_totals([table])
    assert not check.matches
    assert check.calculated == 10


def test_pdf_text_never_becomes_a_formula(tmp_path):
    output = tmp_path / "out.xlsx"
    write_workbook([Table(["=A1"], [["=1+1"]], None, [1])], [], output)
    sheet = load_workbook(output)["Table 1"]
    assert sheet["A1"].data_type == "s"
    assert sheet["A2"].data_type == "s"


def test_missing_file_gives_an_error(tmp_path, capsys):
    assert main([str(tmp_path / "missing.pdf")]) == 2
    assert "File not found" in capsys.readouterr().err
