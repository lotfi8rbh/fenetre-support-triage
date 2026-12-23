"""Sort the tickets by priority and export them to Excel (one sheet per priority).

Run: python -m src.export
"""
from io import BytesIO

import pandas as pd
from openpyxl.styles import Alignment, Font

from src.classify import DATA_FILE, load_or_train
from src.extract import extract_order_number
from src.priority import PRIORITIES, get_priority

COLUMN_WIDTHS = {"ticket_id": 10, "date": 12, "canal": 11, "pays": 7,
                 "categorie": 28, "priorite": 10, "numero_commande": 18, "texte": 90}


def build_queue(tickets, model):
    """Add the predicted category, priority and order number; urgent and oldest first."""
    queue = tickets[["ticket_id", "date", "canal", "pays", "texte"]].copy()
    queue["categorie"] = model.predict(queue["texte"])
    # Categorical = pandas sorts haute < normale < basse instead of A-Z.
    queue["priorite"] = pd.Categorical(queue["texte"].map(get_priority), PRIORITIES, ordered=True)
    queue["numero_commande"] = [extract_order_number(text) or "" for text in queue["texte"]]
    return queue.sort_values(["priorite", "date"])[list(COLUMN_WIDTHS)]


def format_sheet(sheet):
    """Make a sheet easy to read: bold header, filter, column widths."""
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for cell, width in zip(sheet[1], COLUMN_WIDTHS.values()):
        cell.font = Font(bold=True)
        sheet.column_dimensions[cell.column_letter].width = width
    for cell in sheet["H"]:  # column H = customer text
        cell.alignment = Alignment(wrap_text=True, vertical="top")


def export_to_excel(queue, target):
    """Write one sheet per priority. Target: a file path or a memory buffer."""
    with pd.ExcelWriter(target, engine="openpyxl") as writer:
        for priority in PRIORITIES:
            rows = queue[queue["priorite"] == priority]
            rows.to_excel(writer, sheet_name=priority.capitalize(), index=False)
            format_sheet(writer.sheets[priority.capitalize()])


def excel_bytes(queue):
    """Return the Excel file as bytes, for the download button of the app."""
    buffer = BytesIO()
    export_to_excel(queue, buffer)
    return buffer.getvalue()


if __name__ == "__main__":
    output = DATA_FILE.parent / "synthetic_queue.xlsx"
    export_to_excel(build_queue(pd.read_csv(DATA_FILE), load_or_train()["model"]), output)
    print(f"Queue exported to {output}")
