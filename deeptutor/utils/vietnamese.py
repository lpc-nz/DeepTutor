"""Regex building blocks for reading Vietnamese input.

Vietnamese arrives precomposed, decomposed (some macOS input paths) or typed with
no accents at all. Run text through :func:`nfc` before matching.
"""

from __future__ import annotations

import unicodedata


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def unaccented(text: str) -> str:
    stripped = "".join(
        char for char in unicodedata.normalize("NFD", text) if not unicodedata.combining(char)
    )
    return stripped.replace("đ", "d").replace("Đ", "D")


def words(*phrases: str) -> str:
    """A regex matching any of *phrases* as whole words, typed with or without accents.

    Each word must be either fully accented or fully unaccented, so a different
    Vietnamese word that only shares the base letters does not match. Use with
    ``re.IGNORECASE``.
    """

    def word(value: str) -> str:
        plain = unaccented(value)
        return value if plain == value else f"(?:{value}|{plain})"

    body = "|".join(r"\s+".join(word(part) for part in phrase.split()) for phrase in phrases)
    return rf"(?<!\w)(?:{body})(?!\w)"
