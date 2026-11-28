"""Localisation de défauts par spectre (SBFL) : Tarantula et Ochiai + métriques Top-N / EXAM.

Notations pour une ligne donnée :
    ef / ep : nombre de tests ÉCHOUÉS / RÉUSSIS qui exécutent la ligne
    nf / np : nombre de tests échoués / réussis qui ne l'exécutent PAS

    Tarantula = (ef/F) / ( ef/F + ep/P )            avec F = ef+nf, P = ep+np
    Ochiai    = ef / sqrt( F * (ef + ep) )
"""

from __future__ import annotations

import math
from dataclasses import dataclass


def tarantula(ef: int, nf: int, ep: int, np_: int) -> float:
    failed, passed = ef + nf, ep + np_
    fr = ef / failed if failed else 0.0
    pr = ep / passed if passed else 0.0
    return fr / (fr + pr) if (fr + pr) > 0 else 0.0


def ochiai(ef: int, nf: int, ep: int, np_: int) -> float:
    denom = math.sqrt((ef + nf) * (ef + ep))
    return ef / denom if denom > 0 else 0.0


FORMULAS = {"tarantula": tarantula, "ochiai": ochiai}


@dataclass
class Spectrum:
    """Couverture par test : ``covered[ligne] = ensemble des tests qui l'exécutent``."""

    covered: dict[int, set[str]]
    passed: set[str]
    failed: set[str]
    executable_lines: set[int]


def spectrum_from_coverage(cov_json: dict, outcomes: dict[str, dict]) -> Spectrum:
    """Construit le spectre depuis un JSON coverage.py (``show_contexts``) et les verdicts de tests.

    Le contexte vide ``""`` correspond au code exécuté à l'import (définitions, constantes) :
    il est exécuté par TOUS les tests.
    """
    passed = {n for n, t in outcomes.items() if t["outcome"] == "passed"}
    failed = {n for n, t in outcomes.items() if t["outcome"] in ("failed", "error")}
    everyone = passed | failed
    info = next(iter(cov_json["files"].values()))
    contexts: dict[str, list[str]] = info.get("contexts", {})
    covered: dict[int, set[str]] = {}
    for line_str, ctxs in contexts.items():
        tests: set[str] = set()
        for c in ctxs:
            if c == "":
                tests |= everyone
            else:
                tests.add(c.rsplit("|", 1)[0])
        covered[int(line_str)] = tests & everyone
    executable = set(info.get("executed_lines", [])) | set(info.get("missing_lines", []))
    return Spectrum(covered, passed, failed, executable)


def suspiciousness(spectrum: Spectrum, formula: str) -> dict[int, float]:
    """Score de suspicion de chaque ligne exécutable (0 pour les lignes jamais exécutées)."""
    fn = FORMULAS[formula]
    total_f, total_p = len(spectrum.failed), len(spectrum.passed)
    scores: dict[int, float] = {}
    for line in spectrum.executable_lines:
        tests = spectrum.covered.get(line, set())
        ef = len(tests & spectrum.failed)
        ep = len(tests & spectrum.passed)
        scores[line] = fn(ef, total_f - ef, ep, total_p - ep)
    return scores


def rank_of_bug(scores: dict[int, float], bug_lines: set[int], tie_break: str = "average") -> float:
    """Rang (1 = meilleur) de la meilleure ligne fautive dans le classement par score décroissant.

    ``tie_break`` : comment compter les ex-aequo — ``best`` (optimiste), ``average`` (moyenne,
    défaut) ou ``worst`` (pessimiste : la ligne fautive est placée après tous ses ex-aequo).
    """
    best: float | None = None
    for line in bug_lines:
        if line not in scores:
            continue
        s = scores[line]
        higher = sum(1 for v in scores.values() if v > s)
        equal = sum(1 for v in scores.values() if v == s)  # inclut la ligne elle-même
        if tie_break == "best":
            r = higher + 1
        elif tie_break == "worst":
            r = higher + equal
        else:
            r = higher + (equal + 1) / 2
        best = r if best is None else min(best, r)
    return best if best is not None else float(len(scores) + 1)


def rank_in_list(suspects: list[int], bug_lines: set[int], n_lines: int) -> float:
    """Rang de la première ligne fautive dans la liste ordonnée proposée par l'IA."""
    for i, line in enumerate(suspects, 1):
        if line in bug_lines:
            return float(i)
    return float(n_lines + 1)


def exam_score(rank: float, n_lines: int) -> float:
    """EXAM = part du code (en lignes exécutables) à examiner avant de trouver le défaut (↓ mieux)."""
    return min(1.0, rank / n_lines) if n_lines else 1.0


def summarize(per_bug: list[float], ranks: list[float], ns: tuple[int, ...] = (1, 3, 5, 10)) -> dict:
    """Agrège : Top-N (nombre et %), EXAM moyen, rang moyen."""
    n = len(ranks)
    out: dict = {"bugs": n}
    for k in ns:
        hits = sum(1 for r in ranks if r <= k)
        out[f"top{k}"] = hits
        out[f"top{k}_pct"] = round(100 * hits / n, 1) if n else 0.0
    out["mean_rank"] = round(sum(ranks) / n, 2) if n else 0.0
    out["mean_exam"] = round(sum(per_bug) / n, 4) if n else 0.0
    return out
