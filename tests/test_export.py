import openpyxl

from src.classify import build_model
from src.export import build_queue, export_to_excel
from src.generate_data import generate_tickets


def test_excel_has_one_sheet_per_priority(tmp_path):
    data = generate_tickets()
    model = build_model().fit(data["texte"], data["categorie_vraie"])
    export_to_excel(build_queue(data, model), tmp_path / "queue.xlsx")

    book = openpyxl.load_workbook(tmp_path / "queue.xlsx")
    assert book.sheetnames == ["Haute", "Normale", "Basse"]
    assert sum(sheet.max_row - 1 for sheet in book) == 300
    for sheet in book:
        rows = list(sheet.iter_rows(min_row=2, values_only=True))
        assert {row[5] for row in rows} == {sheet.title.lower()}  # column F = priority
        assert [row[1] for row in rows] == sorted(row[1] for row in rows)  # oldest first
