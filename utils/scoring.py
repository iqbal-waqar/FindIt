"""Similarity score (0-100) between a lost alert and a found item."""
from utils.text_utils import tokenize

CATEGORY_POINTS = 40
LOCATION_POINTS = 30
KEYWORD_POINTS = 30


def keyword_overlap(tokens_a, tokens_b):
    """Overlap coefficient: shared keywords / size of the smaller set (0..1)."""
    set_a, set_b = set(tokens_a), set(tokens_b)
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / min(len(set_a), len(set_b))


def match_score(alert, item):
    """Return (score, reasons) for a LostAlert and a found Item."""
    score = 0
    reasons = []
    if alert.category and alert.category == item.category:
        score += CATEGORY_POINTS
        reasons.append("same category")
    if alert.location_lost and alert.location_lost == item.location_found:
        score += LOCATION_POINTS
        reasons.append("same place")
    overlap = keyword_overlap(tokenize(alert.search_text), tokenize(item.search_text))
    if overlap > 0:
        score += round(KEYWORD_POINTS * overlap)
        reasons.append("similar description")
    return min(score, 100), reasons
