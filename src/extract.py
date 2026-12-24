"""Find the order number (FE-2026-XXXXX) in a customer message."""
import re

# FE, then the year, then exactly 5 digits. Between them: spaces, dashes or nothing.
# \b = word boundary, so a number with 6 digits is rejected.
ORDER_PATTERN = re.compile(r"\bFE[\s\-–]*(20\d{2})[\s\-–]*(\d{5})\b", re.IGNORECASE)


def extract_all_order_numbers(text):
    """Return every different order number, in official format, in reading order."""
    numbers = [f"FE-{year}-{digits}" for year, digits in ORDER_PATTERN.findall(text)]
    return list(dict.fromkeys(numbers))  # removes duplicates, keeps the order


def extract_order_number(text):
    """Return the first order number, or None if there is none."""
    numbers = extract_all_order_numbers(text)
    return numbers[0] if numbers else None
