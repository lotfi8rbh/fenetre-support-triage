from streamlit.testing.v1 import AppTest


def test_app_starts_and_triages_a_message():
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not app.exception
    app.text_area[0].set_value("Je n'ai pas reçu ma facture, commande FE-2026-12345").run()
    assert not app.exception
    page = " ".join(block.value for block in app.markdown)
    assert "Facture / paiement" in page and "FE-2026-12345" in page
    assert "FE-2026-12345" in app.text_area[1].value


def test_app_accepts_an_empty_message():
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.text_area[0].set_value("").run()
    assert not app.exception
