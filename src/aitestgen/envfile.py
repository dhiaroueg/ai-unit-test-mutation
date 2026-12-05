"""Lecture minimaliste d'un fichier ``.env`` (sans dépendance).

Règles :
- format ``CLE=valeur`` ; lignes vides et commentaires (``#``) ignorés ; préfixe ``export`` toléré ;
- guillemets simples ou doubles autour de la valeur retirés ; commentaire en fin de ligne (`` # ...``) retiré ;
- une valeur **vide** est ignorée (``GROQ_API_KEY=`` ne remplace rien) ;
- une variable déjà définie dans l'environnement n'est **jamais** écrasée.
"""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def parse_env(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip()
        if not key or not key.replace("_", "").isalnum():
            continue
        if val[:1] in ("'", '"') and val.count(val[0]) >= 2:
            quote = val[0]
            val = val[1:val.index(quote, 1)]
        else:
            if " #" in val:
                val = val.split(" #", 1)[0]
            val = val.strip()
        if val:
            values[key] = val
    return values


def load_env(path: str | Path | None = None) -> Path | None:
    """Charge ``.env`` (dossier courant, sinon racine du projet). Retourne le fichier lu ou None."""
    candidates = [Path(path)] if path else [Path.cwd() / ".env", PROJECT_ROOT / ".env"]
    for file in candidates:
        if file.is_file():
            for key, val in parse_env(file.read_text(encoding="utf-8-sig")).items():
                os.environ.setdefault(key, val)
            return file
    return None
