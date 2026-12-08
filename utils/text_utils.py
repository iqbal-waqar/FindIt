"""Turns free text into keywords for the hash-table index."""
import re

STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "in", "on", "at", "to", "for", "with", "by",
    "is", "it", "its", "this", "that", "was", "were", "be", "been", "has", "have", "had",
    "my", "your", "his", "her", "their", "our", "me", "i", "you", "he", "she", "they", "we",
    "from", "near", "inside", "outside", "under", "over", "left", "found", "lost", "item",
    "some", "someone", "somebody", "there", "here", "very", "one", "also", "but", "not",
    "pls", "please", "contact", "color", "colour",
}

_WORD = re.compile(r"[a-z0-9]+")


def normalize(word):
    """Lowercase and strip a simple plural 's' so "keys" matches "key"."""
    word = word.lower()
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    return word


def tokenize(text):
    """Return the unique keywords of a text, in first-seen order."""
    seen = []
    for raw in _WORD.findall((text or "").lower()):
        if raw in STOPWORDS or len(raw) < 2:
            continue
        word = normalize(raw)
        if word not in seen:
            seen.append(word)
    return seen


def slug(text):
    """"ID & Cards" -> "id-cards" (used for category / location index keys)."""
    return "-".join(_WORD.findall((text or "").lower()))
