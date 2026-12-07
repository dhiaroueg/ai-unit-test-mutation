"""Paramètres globaux et description d'une cible à tester."""

from __future__ import annotations

import os
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Target:
    """Un module Python à tester.

    ``src_root``  : dossier ajouté au PYTHONPATH (contient le module).
    ``module_file``: fichier du module (doit être sous ``src_root``).
    ``module_name``: nom d'import (ex. ``string_utils`` ou ``pkg.mod``).
    """

    module_file: Path
    src_root: Path
    module_name: str

    @property
    def name(self) -> str:
        return self.module_name.replace(".", "_")

    @property
    def rel_path(self) -> Path:
        return self.module_file.resolve().relative_to(self.src_root.resolve())

    @classmethod
    def from_file(cls, path: str | Path, src_root: str | Path | None = None) -> "Target":
        file = Path(path).resolve()
        if not file.is_file():
            raise FileNotFoundError(f"Module introuvable : {file}")
        root = Path(src_root).resolve() if src_root else file.parent
        rel = file.relative_to(root)
        parts = list(rel.with_suffix("").parts)
        if parts and parts[-1] == "__init__":
            parts.pop()
        return cls(module_file=file, src_root=root, module_name=".".join(parts))


@dataclass
class Settings:
    # --- LLM ---
    llm: str = "mock"                      # mock | anthropic | openai | ollama | groq | mistral | nvidia
    model: str | None = None               # défaut selon le fournisseur ou $AITESTGEN_MODEL
    temperature: float | None = 0.2
    max_output_tokens: int = 8000
    # --- Boucle de renforcement ---
    iterations: int = 2                    # nombre de tours « mutants survivants -> IA »
    max_repair: int = 2                    # tentatives de réparation d'une suite invalide
    max_survivors_in_prompt: int = 25
    target_score: float = 0.95             # arrêt anticipé si le mutation score l'atteint
    use_hypothesis: bool = False
    # --- Mutation testing ---
    mutation_engine: str = "builtin"       # builtin | mutmut
    workers: int = max(1, (os.cpu_count() or 2) - 0)
    mutant_timeout: float | None = None    # s ; défaut = max(10, 10 x durée de la suite)
    # --- Divers ---
    seed: int = 0
    out_dir: Path = Path("results")
    # Hypothèses de temps pour l'estimation « temps gagné » (À REMPLACER par vos mesures)
    manual_minutes_per_test: float = 4.0
    manual_minutes_per_fix: float = 2.0
    # Mock uniquement : proportion de cas volontairement faux (simule des hallucinations)
    mock_error_rate: float = 0.15

    def to_dict(self) -> dict:
        d = asdict(self)
        d["out_dir"] = str(self.out_dir)
        return d
