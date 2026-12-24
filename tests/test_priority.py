import pytest

from src.priority import get_priority


@pytest.mark.parametrize("text, expected", [
    ("Le vitrage est endommagé", "haute"),
    ("La poignée est cassée", "haute"),
    ("Le poseur est sur le CHANTIER demain", "haute"),
    ("J'attends ma fenêtre depuis 5 semaines", "haute"),
    ("J'attends ma fenêtre depuis un mois", "haute"),
    ("J'attends ma fenêtre depuis 3 semaines", "normale"),   # exactly 3 weeks: not more
    ("Ce n'est pas urgent, merci d'envoyer ma facture", "normale"),
    ("Quelle est la différence entre double et triple vitrage ?", "basse"),
    ("Quelle est la date de livraison de FE-2026-12345 ?", "normale"),  # linked to an order
])
def test_get_priority(text, expected):
    assert get_priority(text) == expected
