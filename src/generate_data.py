"""Generate 300 FICTIONAL customer requests in French (synthetic data only).

Run: python src/generate_data.py
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SEED = 42
OUTPUT = Path(__file__).resolve().parent.parent / "data" / "synthetic_tickets.csv"

# Number of tickets per category (total = 300).
VOLUMES = {
    "suivi_livraison": 75,
    "question_technique_produit": 60,
    "colis_endommage": 50,
    "retour_remboursement": 40,
    "modification_commande": 40,
    "facture_paiement": 35,
}

# Probability that the customer gives an order number: about 80 % overall.
# People asking a product question often have not ordered yet.
ORDER_NUMBER_RATE = {"question_technique_produit": 0.4}
DEFAULT_ORDER_NUMBER_RATE = 0.9

# Words that fill the {slots} of the sentences below.
SLOTS = {
    "produit": ["fenêtre PVC", "fenêtre oscillo-battante", "porte-fenêtre", "baie vitrée",
                "porte d'entrée", "fenêtre de toit", "fenêtre en aluminium", "fenêtre bois"],
    "piece": ["le vitrage", "le cadre PVC", "la poignée", "le coffre de volet roulant",
              "le dormant", "un des deux battants"],
    "ville": ["Lille", "Lyon", "Metz", "Nantes", "Liège", "Namur", "Bruxelles", "Charleroi"],
    "semaines": ["2", "3", "4", "5", "6"],
    "largeur": ["80", "100", "120", "140"],
    "hauteur": ["95", "115", "135", "215"],
    "couleur": ["blanc", "gris anthracite", "chêne doré"],
}

SENTENCES = {
    "suivi_livraison": [
        "Je n'ai toujours pas reçu ma {produit}, où en est la livraison ?",
        "J'attends ma commande depuis {semaines} semaines, avez-vous une date de livraison ?",
        "Le transporteur devait passer à {ville} hier et personne n'est venu.",
        "Pouvez-vous me donner le numéro de suivi du transporteur ?",
        "Quand ma {produit} sera-t-elle livrée à {ville} ?",
        "Le statut indique « en production », quand partira le camion ?",
        "Le poseur vient sur le chantier lundi et la {produit} n'est pas encore arrivée.",
        "Le transporteur peut-il m'appeler avant de passer à {ville} ?",
        "La livraison a {semaines} semaines de retard, que se passe-t-il ?",
        "Je souhaite savoir si ma {produit} a bien été expédiée.",
    ],
    "colis_endommage": [
        "Ma {produit} est arrivée avec {piece} fissuré, j'ai mis une réserve sur le bon de livraison.",
        "À la livraison, {piece} était cassé.",
        "Le colis était abîmé et {piece} est rayé, j'ai pris des photos.",
        "J'ai reçu une {produit} endommagée par le transporteur.",
        "En déballant la {produit}, j'ai vu que {piece} est endommagé.",
        "L'emballage était déchiré et la vitre est brisée, comment faire une réclamation ?",
        "Le double vitrage est fêlé dans un angle, il faut un remplacement.",
        "Je n'ai pas noté de réserve sur le bon de livraison mais {piece} est cassé.",
        "Il y a un choc sur le profilé et {piece} ne ferme plus depuis le transport.",
        "La palette est tombée du camion, {piece} est endommagé.",
    ],
    "retour_remboursement": [
        "Je voudrais retourner ma {produit}, quelle est la procédure ?",
        "Je souhaite être remboursé pour la {produit} que j'ai renvoyée.",
        "J'attends mon remboursement depuis {semaines} semaines.",
        "Puis-je renvoyer une {produit} qui ne me convient pas ?",
        "Quel est le délai de rétractation pour une {produit} ?",
        "La {produit} ne correspond pas à mes attentes, je veux la rendre.",
        "Qui paie les frais de retour si je renvoie la {produit} ?",
        "Je veux annuler et récupérer mon argent.",
        "Le retour a été enlevé à {ville}, quand serai-je remboursé ?",
        "J'ai une {produit} en trop, est-ce que vous la reprenez ?",
    ],
    "question_technique_produit": [
        "Quelle est la différence entre double vitrage et triple vitrage ?",
        "Quelle est la valeur Uw de la {produit} ?",
        "Comment faire la prise de mesures pour une {produit} en rénovation ?",
        "Comment choisir le sens d'ouverture d'une {produit} ?",
        "La {produit} existe-t-elle en {largeur} x {hauteur} cm ?",
        "Le coffre de volet roulant est-il compatible avec une {produit} ?",
        "Quel type de pose conseillez-vous pour une {produit} : applique ou tunnel ?",
        "Est-ce qu'un oscillo-battant convient pour une salle de bain ?",
        "Quel vitrage choisir contre le bruit de la rue ?",
        "Faut-il du PVC ou de l'aluminium pour une bonne isolation ?",
    ],
    "modification_commande": [
        "Je me suis trompé dans les dimensions, il faut {largeur} x {hauteur} cm.",
        "Peut-on encore changer la couleur en {couleur} ?",
        "Je voudrais modifier l'adresse de livraison, le chantier est à {ville}.",
        "J'aimerais ajouter une {produit} à ma commande.",
        "Pouvez-vous remplacer le double vitrage par du triple vitrage avant la production ?",
        "Je souhaite changer le sens d'ouverture de la {produit} commandée.",
        "Est-il possible de supprimer une {produit} de ma commande ?",
        "Merci de corriger la largeur : {largeur} cm au lieu de 90 cm.",
        "Je veux passer ma commande en {couleur}, est-ce trop tard ?",
        "Il faudrait décaler ma commande, le chantier a pris du retard.",
    ],
    "facture_paiement": [
        "Je n'ai pas reçu ma facture, pouvez-vous me l'envoyer ?",
        "Mon paiement par carte a été refusé, que faire ?",
        "J'ai été débité deux fois pour la même {produit}.",
        "Pouvez-vous confirmer la réception de mon virement ?",
        "Il y a une erreur de TVA sur la facture.",
        "Il me faut une facture au nom de mon entreprise à {ville}.",
        "Puis-je payer ma {produit} en plusieurs fois ?",
        "Le montant de la facture ne correspond pas au devis.",
        "Quel IBAN utiliser pour payer l'acompte ?",
        "J'ai payé par virement mais la commande est toujours en attente de paiement.",
    ],
}

# A real customer often mentions a second subject: this makes the task harder.
SIDE_REMARKS = [
    "Au passage, la facture est bien arrivée.",
    "Le transporteur a été très aimable.",
    "Je précise que j'ai déjà payé.",
    "La livraison est prévue à {ville}.",
    "C'est une {produit} en double vitrage.",
    "Les dimensions sont {largeur} x {hauteur} cm.",
    "Sinon, je demanderai un remboursement.",
    "Je peux envoyer des photos.",
]
SIDE_REMARK_RATE = 0.4

OPENINGS = {
    "email": ["Bonjour,", "Madame, Monsieur,", "Bonjour à toute l'équipe,"],
    "chat": ["Bonjour", "Salut", "Hello", ""],
    "telephone": ["Appel client :", "Note d'appel :", "Le client rappelle :"],
}
CLOSINGS = {
    "email": ["Cordialement", "Merci d'avance", "Bien à vous", "C'est urgent, merci."],
    "chat": ["merci", "svp", "", "c'est urgent"],
    "telephone": ["À rappeler.", "Attend un e-mail.", ""],
}
ORDER_PHRASES = ["Commande {n}.", "Mon numéro de commande est {n}.", "Réf. {n}.", "N° {n}."]


def fill(sentence, rng):
    """Replace each {slot} with a random word."""
    return sentence.format(**{name: rng.choice(words) for name, words in SLOTS.items()})


def write_order_number(number, rng):
    """Customers do not always respect the official format."""
    return rng.choice([number, number, number, number.lower(), number.replace("-", " ")])


def build_text(sentence, channel, order_number, rng):
    """Assemble opening + main sentence + optional remark + order number + closing."""
    parts = [rng.choice(OPENINGS[channel]), fill(sentence, rng)]
    if rng.random() < SIDE_REMARK_RATE:
        parts.append(fill(rng.choice(SIDE_REMARKS), rng))
    if order_number:
        written = write_order_number(order_number, rng)
        parts.append(rng.choice(ORDER_PHRASES).format(n=written))
    parts.append(rng.choice(CLOSINGS[channel]))
    return " ".join(part for part in parts if part)


def build_ticket(category, sentence, rng):
    """Create one ticket (without its ID)."""
    channel = rng.choices(["email", "chat", "telephone"], weights=[50, 30, 20])[0]
    has_number = rng.random() < ORDER_NUMBER_RATE.get(category, DEFAULT_ORDER_NUMBER_RATE)
    order_number = f"FE-2026-{rng.randint(10000, 99999)}" if has_number else ""
    return {
        "date": (date(2026, 10, 1) + timedelta(days=rng.randint(0, 60))).isoformat(),
        "canal": channel,
        "pays": rng.choices(["FR", "BE"], weights=[70, 30])[0],
        "texte": build_text(sentence, channel, order_number, rng),
        "numero_commande": order_number,
        "categorie_vraie": category,
    }


def generate_tickets(seed=SEED):
    """Return a DataFrame of 300 tickets with unique texts, sorted by date."""
    rng = random.Random(seed)
    tickets, seen_texts = [], set()
    for category, volume in VOLUMES.items():
        created = 0
        while created < volume:
            # Take the sentences in turn, so that each one is used equally often.
            sentence = SENTENCES[category][created % len(SENTENCES[category])]
            ticket = build_ticket(category, sentence, rng)
            if ticket["texte"] not in seen_texts:  # no duplicates between train and test
                seen_texts.add(ticket["texte"])
                tickets.append(ticket)
                created += 1
    tickets.sort(key=lambda ticket: ticket["date"])
    table = pd.DataFrame(tickets)
    table.insert(0, "ticket_id", [f"T-{i:04d}" for i in range(1, len(table) + 1)])
    return table


if __name__ == "__main__":
    OUTPUT.parent.mkdir(exist_ok=True)
    data = generate_tickets()
    data.to_csv(OUTPUT, index=False, encoding="utf-8")
    print(f"{len(data)} synthetic tickets written to {OUTPUT}")
