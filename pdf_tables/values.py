"""Turn the text of a table cell into a number, a date or plain text."""

import re
from datetime import date, datetime
from decimal import Decimal

NUMBER = re.compile(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")
CURRENCY = "$€£฿"

CellValue = str | Decimal | date | None


def parse_number(text: str) -> Decimal | None:
    """Read 1,234.50, -12, $40 and (99.00). Return None for anything else.

    Codes such as 00123 are not numbers: Excel would drop the leading zeros.
    """
    body = text.strip()
    negative = False
    if body.startswith("(") and body.endswith(")"):
        negative, body = True, body[1:-1].strip()
    elif body[:1] in ("-", "\u2212"):
        negative, body = True, body[1:].strip()
    body = body.lstrip(CURRENCY).strip()

    if not NUMBER.fullmatch(body):
        return None
    if len(body) > 1 and body[0] == "0" and body[1] != ".":
        return None
    # Excel keeps 15 digits, so longer values (card or account numbers) stay text.
    if sum(char.isdigit() for char in body) > 15:
        return None

    value = Decimal(body.replace(",", ""))
    return -value if negative else value


def parse_date(text: str) -> date | None:
    """Read dates that have only one meaning: 2026-03-14 or 14 Mar 2026.

    03/04/2026 could be March or April, so it stays as text.
    """
    for pattern in ("%Y-%m-%d", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(text.strip(), pattern).date()
        except ValueError:
            continue
    return None


def parse_cell(text: str | None) -> CellValue:
    if text is None or not text.strip():
        return None
    cleaned = " ".join(text.split())
    number = parse_number(cleaned)
    if number is not None:
        return number
    return parse_date(cleaned) or cleaned
