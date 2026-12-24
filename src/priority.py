"""Simple rules that give a priority to a customer message."""
import re
import unicodedata

from src.extract import extract_order_number

PRIORITIES = ["haute", "normale", "basse"]

# All patterns are written without accents because the text is normalised first.
HIGH_WORDS = re.compile(r"endommag|\bcassee?s?\b|brisee|fissur|abime|urgent|chantier")
NEGATED = re.compile(r"\b(pas|non|rien)\s+(tres\s+|d')?(urgent|endommag\w*|casse\w*|abime\w*)")
INFO_WORDS = re.compile(r"difference|renseignement|conseil|quel(le)? |comment |est-ce qu|faut-il")

# A waiting time counts only if the message talks about waiting.
WAITING_WORDS = re.compile(r"depuis|retard|attend|il y a|fait|delai")
DURATION = re.compile(r"\b(\d+|un|deux|trois|quatre|cinq|six|sept|huit)\s+(jour|semaine|mois)")
NUMBER_WORDS = {"un": 1, "deux": 2, "trois": 3, "quatre": 4,
                "cinq": 5, "six": 6, "sept": 7, "huit": 8}
DAYS_PER_UNIT = {"jour": 1, "semaine": 7, "mois": 30}
MAX_WAITING_DAYS = 21  # 3 weeks


def normalise(text):
    """Lowercase, straight apostrophes, no accents: « Endommagé » -> « endommage »."""
    text = unicodedata.normalize("NFD", text.lower().replace("’", "'"))
    return "".join(char for char in text if unicodedata.category(char) != "Mn")


def longest_wait_in_days(text):
    """Return the longest waiting time mentioned in a normalised text (0 if none)."""
    if not WAITING_WORDS.search(text):
        return 0
    waits = [int(NUMBER_WORDS.get(number, number)) * DAYS_PER_UNIT[unit]
             for number, unit in DURATION.findall(text)]
    return max(waits, default=0)


def get_priority(message):
    """Return « haute », « normale » or « basse »."""
    text = NEGATED.sub("", normalise(message))  # « pas urgent » must not count as urgent
    if HIGH_WORDS.search(text) or longest_wait_in_days(text) > MAX_WAITING_DAYS:
        return "haute"
    # A general question that is not linked to an order can wait.
    if INFO_WORDS.search(text) and extract_order_number(message) is None:
        return "basse"
    return "normale"
