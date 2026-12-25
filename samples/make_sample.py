"""Create sample.pdf. Every company, item and amount in it is made up."""

from datetime import date, timedelta
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ITEMS = ["Desk lamp", "Paper, A4", "Office chair", "USB cable", "Whiteboard", "Notebook"]
STYLE = TableStyle([
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B8C2BE")),
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E4EDE9")),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("ALIGN", (3, 0), (-1, -1), "RIGHT"),
])


def order_rows(count: int) -> tuple[list[list[str]], int]:
    rows, total_cents = [], 0
    for index in range(count):
        quantity = index % 7 + 1
        price_cents = 450 + index * 1375
        amount = quantity * price_cents
        total_cents += amount
        rows.append([
            f"{index + 1:05d}",
            (date(2026, 1, 5) + timedelta(days=index)).isoformat(),
            ITEMS[index % len(ITEMS)],
            str(quantity),
            f"{price_cents / 100:,.2f}",
            f"{amount / 100:,.2f}",
        ])
    return rows, total_cents


def main() -> None:
    styles = getSampleStyleSheet()
    header = ["Order", "Date", "Item", "Qty", "Unit price", "Amount"]
    rows, total_cents = order_rows(45)
    orders = [header, *rows, ["Total", "", "", "", "", f"{total_cents / 100:,.2f}"]]
    refunds = [
        ["Order", "Date", "Reason", "Refund"],
        ["00004", "2026-01-20", "Damaged", "(45.75)"],
        ["00011", "2026-02-02", "Wrong item", "(142.00)"],
        ["Total", "", "", "(187.75)"],
    ]
    document = SimpleDocTemplate(str(Path(__file__).with_name("sample.pdf")), pagesize=A4,
                                 title="Sample order report", invariant=1)
    document.build([
        Paragraph("Example Trading Co. order report", styles["Title"]),
        Paragraph("Made-up data for testing.", styles["Normal"]),
        Spacer(1, 12),
        # repeatRows prints the header again on page 2, as real reports do.
        Table(orders, colWidths=[55, 75, 130, 45, 80, 90], repeatRows=1, style=STYLE),
        PageBreak(),
        Paragraph("Refunds", styles["Heading2"]),
        Table(refunds, colWidths=[55, 75, 130, 80], style=STYLE),
    ])


if __name__ == "__main__":
    main()
