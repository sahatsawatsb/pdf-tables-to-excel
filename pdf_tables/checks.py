"""Compare the extracted rows with the totals printed in the PDF."""

from dataclasses import dataclass
from decimal import Decimal

from pdf_tables.extract import Table


@dataclass
class TotalCheck:
    table_number: int
    column: str
    printed: Decimal
    calculated: Decimal

    @property
    def matches(self) -> bool:
        return self.printed == self.calculated


def check_totals(tables: list[Table]) -> list[TotalCheck]:
    checks = []
    for table_number, table in enumerate(tables, start=1):
        for index, printed in enumerate(table.total or []):
            if not isinstance(printed, Decimal):
                continue
            numbers = [row[index] for row in table.rows if isinstance(row[index], Decimal)]
            checks.append(
                TotalCheck(table_number, table.header[index], printed, sum(numbers, Decimal(0)))
            )
    return checks
