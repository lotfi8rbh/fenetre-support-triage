from src.generate_data import VOLUMES, generate_tickets

COLUMNS = ["ticket_id", "date", "canal", "pays", "texte", "numero_commande", "categorie_vraie"]


def test_size_columns_and_categories():
    data = generate_tickets()
    assert len(data) == 300
    assert list(data.columns) == COLUMNS
    assert data["categorie_vraie"].value_counts().to_dict() == VOLUMES
    assert data["texte"].is_unique


def test_about_80_percent_have_an_order_number():
    share = (generate_tickets()["numero_commande"] != "").mean()
    assert 0.75 <= share <= 0.85


def test_same_seed_gives_same_data():
    assert generate_tickets().equals(generate_tickets())
