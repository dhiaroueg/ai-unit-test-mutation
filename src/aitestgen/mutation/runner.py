"""Exécution du mutation testing : un mutant = une copie modifiée du module, la suite
de tests est lancée dessus ; si au moins un test échoue le mutant est « tué »."""

from __future__ import annotations

import queue
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from aitestgen.config import Settings, Target
from aitestgen.mutation.engine import Mutant, generate_mutants
from aitestgen.runner import make_workspace, run_pytest

KILLED, SURVIVED, TIMEOUT, ERROR = "killed", "survived", "timeout", "error"


@dataclass
class MutantResult:
    id: str
    operator: str
    line: int
    end_line: int
    function: str
    status: str
    original: str
    replacement: str
    diff: str

    def to_dict(self) -> dict:
        return self.__dict__.copy()


@dataclass
class MutationResult:
    engine: str
    total: int = 0
    killed: int = 0
    survived: int = 0
    timeout: int = 0
    error: int = 0
    duration: float = 0.0
    mutants: list[MutantResult] = field(default_factory=list)

    @property
    def score(self) -> float:
        """Mutation score = mutants détectés / mutants valides (timeouts = détectés)."""
        detected = self.killed + self.timeout
        denom = detected + self.survived
        return detected / denom if denom else 1.0

    @property
    def survivors(self) -> list[MutantResult]:
        return [m for m in self.mutants if m.status == SURVIVED]

    def summary(self) -> dict:
        return {
            "engine": self.engine, "total": self.total, "killed": self.killed,
            "survived": self.survived, "timeout": self.timeout, "error": self.error,
            "score": round(self.score, 4), "duration_s": round(self.duration, 2),
        }

    def to_dict(self) -> dict:
        return {**self.summary(), "mutants": [m.to_dict() for m in self.mutants]}


def run_mutation(
    target: Target,
    test_code: str,
    settings: Settings,
    baseline_duration: float = 1.0,
    progress=None,
) -> MutationResult:
    """Mutation testing de ``target`` avec la suite ``test_code`` (moteur « builtin »)."""
    if settings.mutation_engine == "mutmut":
        from aitestgen.mutation.mutmut_backend import run_mutmut

        return run_mutmut(target, test_code, settings, progress=progress)

    start = time.time()
    source = target.module_file.read_text(encoding="utf-8")
    mutants = generate_mutants(source, target.module_name)
    result = MutationResult(engine="builtin", total=len(mutants))
    if not mutants:
        return result

    timeout = settings.mutant_timeout or max(10.0, baseline_duration * 10)
    n_workers = max(1, min(settings.workers, len(mutants)))

    # Un espace de travail par worker, réutilisé : seul le fichier muté est réécrit.
    slots: queue.Queue = queue.Queue()
    workspaces = []
    for _ in range(n_workers):
        ws = make_workspace(target.src_root, test_code)
        workspaces.append(ws)
        slots.put(ws)

    done = 0

    def evaluate(m: Mutant) -> MutantResult:
        nonlocal done
        ws = slots.get()
        try:
            (ws.src_dir / target.rel_path).write_text(m.mutated_source, encoding="utf-8")
            run = run_pytest(ws, fail_fast=True, timeout=timeout, collect_results=False)
        finally:
            slots.put(ws)
        if run.timed_out:
            status = TIMEOUT
        elif run.returncode == 0:
            status = SURVIVED
        elif run.returncode in (1, 2, 3):  # 1: échec(s) de test ; 2/3: import/collecte cassés par le mutant
            status = KILLED
        else:  # 4: usage, 5: aucun test collecté
            status = ERROR
        done += 1
        if progress:
            progress(done, len(mutants))
        return MutantResult(m.id, m.operator, m.line, m.end_line, m.function, status,
                            m.original, m.replacement, m.diff)

    try:
        with ThreadPoolExecutor(max_workers=n_workers) as pool:
            results = list(pool.map(evaluate, mutants))
    finally:
        for ws in workspaces:
            ws.cleanup()

    result.mutants = results
    for r in results:
        if r.status == KILLED:
            result.killed += 1
        elif r.status == SURVIVED:
            result.survived += 1
        elif r.status == TIMEOUT:
            result.timeout += 1
        else:
            result.error += 1
    result.duration = time.time() - start
    return result
