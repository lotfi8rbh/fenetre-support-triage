"""Streamlit app: triage one customer request, and dashboard of all requests.

Run: streamlit run app.py
"""
import altair as alt
import pandas as pd
import streamlit as st

from src.classify import DATA_FILE, load_or_train, predict
from src.export import build_queue, excel_bytes
from src.extract import extract_all_order_numbers
from src.generate_data import generate_tickets
from src.priority import get_priority
from src.templates import build_reply

LABELS = {
    "suivi_livraison": "Suivi de livraison",
    "colis_endommage": "Colis endommagé",
    "retour_remboursement": "Retour / remboursement",
    "question_technique_produit": "Question technique",
    "modification_commande": "Modification de commande",
    "facture_paiement": "Facture / paiement",
}
PRIORITY_ICONS = {"haute": "🔴", "normale": "🟡", "basse": "🟢"}
MIN_CONFIDENCE = 0.5  # below this, the agent must check the category
BAR_COLOR = "#2a78d6"
EXAMPLE = ("Bonjour, ma fenêtre PVC est arrivée ce matin avec le double vitrage fissuré. "
           "J'ai noté une réserve sur le bon de livraison. Commande fe 2026 48213. Merci")


@st.cache_resource
def get_trained():
    """Load the model once (and create the data on first launch if needed)."""
    if not DATA_FILE.exists():
        generate_tickets().to_csv(DATA_FILE, index=False)
    return load_or_train()


@st.cache_data
def get_queue():
    """Triage all the synthetic tickets once."""
    return build_queue(pd.read_csv(DATA_FILE), get_trained()["model"])


@st.cache_data
def get_excel():
    return excel_bytes(get_queue())


def volume_chart(values, title):
    """Horizontal bars with the number of tickets at the end of each bar."""
    counts = values.value_counts().rename_axis("nom").reset_index(name="demandes")
    bars = alt.Chart(counts).encode(
        x=alt.X("demandes:Q", axis=None, scale=alt.Scale(domainMax=counts["demandes"].max() * 1.15)),
        y=alt.Y("nom:N", sort="-x", title=None,
                axis=alt.Axis(ticks=False, domain=False, labelLimit=200)),
        tooltip=[alt.Tooltip("nom:N", title=title), alt.Tooltip("demandes:Q", title="Demandes")],
    )
    labels = bars.mark_text(align="left", dx=6, color="#52514e").encode(text="demandes:Q")
    chart = bars.mark_bar(color=BAR_COLOR, cornerRadiusEnd=4, size=18) + labels
    st.altair_chart(chart.properties(title=title, height=34 * len(counts) + 40), width="stretch")


def show_triage(model):
    """Tab 1: analyse one message and suggest a reply."""
    left, right = st.columns(2, gap="large")
    with left:
        message = st.text_area("Message du client", EXAMPLE, height=220)
        first_name = st.text_input("Prénom du client (facultatif)")
        st.button("Analyser", type="primary")  # any click runs the script again
    if not message.strip():
        right.info("Collez un message pour l'analyser.")
        return
    category, confidence = predict(model, message)
    priority = get_priority(message)
    numbers = extract_all_order_numbers(message)
    with right:
        st.markdown(f"**Catégorie :** {LABELS[category]} (confiance {confidence:.0%})")
        st.markdown(f"**Priorité :** {PRIORITY_ICONS[priority]} {priority}")
        st.markdown(f"**N° de commande :** {', '.join(numbers) or 'non trouvé'}")
        if confidence < MIN_CONFIDENCE:
            st.warning("Classement peu sûr : vérifiez la catégorie avant de répondre.")
        if len(numbers) > 1:
            st.warning("Plusieurs numéros trouvés : la réponse utilise le premier.")
        # The agent can correct the category: the reply changes with it.
        category = st.selectbox("Catégorie retenue", list(LABELS), list(LABELS).index(category),
                                format_func=LABELS.get)
        reply = build_reply(category, message, first_name, numbers[0] if numbers else None)
        st.text_area("Réponse proposée (modifiable)", reply, height=340)


def show_time_saved(ticket_count, accuracy):
    """Estimate based on assumptions that the user can change."""
    st.subheader("Temps gagné estimé")
    left, right, result = st.columns(3)
    manual = left.number_input("Minutes par réponse, sans modèle", 1, 60, 6)
    assisted = right.number_input("Minutes par réponse, avec modèle", 1, 60, 3)
    # Only well-classified tickets save time.
    hours = ticket_count * accuracy * (manual - assisted) / 60
    result.metric(f"Gain sur {ticket_count} demandes", f"{hours:.0f} h")
    st.caption("Estimation prudente, calculée avec le score sur phrases inédites. "
               "Les minutes sont des hypothèses, pas des mesures.")


def show_dashboard(trained):
    """Tab 2: key figures, volumes, time saved and Excel export."""
    queue = get_queue()
    tiles = st.columns(4)
    tiles[0].metric("Demandes", len(queue))
    tiles[1].metric("Priorité haute", f"{(queue['priorite'] == 'haute').mean():.0%}")
    tiles[2].metric("Bien classées (jeu de test)", f"{trained['test']['accuracy']:.0%}")
    tiles[3].metric("Bien classées (phrases inédites)", f"{trained['unseen']['accuracy']:.0%}")
    left, right = st.columns([3, 2], gap="large")
    with left:
        volume_chart(queue["categorie"].map(LABELS), "Demandes par catégorie")
    with right:
        volume_chart(queue["canal"].replace("telephone", "téléphone"), "Demandes par canal")
        volume_chart(queue["pays"], "Demandes par pays")
    # The lower score is used on purpose: it is closer to real messages.
    show_time_saved(len(queue), trained["unseen"]["accuracy"])
    st.subheader("File des demandes")
    st.download_button("Exporter en Excel", get_excel(), "synthetic_queue.xlsx")
    st.dataframe(queue, hide_index=True)


st.set_page_config(page_title="fenetre-support-triage", page_icon="🪟", layout="wide")
st.title("🪟 Tri des demandes clients")
st.caption("Démo personnelle. Toutes les données sont fictives (synthetic data).")
trained_model = get_trained()
triage_tab, dashboard_tab = st.tabs(["Traiter une demande", "Tableau de bord"])
with triage_tab:
    show_triage(trained_model["model"])
with dashboard_tab:
    show_dashboard(trained_model)
