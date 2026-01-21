import os
import pandas as pd

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

REPORT_COLS = ["name", "contact", "purpose", "added_by", "entry_time", "exit_time"]


def export_excel(df: pd.DataFrame, path: str):
    df[REPORT_COLS].to_excel(path, index=False)


def export_pdf(df: pd.DataFrame, path: str, title="Visitor Report"):
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(path, pagesize=A4)
    elements = []

    elements.append(Paragraph(f"<b>{title}</b>", styles["Title"]))
    elements.append(Spacer(1, 12))

    data = [["Name", "Contact", "Purpose", "Added By", "Entry Time", "Exit Time"]]

    for _, r in df[REPORT_COLS].iterrows():
        data.append([
            str(r["name"]),
            str(r["contact"]),
            str(r["purpose"]),
            str(r["added_by"]),
            str(r["entry_time"]),
            str(r["exit_time"]),
        ])

    table = Table(data, colWidths=[85, 70, 140, 70, 90, 90])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.lightyellow]),
    ]))

    elements.append(table)
    doc.build(elements)


def open_for_print(pdf_path: str):
    os.startfile(pdf_path)  # Windows: open default pdf viewer then Ctrl+P
