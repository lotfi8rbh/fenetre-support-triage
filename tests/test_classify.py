import time

import pytest

from src import classify


@pytest.fixture(scope="module")
def trained(tmp_path_factory):
    """Train once, and save the model outside the project."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(classify, "MODEL_FILE", tmp_path_factory.mktemp("models") / "m.joblib")
        yield classify.train()


def test_accuracy_is_at_least_85_percent(trained):
    assert trained["test"]["size"] == 60
    assert trained["test"]["accuracy"] >= 0.85


def test_readme_shows_the_real_scores(trained):
    readme = (classify.ROOT / "README.md").read_text(encoding="utf-8")
    assert f"**{trained['test']['accuracy']:.1%}**" in readme
    assert f"**{trained['unseen']['accuracy']:.1%}**" in readme


def test_one_prediction_takes_less_than_one_second(trained):
    start = time.perf_counter()
    category, confidence = classify.predict(trained["model"], "Je n'ai pas reçu ma facture")
    assert time.perf_counter() - start < 1
    assert category == "facture_paiement"
    assert 0 < confidence <= 1


def test_saved_model_can_be_loaded(trained):
    assert classify.load_or_train()["test"]["accuracy"] == trained["test"]["accuracy"]
