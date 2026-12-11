
import pandas as pd
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet


def generate_pdf_report(billing, expenses):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    elements = []

    total_billed = billing["Bill_Amount"].sum()
    total_paid = billing["Paid_Amount"].sum()
    total_expenses = expenses["Amount"].sum()
    pending = total_billed - total_paid

    elements.append(
        Paragraph("CareFinance-AI Financial Report", styles["Title"])
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph("Hospital Financial Summary", styles["Heading2"])
    )

    summary = [
        ["Financial Metric", "Amount (INR)"],
        ["Total Billed", f"Rs. {total_billed:,.2f}"],
        ["Total Collected", f"Rs. {total_paid:,.2f}"],
        ["Pending Payments", f"Rs. {pending:,.2f}"],
        ["Total Expenses", f"Rs. {total_expenses:,.2f}"],
        ["Collected Revenue - Expenses",
         f"Rs. {total_paid - total_expenses:,.2f}"]
    ]

    table = Table(summary, colWidths=[260, 180])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#183153")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    elements.append(table)
    elements.append(Spacer(1, 25))

    elements.append(
        Paragraph("Department Expense Summary", styles["Heading2"])
    )

    if not expenses.empty:
        department_summary = expenses.groupby(
            "Department"
        )["Amount"].sum().reset_index()

        department_summary.columns = [
            "Department", "Total Expenses"
        ]

        department_summary["Total Expenses"] = (
            department_summary["Total Expenses"]
            .map(lambda x: f"Rs. {x:,.2f}")
        )

        department_data = [
            department_summary.columns.tolist()
        ] + department_summary.values.tolist()

        department_table = Table(
            department_data,
            colWidths=[260, 180]
        )

        department_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#183153")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8)
        ]))

        elements.append(department_table)

    document.build(elements)

    buffer.seek(0)

    return buffer.getvalue()
