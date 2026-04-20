import re
import unicodedata
from typing import Set


def normalize_text(text: str) -> str:
    cleaned = unicodedata.normalize("NFKC", (text or "")).strip().casefold()
    cleaned = cleaned.replace("đ", "d")
    decomposed = unicodedata.normalize("NFD", cleaned)
    without_accents = "".join(
        character
        for character in decomposed
        if unicodedata.category(character) != "Mn"
    )
    without_accents = without_accents.replace("?", " ? ")
    normalized = re.sub(r"[^a-z0-9@+?/ ]+", " ", without_accents)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def token_set(normalized_text: str) -> Set[str]:
    return {token for token in normalized_text.split() if token}
