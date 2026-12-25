from datetime import date
from decimal import Decimal

import pytest

from pdf_tables.values import parse_cell


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1,234.50", Decimal("1234.50")),
        ("(99.00)", Decimal("-99.00")),
        ("-12", Decimal("-12")),
        ("$40", Decimal("40")),
        ("0.5", Decimal("0.5")),
        ("2026-03-14", date(2026, 3, 14)),
        ("14 Mar 2026", date(2026, 3, 14)),
        ("  Desk\nlamp ", "Desk lamp"),
        ("", None),
        (None, None),
    ],
)
def test_reads_value(text, expected):
    assert parse_cell(text) == expected


@pytest.mark.parametrize("text", ["00123", "1,23", "12345678901234567", "03/04/2026", "=1+1"])
def test_keeps_risky_values_as_text(text):
    assert parse_cell(text) == text
