"""Pipeline principal : générer -> valider/réparer -> mesurer -> renforcer (boucle de mutants).

Architecture : UN agent LLM (aucun framework) jouant successivement 3 rôles via des prompts
différents (generate / repair / improve) et piloté par un orchestrateur déterministe en Python.
Choix justifié dans docs/ARCHITECTURE.md : boucle courte et traçable, coût et variance
faibles, chaque appel est journalisé (llm_calls.jsonl) pour l'analyse critique du rapport.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from itertools import zip_longest
from pathlib import Path

from aitestgen import prompts
from aitestgen.codeutil import (check_syntax, extract_code, list_test_functions, number_lines,
                                prune_tests)
from aitestgen.config import Settings, Target
from aitestgen.llm import LLMRequest, TrackedLLM
from aitestgen.mutation import MutationResult, run_mutation
from aitestgen.runner import PytestRun, coverage_summary, make_workspace, run_pytest


def _display_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return path.name


def log(msg: str) -> None:
    print(msg, flush=True)


@dataclass
class IterationRecord:
    iteration: int
    accepted: bool = True
    note: str = ""
    n_collected: int = 0
    n_test_functions: int = 0
    first_run_collected: int = 0
    first_run_failed: int = 0
    repair_attempts: int = 0
    syntax_errors: int = 0
    pruned_tests: list[str] = field(default_factory=list)
    line_cov: float = 0.0
    branch_cov: float = 0.0
    statements: int = 0
    missing_lines: list[int] = field(default_factory=list)
    mutation: dict = field(default_factory=dict)
    survivors: list[dict] = field(default_factory=list)
    llm: dict = field(default_factory=dict)
    seconds: dict = field(default_factory=dict)
    test_file: str = ""

    @property
    def first_run_fail_rate(self) -> float:
        return self.first_run_failed / self.first_run_collected if self.first_run_collected else 0.0

    def to_dict(self) -> dict:
        d = self.__dict__.copy()
        d["first_run_fail_rate"] = round(self.first_run_fail_rate, 4)
        return d


class Pipeline:
    def __init__(self, llm: TrackedLLM, settings: Settings, run_dir: Path):
        self.llm = llm
        self.cfg = settings
        self.run_dir = run_dir

    # ------------------------------------------------------------------ utilitaires
    def _call(self, role: str, user: str, ctx: dict, tag: str) -> str | None:
        req = LLMRequest(role=role, system=prompts.system_prompt(self.cfg.use_hypothesis), user=user, context=ctx)
        try:
            resp = self.llm.complete(req, tag=tag)
        except Exception as exc:  # noqa: BLE001 - erreurs réseau/quota : on le signale, on continue
            log(f"    ! appel LLM en échec ({role}) : {exc}")
            return None
        code = extract_code(resp.text)
        if code is None:
            log(f"    ! réponse sans bloc de code ({role})")
        return code

    def _run_suite(self, target: Target, code: str, coverage: bool = False, timeout: float = 300) -> PytestRun:
        ws = make_workspace(target.src_root, code, hypothesis=self.cfg.use_hypothesis)
        try:
            cov_target = ws.module_path(target.rel_path) if coverage else None
            return run_pytest(ws, cov_target=cov_target, timeout=timeout)
        finally:
            ws.cleanup()

    @staticmethod
    def _describe_problem(run: PytestRun) -> str:
        parts = []
        for err in run.collect_errors:
            parts.append(f"[collection error]\n{err}")
        for nodeid in run.failed_ids[:12]:
            t = run.tests[nodeid]
            parts.append(f"[FAILED] {nodeid}\n{t.get('message', '')}")
        if not parts:
            parts.append(run.stdout[-1500:] or "pytest exited with a non-zero status without a report")
        return "\n\n".join(parts)

    @staticmethod
    def _base_names(nodeids: list[str]) -> set[str]:
        return {re.split(r"[\[\s]", n.split("::")[-1])[0] for n in nodeids}

    # ------------------------------------------------------------------ validation / réparation
    def stabilize(self, target: Target, source: str, code: str, rec: IterationRecord, tag: str) -> str | None:
        """Rend la suite exécutable et verte sur le code d'origine (réparation LLM puis élagage)."""
        first = True
        for attempt in range(self.cfg.max_repair + 1):
            err = check_syntax(code)
            failed_ids: list[str] = []
            if err:
                rec.syntax_errors += 1
                problem = f"SyntaxError: {err}"
                if first:
                    first = False
                    rec.first_run_collected, rec.first_run_failed = 1, 1
            else:
                run = self._run_suite(target, code)
                if first:
                    first = False
                    rec.first_run_collected = max(len(run.tests), 1)
                    rec.first_run_failed = len(run.failed_ids) + (1 if run.collect_errors else 0)
                if run.ok:
                    return code
                problem = self._describe_problem(run)
                failed_ids = run.failed_ids
            if attempt == self.cfg.max_repair:
                break
            rec.repair_attempts += 1
            log(f"    réparation {rec.repair_attempts}/{self.cfg.max_repair} ({len(failed_ids) or 'erreur de collecte/exécution'} problème(s))")
            fixed = self._call(
                "repair", prompts.repair_prompt(target, source, code, problem),
                {"module_name": target.module_name, "source": source, "src_root": target.src_root,
                 "failed_tests": failed_ids}, tag=f"{tag}/repair{attempt + 1}",
            )
            if fixed:
                code = fixed

        # Réparation épuisée : on supprime les tests encore invalides plutôt que de garder des faux.
        for _ in range(3):
            if check_syntax(code):
                return None
            run = self._run_suite(target, code)
            if run.ok:
                return code
            if run.collect_errors and not run.tests:
                return None
            names = self._base_names(run.failed_ids)
            if not names:
                return None
            rec.pruned_tests += sorted(names)
            code = prune_tests(code, names)
            log(f"    élagage de {len(names)} test(s) invalide(s) : {', '.join(sorted(names))[:120]}")
            if not list_test_functions(code):
                return None
        run = self._run_suite(target, code)
        return code if run.ok else None

    # ------------------------------------------------------------------ évaluation
    def evaluate(self, target: Target, code: str, rec: IterationRecord) -> MutationResult:
        t0 = time.time()
        run = self._run_suite(target, code, coverage=True)
        cov = coverage_summary(run.cov_json)
        rec.n_collected = len(run.tests)
        rec.n_test_functions = len(self._base_names(list(run.tests)))
        rec.line_cov, rec.branch_cov, rec.statements = cov["line"], cov["branch"], cov["statements"]
        rec.missing_lines = cov["missing_lines"]
        t1 = time.time()
        log(f"    couverture : lignes {cov['line']:.0%}, branches {cov['branch']:.0%} "
            f"({rec.n_collected} tests) – mutation en cours…")
        last = [0.0]

        def progress(done: int, total: int) -> None:
            if time.time() - last[0] > 10:
                last[0] = time.time()
                log(f"      mutants {done}/{total}")

        mut = run_mutation(target, code, self.cfg, baseline_duration=run.duration, progress=progress)
        rec.mutation = mut.summary()
        rec.survivors = [m.to_dict() for m in mut.survivors]
        rec.seconds["coverage"] = round(t1 - t0, 2)
        rec.seconds["mutation"] = round(time.time() - t1, 2)
        log(f"    mutation : score {mut.score:.1%} ({mut.killed + mut.timeout}/{mut.killed + mut.timeout + mut.survived} "
            f"détectés, {mut.survived} survivants, {mut.duration:.0f}s)")
        return mut

    def _select_survivors(self, source: str, mut: MutationResult, previous_ids: set[str]) -> list[dict]:
        lines = source.splitlines()
        by_func: dict[str, list] = {}
        for m in mut.survivors:
            by_func.setdefault(m.function, []).append(m)
        # tourniquet entre fonctions pour couvrir tout le module avec un prompt de taille bornée
        ordered = [m for group in zip_longest(*by_func.values()) for m in group if m is not None]
        chosen = []
        for m in ordered[: self.cfg.max_survivors_in_prompt]:
            lo, hi = max(1, m.line - 2), min(len(lines), m.end_line + 2)
            ctx = "\n".join(f"{i:4d} | {lines[i - 1]}" for i in range(lo, hi + 1))
            chosen.append({
                "id": m.id, "function": m.function, "line": m.line, "operator": m.operator,
                "diff": m.diff, "context": ctx, "retargeted": m.id in previous_ids,
            })
        return chosen

    # ------------------------------------------------------------------ orchestration
    def run_target(self, target: Target) -> dict:
        source = target.module_file.read_text(encoding="utf-8")
        tdir = self.run_dir / target.name
        tdir.mkdir(parents=True, exist_ok=True)
        records: list[IterationRecord] = []
        test_name = f"test_{target.name}.py"
        log(f"\n=== {target.module_name} ({target.module_file.name}) ===")

        # ---- itération 0 : génération initiale
        log("  [0] génération initiale")
        snap = self.llm.snapshot()
        t0 = time.time()
        rec = IterationRecord(iteration=0)
        code = self._call(
            "generate", prompts.generate_prompt(target, source),
            {"module_name": target.module_name, "source": source, "src_root": target.src_root},
            tag=f"{target.name}/generate",
        )
        rec.seconds["llm_generate"] = round(time.time() - t0, 2)
        code = self.stabilize(target, source, code, rec, f"{target.name}/it0") if code else None
        if code is None:
            log("  ✗ aucune suite exploitable n'a pu être produite")
            rec.note = "génération échouée"
            rec.accepted = False
            records.append(rec)
            return self._finalize(target, tdir, records, test_name)
        mut = self.evaluate(target, code, rec)
        self._save_iteration(tdir, rec, code, test_name, mut, self.llm.snapshot().minus(snap))
        records.append(rec)
        best_code, best_mut, best_rec = code, mut, rec
        targeted: set[str] = set()

        # ---- itérations 1..K : mutants survivants -> IA
        for it in range(1, self.cfg.iterations + 1):
            if best_mut.score >= self.cfg.target_score or not best_mut.survivors:
                log(f"  arrêt : mutation score {best_mut.score:.0%} (objectif {self.cfg.target_score:.0%})")
                break
            log(f"  [{it}] renforcement à partir de {len(best_mut.survivors)} mutants survivants")
            snap = self.llm.snapshot()
            rec = IterationRecord(iteration=it)
            survivors = self._select_survivors(source, best_mut, targeted)
            targeted |= {s["id"] for s in survivors}
            t0 = time.time()
            new_code = self._call(
                "improve",
                prompts.improve_prompt(target, source, best_code, survivors, best_mut.score, it),
                {"module_name": target.module_name, "source": source, "src_root": target.src_root,
                 "survivors": survivors}, tag=f"{target.name}/improve{it}",
            )
            rec.seconds["llm_improve"] = round(time.time() - t0, 2)
            new_code = self.stabilize(target, source, new_code, rec, f"{target.name}/it{it}") if new_code else None
            if new_code is None:
                rec.accepted, rec.note = False, "suite invalide : itération ignorée"
                self._save_iteration(tdir, rec, best_code, test_name, None, self.llm.snapshot().minus(snap))
                records.append(rec)
                log("    ✗ suite invalide, on garde la précédente")
                continue
            mut = self.evaluate(target, new_code, rec)
            if mut.score + 1e-9 < best_mut.score:
                rec.accepted, rec.note = False, "mutation score en baisse : itération rejetée"
                log("    ✗ score en baisse, itération rejetée")
            else:
                best_code, best_mut, best_rec = new_code, mut, rec
            self._save_iteration(tdir, rec, new_code, test_name, mut, self.llm.snapshot().minus(snap))
            records.append(rec)

        (tdir / "final").mkdir(exist_ok=True)
        (tdir / "final" / test_name).write_text(best_code, encoding="utf-8")
        return self._finalize(target, tdir, records, test_name, best_rec)

    def _save_iteration(self, tdir: Path, rec: IterationRecord, code: str, test_name: str,
                        mut: MutationResult | None, llm_delta) -> None:
        d = tdir / f"iter{rec.iteration}"
        d.mkdir(exist_ok=True)
        (d / test_name).write_text(code, encoding="utf-8")
        rec.test_file = str((d / test_name).relative_to(self.run_dir))
        rec.llm = llm_delta.to_dict()
        (d / "metrics.json").write_text(json.dumps(rec.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
        if mut is not None:
            (d / "mutants.json").write_text(json.dumps(mut.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")

    def _finalize(self, target: Target, tdir: Path, records: list[IterationRecord], test_name: str,
                  best: IterationRecord | None = None) -> dict:
        first = records[0]
        final = best or first
        total_llm = {k: sum(r.llm.get(k, 0) for r in records) for k in ("calls", "input_tokens", "output_tokens", "seconds")}
        repairs = sum(r.repair_attempts for r in records)
        pruned = sum(len(r.pruned_tests) for r in records)
        # Temps HUMAIN : écrire à la main (hypothèse) vs attendre le LLM + corriger les tests défectueux (hypothèse).
        # Le temps machine (couverture + mutation) est tracé à part : il ne mobilise pas la personne.
        manual = final.n_test_functions * self.cfg.manual_minutes_per_test
        ai_min = total_llm["seconds"] / 60
        machine_min = sum(r.seconds.get("coverage", 0) + r.seconds.get("mutation", 0) for r in records) / 60
        fix_min = (repairs + pruned) * self.cfg.manual_minutes_per_fix
        summary = {
            "target": target.name, "module": target.module_name, "source_file": _display_path(target.module_file),
            "llm": self.llm.name, "settings": self.cfg.to_dict(),
            "before": first.to_dict(), "after": final.to_dict(),
            "iterations": [r.to_dict() for r in records],
            "totals": {
                "llm": total_llm, "repair_attempts": repairs, "pruned_tests": pruned,
                "time_estimate_min": {
                    "manual_writing": round(manual, 1), "ai_pipeline": round(ai_min, 1),
                    "machine_eval": round(machine_min, 1),
                    "manual_fixing": round(fix_min, 1),
                    "saved": round(manual - ai_min - fix_min, 1),
                    "assumptions": {"min_per_test": self.cfg.manual_minutes_per_test,
                                    "min_per_fix": self.cfg.manual_minutes_per_fix},
                },
            },
            "final_tests": str((tdir / "final" / test_name).relative_to(self.run_dir)) if (tdir / "final").exists() else None,
        }
        (tdir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        m0, m1 = first.mutation or {}, final.mutation or {}
        if m0:
            log(f"  => mutation score {m0.get('score', 0):.1%} -> {m1.get('score', 0):.1%} | "
                f"couverture lignes {first.line_cov:.0%} -> {final.line_cov:.0%} | "
                f"branches {first.branch_cov:.0%} -> {final.branch_cov:.0%}")
        return summary
