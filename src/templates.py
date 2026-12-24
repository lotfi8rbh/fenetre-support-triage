"""Reply templates in French: one per category, plus 10 short technical answers.

The texts are examples written for this demo. They are not the policy of any company.
"""
import re

from src.priority import normalise

TEMPLATES = {
    "suivi_livraison": (
        "Merci pour votre message. Je comprends que vous attendiez des nouvelles de votre "
        "livraison.\n\nJe vérifie l'état de votre commande {numero_commande} auprès de la "
        "production et du transporteur, puis je reviens vers vous avec une date."
    ),
    "colis_endommage": (
        "Je suis désolé que votre commande {numero_commande} soit arrivée abîmée. "
        "Nous allons trouver une solution.\n\n"
        "Pour ouvrir la réclamation auprès du transporteur, pourriez-vous m'envoyer :\n"
        "- des photos du dommage et de l'emballage ;\n"
        "- une photo du bon de livraison, avec vos réserves si vous en avez noté.\n\n"
        "Si ce n'est pas encore fait, signalez le dommage par écrit sous 48 h et ne posez pas "
        "l'élément abîmé. Dès réception des photos, je vous propose une solution "
        "(réparation ou remplacement) avec un délai."
    ),
    "retour_remboursement": (
        "J'ai bien reçu votre demande de retour ou de remboursement pour votre commande "
        "{numero_commande}.\n\nJe vérifie les conditions qui s'appliquent : un produit fabriqué "
        "sur mesure ne peut en général pas être repris comme un produit standard, sauf "
        "défaut ou erreur de notre part. Je vous confirme ensuite la marche à suivre et les délais."
    ),
    "question_technique_produit": (
        "Merci pour votre question.\n\n{reponse_technique}\n\n"
        "Si vous le souhaitez, envoyez-moi vos dimensions et des photos : "
        "je vous aiderai à choisir."
    ),
    "modification_commande": (
        "J'ai bien noté votre demande de modification pour votre commande {numero_commande}."
        "\n\nJe vérifie tout de suite si la production a commencé. Si ce n'est pas le cas, je vous "
        "envoie un récapitulatif corrigé à valider. Sinon, je vous présente les solutions possibles."
    ),
    "facture_paiement": (
        "J'ai bien reçu votre demande concernant la facture ou le paiement de votre commande "
        "{numero_commande}.\n\nJe vérifie votre dossier avec la comptabilité et je reviens vers vous. "
        "Pour votre sécurité, n'envoyez jamais votre numéro de carte par e-mail ou par chat."
    ),
}

# title -> (keywords written without accents, short answer)
TECHNICAL_ANSWERS = {
    "Double ou triple vitrage": (
        ["double vitrage", "triple vitrage", "triple"],
        "Le triple vitrage isole mieux du froid, mais il est plus lourd, plus cher et laisse entrer "
        "un peu moins de lumière et de chaleur solaire. Le double vitrage convient à la plupart des "
        "rénovations ; le triple est surtout intéressant en climat froid ou en maison passive.",
    ),
    "Valeur Uw": (
        ["uw", "isolation", "isolant"],
        "La valeur Uw mesure la chaleur perdue par la fenêtre entière (cadre + vitrage), en W/m²K. "
        "Plus elle est basse, mieux la fenêtre isole. Ne la confondez pas avec Ug, qui ne concerne "
        "que le vitrage.",
    ),
    "Prise de mesures": (
        ["mesure", "mesurer", "dimension", "cm"],
        "Mesurez la largeur en haut, au milieu et en bas, puis la hauteur à gauche, au milieu et à "
        "droite. Gardez la plus petite valeur et vérifiez les diagonales. Le jeu de pose à "
        "déduire dépend du type de pose : validez-le avant de commander.",
    ),
    "Colis arrivé abîmé": (
        ["colis", "reserve", "bon de livraison", "transporteur"],
        "Contrôlez le colis devant le livreur, notez des réserves précises sur le bon de livraison, "
        "prenez des photos et signalez le dommage par écrit sous 48 h. Ne posez pas l'élément abîmé.",
    ),
    "Oscillo-battant": (
        ["oscillo", "salle de bain", "aerer"],
        "Une fenêtre oscillo-battante s'ouvre comme une porte ou bascule vers l'intérieur par le "
        "haut. C'est pratique pour aérer, par exemple dans une salle de bain ou une cuisine.",
    ),
    "Sens d'ouverture": (
        ["sens d'ouverture", "tirant", "ouvre"],
        "Placez-vous à l'intérieur, face à la fenêtre. Si les paumelles (charnières) sont à droite, "
        "c'est un tirant droit ; si elles sont à gauche, c'est un tirant gauche.",
    ),
    "Coffre de volet roulant": (
        ["volet", "coffre"],
        "Le coffre de volet roulant peut se placer au-dessus de la fenêtre. Sa hauteur doit "
        "être comptée dans la hauteur totale : indiquez-moi la hauteur disponible sous le linteau.",
    ),
    "Type de pose": (
        ["pose", "applique", "tunnel", "renovation"],
        "En applique, la fenêtre est fixée contre le mur intérieur, souvent avec l'isolation. En "
        "tunnel, elle est placée dans l'épaisseur du mur. En rénovation, on peut parfois garder "
        "l'ancien cadre s'il est sain, mais on perd un peu de surface vitrée.",
    ),
    "PVC, aluminium ou bois": (
        ["pvc", "aluminium", "alu", "bois"],
        "Le PVC isole bien, demande peu d'entretien et reste économique. L'aluminium permet des "
        "cadres fins et de grandes surfaces, en général pour un prix plus élevé. Le bois isole bien "
        "mais doit être entretenu.",
    ),
    "Isolation contre le bruit": (
        ["bruit", "acoustique", "phonique"],
        "Contre le bruit, choisissez un vitrage acoustique : verres d'épaisseurs différentes ou "
        "feuilleté acoustique. Le triple vitrage n'est pas forcément meilleur contre le bruit. "
        "Une pose bien étanche est essentielle.",
    ),
}

NO_TECHNICAL_ANSWER = "[Réponse à compléter après vérification de la fiche produit.]"
ASK_ORDER_NUMBER = ("\n\nPourriez-vous aussi m'indiquer votre numéro de commande "
                    "(format FE-2026-XXXXX) ?")


def find_technical_answer(message):
    """Return the answer whose keywords appear most often in the message."""
    text = normalise(message)
    best_answer, best_score = NO_TECHNICAL_ANSWER, 0
    for keywords, answer in TECHNICAL_ANSWERS.values():
        # \b = the keyword must start a word (« pose » matches « poser », not « expose »).
        score = sum(bool(re.search(rf"\b{word}", text)) for word in keywords)
        if score > best_score:
            best_answer, best_score = answer, score
    return best_answer


def build_reply(category, message="", first_name="", order_number=None):
    """Fill the template of the category."""
    body = TEMPLATES[category].format(
        numero_commande=order_number or "",
        reponse_technique=find_technical_answer(message),
    )
    if order_number is None:
        # Remove the space left by the empty number, then ask for it if it is needed.
        body = body.replace("commande .", "commande.").replace("  ", " ")
        if category != "question_technique_produit":
            body += ASK_ORDER_NUMBER
    reply = "Bonjour {prenom},\n\n" + body + "\n\nCordialement,\nLe service client"
    return reply.replace(" {prenom}", f" {first_name.strip()}" if first_name.strip() else "")
