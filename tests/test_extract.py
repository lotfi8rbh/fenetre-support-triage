import pytest

from src.extract import extract_all_order_numbers, extract_order_number
from src.generate_data import generate_tickets


@pytest.mark.parametrize("text, expected", [
    ("Ma commande FE-2026-12345 est en retard", "FE-2026-12345"),   # present
    ("Quelle est la valeur Uw ?", None),                            # absent
    ("commande fe-2026-12345 svp", "FE-2026-12345"),                # lowercase
    ("Réf. FE 2026 12345.", "FE-2026-12345"),                       # spaces
    ("FE-2026-11111 et FE-2026-22222", "FE-2026-11111"),            # two numbers: the first
    ("FE-2026-123456", None),                                       # too many digits
])
def test_extract_order_number(text, expected):
    assert extract_order_number(text) == expected


def test_all_numbers_are_available():
    text = "FE-2026-11111, FE-2026-22222 et encore fe 2026 11111"
    assert extract_all_order_numbers(text) == ["FE-2026-11111", "FE-2026-22222"]


def test_every_synthetic_ticket():
    data = generate_tickets()
    found = [extract_order_number(text) or "" for text in data["texte"]]
    assert found == data["numero_commande"].tolist()
