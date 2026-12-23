# fenetre-support-triage

A small tool that sorts French customer requests for an online window and door shop: it finds the
category, the priority and the order number, then suggests a reply.

> **All data is synthetic.** Every message, order number and figure is fictional and generated for
> this demo. Nothing comes from a real company or a real customer. This is a personal project,
> not affiliated with any window retailer.

![The app analysing a request](docs/screenshot.png)

## Problem

Customers who buy windows online write about very different things: a late truck, cracked glazing,
an unclear Uw value, a wrong width, a missing invoice. A support agent has to spot the urgent
cases first, find the order, and answer quickly and clearly.

## Approach

| Step | Method | File |
|---|---|---|
| Data | 300 fictional tickets from sentence patterns, fixed seed | `src/generate_data.py` |
| Order number | Regular expression, tolerates lowercase and spaces | `src/extract.py` |
| Priority | Simple rules: damage, "urgent", building site, wait over 3 weeks | `src/priority.py` |
| Category (6) | TF-IDF + logistic regression (scikit-learn) | `src/classify.py` |
| Reply | One template per category + 10 short technical answers | `src/templates.py` |
| Export | Excel file, one sheet per priority | `src/export.py` |
| Interface | One Streamlit page: triage + dashboard | `app.py` |

No large language model and no paid API. The agent stays in control: the category and the reply can
be changed, and the app shows a warning when the model is less than 50 % sure.

## Result

| Test | Messages | Accuracy |
|---|---|---|
| Test set: 20 % of the synthetic tickets, not used for training | 60 | **100.0%** |
| Harder check: hand-written messages with new wording | 36 | **58.3%** |

The target was 85 % on the test set. **The second line is the more realistic one.** The test
tickets are built from the same sentence patterns as the training tickets, so 100 % only shows that
the pipeline works on known wording. On new wording, the model meets words it has never seen
("PayPal", "tracking") and makes many more mistakes. Before real use, it should be trained again on
real, anonymised tickets.

Confusion matrix on the test set (rows = true category, columns = predicted):

| | `colis_endommage` | `facture_paiement` | `modification_commande` | `question_technique_produit` | `retour_remboursement` | `suivi_livraison` |
|---|---|---|---|---|---|---|
| `colis_endommage` | **10** | 0 | 0 | 0 | 0 | 0 |
| `facture_paiement` | 0 | **7** | 0 | 0 | 0 | 0 |
| `modification_commande` | 0 | 0 | **8** | 0 | 0 | 0 |
| `question_technique_produit` | 0 | 0 | 0 | **12** | 0 | 0 |
| `retour_remboursement` | 0 | 0 | 0 | 0 | **8** | 0 |
| `suivi_livraison` | 0 | 0 | 0 | 0 | 0 | **15** |

**Estimated time saved:** about 9 hours for 300 requests, if a reply takes 6 minutes without a
template and 3 minutes with one. The estimate uses the lower accuracy (300 × 58.3 % × 3 min), because
a wrong category saves no time. These minutes are assumptions, not measurements; you can change them
in the dashboard.

![Dashboard](docs/dashboard.png)

## How to run

Python 3.11 or later.

```bash
pip install -r requirements.txt
python src/generate_data.py
streamlit run app.py
```

The model is trained automatically at first launch (about one second). Other commands:

```bash
python src/classify.py    # train and print the scores
python -m src.export      # write data/synthetic_queue.xlsx
pytest                    # run the tests
```

## Limits

- Fictional data: volumes and scores say nothing about a real support team.
- The dashboard shows predicted categories, and most of its tickets were used for training.
- One category per message, even if the customer asks two things.
- The priority rules only know the words in the list.
- The reply texts are examples. Legal points (deadlines for damage reports, returns of made-to-measure
  products) differ between France and Belgium and must be checked against the shop's own terms.
