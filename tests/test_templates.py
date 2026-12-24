import pytest

from src.generate_data import VOLUMES
from src.templates import NO_TECHNICAL_ANSWER, TECHNICAL_ANSWERS, TEMPLATES, build_reply


def test_one_template_per_category_and_ten_answers():
    assert set(TEMPLATES) == set(VOLUMES)
    assert len(TECHNICAL_ANSWERS) == 10


@pytest.mark.parametrize("category", TEMPLATES)
@pytest.mark.parametrize("number", ["FE-2026-12345", None])
@pytest.mark.parametrize("name", ["Marie", ""])
def test_no_hole_is_left(category, number, name):
    reply = build_reply(category, "bonjour", name, number)
    assert "{" not in reply and "  " not in reply and " ." not in reply
    assert reply.startswith("Bonjour Marie," if name else "Bonjour,")


def test_order_number_is_used_or_requested():
    assert "FE-2026-12345" in build_reply("suivi_livraison", order_number="FE-2026-12345")
    assert "numéro de commande" in build_reply("suivi_livraison")


@pytest.mark.parametrize("question, title", [
    ("Différence entre double vitrage et triple vitrage ?", "Double ou triple vitrage"),
    ("C'est quoi la valeur Uw ?", "Valeur Uw"),
    ("Comment prendre les mesures ?", "Prise de mesures"),
    ("Quel vitrage contre le bruit ?", "Isolation contre le bruit"),
])
def test_technical_answer(question, title):
    assert TECHNICAL_ANSWERS[title][1] in build_reply("question_technique_produit", question)


def test_unknown_question_is_left_to_the_agent():
    assert NO_TECHNICAL_ANSWER in build_reply("question_technique_produit", "Bonjour")
