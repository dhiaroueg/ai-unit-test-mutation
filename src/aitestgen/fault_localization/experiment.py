"""Expérience de localisation de défauts : bugs injectés -> SBFL (Tarantula, Ochiai) vs IA.

Protocole
  1. On génère les mutants du module ; on retient ceux qui font échouer AU MOINS un test
     de la suite de référence mais pas tous (condition nécessaire pour un spectre exploitable).
     Un mutant retenu = un « bug injecté » dont la ligne fautive est connue (vérité terrain).
  2. Pour chaque bug : exécution avec couverture PAR TEST (contextes coverage.py) -> spectre ->
     scores Tarantula / Ochiai -> rang de la ligne fautive.
  3. La même situation (code bogué + tests en échec) est soumise à l'IA, qui renvoie une liste
     ordonnée de lignes suspectes (JSON). Mode « hybrid » : l'IA reçoit aussi l'indice Ochiai.
  4. Métriques : Top-N (la ligne fautive est dans les N premières), EXAM (part du code à lire).

Les bugs étant des mutants, la méthode est applicable à n'importe quel jeu (BugsInPy compris) tant
que l'on fournit : code bogué, tests, ligne(s) fautive(s) — voir docs/ARCHITECTURE.md.
"""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

from aitestgen.config import Settings, Target
from aitestgen.fault_localization import sbfl
from aitestgen.fault_localization.ai_localizer import ai_localize
from aitestgen.llm import TrackedLLM, make_client
from aitestgen.mutation.engine import generate_mutants
from aitestgen.runner import make_workspace, run_pytest


def _interleave_by_operator(mutants, rng: random.Random):
    groups: dict[str, list] = {}
    for m in mutants:
        groups.setdefault(m.operator, []).append(m)
    for g in groups.values():
        rng.shuffle(g)
    out = []
    while any(groups.values()):
        for op in sorted(groups):
            if groups[op]:
                out.append(groups[op].pop())
    return out


def run_fl_experiment(
    target: Target,
    tests_code: str,
    llm: TrackedLLM,
    cfg: Settings,
    out_dir: Path,
    max_bugs: int = 15,
    ai_modes: tuple[str, ...] = ("plain", "hybrid"),
    tie_break: str = "average",
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    source = target.module_file.read_text(encoding="utf-8")
    rng = random.Random(cfg.seed)
    ws = make_workspace(target.src_root, tests_code, hypothesis=cfg.use_hypothesis)
    module_path = ws.module_path(target.rel_path)
    base = run_pytest(ws, cov_target=module_path)
    if not base.ok:
        ws.cleanup()
        raise SystemExit("La suite de référence doit être verte sur le code d'origine.")
    timeout = max(20.0, base.duration * 10)

    candidates = _interleave_by_operator(generate_mutants(source, target.module_name), rng)
    print(f"  {len(candidates)} mutants candidats ; recherche de {max_bugs} bugs exploitables…", flush=True)
    bugs: list[dict] = []
    tried = 0
    for m in candidates:
        if len(bugs) >= max_bugs or tried >= max_bugs * 10:
            break
        tried += 1
        module_path.write_text(m.mutated_source, encoding="utf-8")
        run = run_pytest(ws, cov_target=module_path, per_test_context=True, timeout=timeout)
        failed, passed = run.failed_ids, run.passed_ids
        if run.timed_out or run.collect_errors or not failed or not passed or run.cov_json is None:
            continue
        spectrum = sbfl.spectrum_from_coverage(run.cov_json, run.tests)
        n_lines = len(spectrum.executable_lines)
        bug_lines = set(range(m.line, m.end_line + 1))
        entry: dict = {
            "id": m.id, "operator": m.operator, "function": m.function, "line": m.line,
            "diff": m.diff, "failed_tests": len(failed), "passed_tests": len(passed),
            "executable_lines": n_lines, "methods": {},
        }
        ochiai_scores = sbfl.suspiciousness(spectrum, "ochiai")
        for name in ("tarantula", "ochiai"):
            scores = sbfl.suspiciousness(spectrum, name)
            rank = sbfl.rank_of_bug(scores, bug_lines, tie_break)
            entry["methods"][name] = {"rank": rank, "exam": sbfl.exam_score(rank, n_lines)}

        failing_info = [
            {"test": n, "message": run.tests[n].get("message", ""), "frames": run.tests[n].get("frames", [])}
            for n in failed[:8]
        ]
        hint = sorted(((ln, s) for ln, s in ochiai_scores.items() if s > 0), key=lambda x: -x[1])[:10]
        for mode in ai_modes:
            suspects = ai_localize(
                llm, m.mutated_source, str(target.module_file), failing_info,
                hint if mode == "hybrid" else None, tag=f"fl/{target.name}/{m.id}/{mode}",
            )
            rank = sbfl.rank_in_list(suspects, bug_lines, n_lines)
            entry["methods"][f"ai_{mode}"] = {
                "rank": rank, "exam": sbfl.exam_score(rank, n_lines), "suspects": suspects,
            }
        bugs.append(entry)
        summary_line = ", ".join(f"{k}={v['rank']:.1f}" for k, v in entry["methods"].items())
        print(f"  bug {len(bugs):2d}/{max_bugs} {m.id:<28} L{m.line:<3} rangs : {summary_line}", flush=True)
    ws.cleanup()

    methods = sorted({k for b in bugs for k in b["methods"]}, key=lambda k: (k.startswith("ai"), k))
    aggregate = {
        k: sbfl.summarize([b["methods"][k]["exam"] for b in bugs], [b["methods"][k]["rank"] for b in bugs])
        for k in methods
    }
    result = {
        "target": target.module_name, "llm": llm.name, "tie_break": tie_break, "tried_mutants": tried,
        "bugs": bugs, "aggregate": aggregate, "llm_stats": llm.stats.to_dict(),
    }
    (out_dir / f"fl_{target.name}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    write_fl_report(result, out_dir / f"FL_REPORT_{target.name}.md")
    return result


LABELS = {
    "tarantula": "Tarantula (SBFL)", "ochiai": "Ochiai (SBFL)",
    "ai_plain": "IA seule (code + tests en échec)", "ai_hybrid": "IA + indice Ochiai (hybride)",
}


def write_fl_report(result: dict, path: Path) -> None:
    agg = result["aggregate"]
    L = [f"# Localisation de défauts – `{result['target']}`\n",
         f"_Modèle : `{result['llm']}` – {len(result['bugs'])} bugs injectés – ex-aequo : `{result['tie_break']}`_\n"]
    if result["llm"].startswith("mock"):
        L.append("> ⚠️ Moteur `mock` : la « localisation IA » n'est qu'une heuristique de base (lignes de la trace / "
                 "fonction citée dans les tests). Ne pas l'interpréter comme la performance d'un LLM.\n")
    L.append("## Résultats agrégés\n")
    L.append("Top-N = % de bugs dont la ligne fautive est parmi les N premières lignes proposées (↑ mieux) ; "
             "EXAM = part moyenne des lignes exécutables à lire avant de trouver le bug (↓ mieux).\n")
    L.append("| Méthode | Top-1 | Top-3 | Top-5 | Top-10 | Rang moyen | EXAM moyen |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for k, a in agg.items():
        L.append(f"| {LABELS.get(k, k)} | {a['top1_pct']} % | {a['top3_pct']} % | {a['top5_pct']} % | "
                 f"{a['top10_pct']} % | {a['mean_rank']} | {a['mean_exam']:.3f} |")
    L.append("\n## Détail par bug (rang de la ligne fautive ; ↓ mieux)\n")
    ks = list(agg)
    L.append("| Bug | Ligne | Tests ✗/✓ | " + " | ".join(LABELS.get(k, k) for k in ks) + " |")
    L.append("|---|---:|---:|" + "---:|" * len(ks))
    for b in result["bugs"]:
        cells = " | ".join(f"{b['methods'][k]['rank']:.1f}" if k in b["methods"] else "–" for k in ks)
        L.append(f"| `{b['id']}` | {b['line']} | {b['failed_tests']}/{b['passed_tests']} | {cells} |")
    L.append("\n## Lecture critique (à discuter dans le rapport)\n")
    L.append("- Les bugs injectés sont des **mutations d'une seule ligne** : plus faciles que des défauts réels (multi-lignes, "
             "omissions de code). Une validation sur BugsInPy est recommandée.\n"
             "- Le SBFL dépend de la **qualité de la suite** : peu de tests passants ou une couverture uniforme donnent "
             "beaucoup d'ex-aequo (voir le choix `tie-break`).\n"
             "- Une IA qui voit le code et les messages d'échec peut raisonner sur la **sémantique** (que le SBFL ignore) ; "
             "mais elle peut aussi halluciner des numéros de ligne : d'où la validation JSON et le mode hybride.\n"
             "- Mesurer aussi le **coût** (tokens, temps) : le SBFL est quasi gratuit une fois la couverture collectée.\n")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run_fl_cli(args, targets: list[Target], settings_factory) -> int:
    if len(targets) != 1:
        raise SystemExit("La commande fl s'applique à un seul module (--source).")
    settings: Settings = settings_factory(args)
    run_name = args.run_name or f"{time.strftime('%Y%m%d-%H%M%S')}_fl_{settings.llm}"
    out_dir = settings.out_dir / run_name
    llm = TrackedLLM(make_client(settings), out_dir / "llm_calls.jsonl")
    tests_code = Path(args.tests).read_text(encoding="utf-8")
    modes = ("plain", "hybrid") if args.ai_mode == "both" else (args.ai_mode,)
    print(f"Localisation de défauts – {targets[0].module_name} | LLM : {llm.name} | modes IA : {', '.join(modes)}")
    result = run_fl_experiment(targets[0], tests_code, llm, settings, out_dir, args.max_bugs, modes, args.tie_break)
    print()
    for k, a in result["aggregate"].items():
        print(f"  {LABELS.get(k, k):<38} Top-1 {a['top1_pct']:5.1f}%  Top-3 {a['top3_pct']:5.1f}%  "
              f"Top-5 {a['top5_pct']:5.1f}%  EXAM {a['mean_exam']:.3f}")
    print(f"\nRapport : {out_dir / ('FL_REPORT_' + targets[0].name + '.md')}")
    return 0
