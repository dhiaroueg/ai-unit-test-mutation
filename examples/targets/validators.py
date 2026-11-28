"""Fonctions de validation et d'analyse (module cible n°4)."""

from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")


def is_valid_email(address: str) -> bool:
    """Vérifie qu'``address`` ressemble à une adresse e-mail.

    Format attendu : ``partie-locale@domaine.tld`` avec un TLD d'au moins 2
    lettres, longueur totale <= 254 et partie locale <= 64 caractères.
    """
    if len(address) > 254:
        return False
    if "@" not in address:
        return False
    local = address.split("@", 1)[0]
    if len(local) > 64:
        return False
    return _EMAIL_RE.match(address) is not None


def password_strength(password: str) -> str:
    """Évalue la robustesse d'un mot de passe : ``"weak"``, ``"medium"`` ou ``"strong"``.

    Un point est accordé pour chaque critère rempli : longueur >= 8, une
    minuscule, une majuscule, un chiffre, un caractère spécial (non
    alphanumérique). Une longueur >= 12 apporte un point supplémentaire.
    Score <= 2 -> weak ; 3 ou 4 -> medium ; >= 5 -> strong.
    """
    score = 0
    if len(password) >= 8:
        score += 1
    if len(password) >= 12:
        score += 1
    if any(c.islower() for c in password):
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(not c.isalnum() for c in password):
        score += 1
    if score <= 2:
        return "weak"
    if score <= 4:
        return "medium"
    return "strong"


def luhn_check(number: str) -> bool:
    """Valide un numéro (carte bancaire...) avec l'algorithme de Luhn.

    Les espaces sont ignorés. Le numéro doit contenir au moins 2 chiffres et
    uniquement des chiffres (sinon ``False``).
    """
    digits = number.replace(" ", "")
    if len(digits) < 2 or not digits.isdigit():
        return False
    total = 0
    for index, char in enumerate(reversed(digits)):
        value = int(char)
        if index % 2 == 1:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return total % 10 == 0


def parse_duration(text: str) -> int:
    """Convertit une durée type ``"1h30m"`` en secondes.

    Unités acceptées : ``d`` (86400 s), ``h`` (3600 s), ``m`` (60 s), ``s``
    (1 s), chacune au plus une fois et dans cet ordre décroissant. Les espaces
    autour sont ignorés. Une chaîne vide ou invalide lève ``ValueError``.
    """
    cleaned = text.strip().lower()
    match = re.fullmatch(r"(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", cleaned)
    if not cleaned or match is None:
        raise ValueError(f"invalid duration: {text!r}")
    days, hours, minutes, seconds = (int(g) if g else 0 for g in match.groups())
    return days * 86400 + hours * 3600 + minutes * 60 + seconds
