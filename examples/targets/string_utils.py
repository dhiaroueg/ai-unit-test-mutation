"""Utilitaires de manipulation de chaînes (module cible n°1)."""

from __future__ import annotations

import re
import unicodedata


def slugify(text: str, max_length: int = 50) -> str:
    """Transforme ``text`` en « slug » utilisable dans une URL.

    - minuscules, accents supprimés (é -> e) ;
    - toute suite de caractères non alphanumériques devient un seul ``-`` ;
    - pas de ``-`` en début ni en fin de résultat ;
    - le résultat est tronqué à ``max_length`` caractères (sans ``-`` final).

    Lève ``TypeError`` si ``text`` n'est pas une chaîne et ``ValueError`` si
    ``max_length`` est inférieur à 1.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if max_length < 1:
        raise ValueError("max_length must be >= 1")
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    if len(slug) > max_length:
        slug = slug[:max_length].rstrip("-")
    return slug


def is_palindrome(text: str) -> bool:
    """Indique si ``text`` est un palindrome.

    La casse, la ponctuation et les espaces sont ignorés. Une chaîne vide (ou
    sans caractère alphanumérique) est considérée comme un palindrome.
    """
    cleaned = [c.lower() for c in text if c.isalnum()]
    return cleaned == cleaned[::-1]


def caesar_cipher(text: str, shift: int) -> str:
    """Chiffre ``text`` avec le chiffre de César (décalage ``shift``).

    Seules les lettres ASCII A-Z / a-z sont décalées (la casse est conservée) ;
    les autres caractères sont inchangés. ``shift`` peut être négatif ou
    supérieur à 26.
    """
    result = []
    for char in text:
        if "a" <= char <= "z":
            result.append(chr((ord(char) - ord("a") + shift) % 26 + ord("a")))
        elif "A" <= char <= "Z":
            result.append(chr((ord(char) - ord("A") + shift) % 26 + ord("A")))
        else:
            result.append(char)
    return "".join(result)


def word_frequencies(text: str, top: int | None = None) -> list[tuple[str, int]]:
    """Compte les mots de ``text`` (insensible à la casse).

    Un mot est une suite de lettres ASCII, éventuellement avec des apostrophes.
    Le résultat est une liste de couples ``(mot, occurrences)`` triée par
    nombre d'occurrences décroissant puis par ordre alphabétique. Si ``top`` est
    fourni, seuls les ``top`` premiers éléments sont renvoyés. ``top`` négatif
    lève ``ValueError``.
    """
    if top is not None and top < 0:
        raise ValueError("top must be >= 0")
    counts: dict[str, int] = {}
    for word in re.findall(r"[a-z']+", text.lower()):
        counts[word] = counts.get(word, 0) + 1
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    if top is not None:
        return ordered[:top]
    return ordered


def truncate(text: str, width: int, suffix: str = "...") -> str:
    """Tronque ``text`` à ``width`` caractères au maximum, suffixe compris.

    Si ``text`` tient déjà dans ``width`` caractères il est renvoyé tel quel.
    Lève ``ValueError`` si ``width`` est strictement inférieur à la longueur de
    ``suffix``.
    """
    if width < len(suffix):
        raise ValueError("width is smaller than the suffix")
    if len(text) <= width:
        return text
    return text[: width - len(suffix)] + suffix
