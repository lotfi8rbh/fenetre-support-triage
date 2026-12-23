"""Train and evaluate the text classifier (TF-IDF + logistic regression).

Run: python src/classify.py
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "synthetic_tickets.csv"
UNSEEN_FILE = ROOT / "data" / "synthetic_unseen_messages.csv"
MODEL_FILE = ROOT / "models" / "classifier.joblib"


def build_model():
    """TF-IDF turns a text into word weights; the regression picks the category."""
    return make_pipeline(
        TfidfVectorizer(
            strip_accents="unicode",            # « livrée » = « livree »
            token_pattern=r"\b[a-zA-Z]{2,}\b",  # words only: ignore order numbers
            stop_words=["fe"],                  # prefix of the order number
            ngram_range=(1, 2),                 # single words and pairs of words
            sublinear_tf=True,                  # a repeated word counts less each time
        ),
        LogisticRegression(C=10, max_iter=1000),
    )


def evaluate(model, texts, labels):
    """Return accuracy and confusion matrix (rows = truth, columns = prediction)."""
    predictions = model.predict(texts)
    names = list(model.classes_)
    matrix = confusion_matrix(labels, predictions, labels=names)
    return {
        "accuracy": accuracy_score(labels, predictions),
        "matrix": pd.DataFrame(matrix, index=names, columns=names),
        "size": len(labels),
    }


def train():
    """Train on 80 % of the tickets, evaluate on the other 20 %, save the result."""
    data = pd.read_csv(DATA_FILE)
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        data["texte"], data["categorie_vraie"],
        test_size=0.2, random_state=42, stratify=data["categorie_vraie"],
    )
    model = build_model().fit(train_texts, train_labels)
    unseen = pd.read_csv(UNSEEN_FILE)
    result = {
        "model": model,
        "test": evaluate(model, test_texts, test_labels),
        # Harder check: hand-written messages that do not use the generator's sentences.
        "unseen": evaluate(model, unseen["texte"], unseen["categorie_vraie"]),
    }
    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump(result, MODEL_FILE)
    return result


def load_or_train():
    """Load the saved model; train again if it is missing or older than the data."""
    if MODEL_FILE.exists() and MODEL_FILE.stat().st_mtime > DATA_FILE.stat().st_mtime:
        return joblib.load(MODEL_FILE)
    return train()


def predict(model, text):
    """Return the most probable category and its probability."""
    probabilities = model.predict_proba([text])[0]
    best = probabilities.argmax()
    return model.classes_[best], float(probabilities[best])


if __name__ == "__main__":
    trained = train()
    for name in ("test", "unseen"):
        scores = trained[name]
        print(f"\n{name}: accuracy = {scores['accuracy']:.1%} on {scores['size']} messages")
        print(scores["matrix"].to_string())
