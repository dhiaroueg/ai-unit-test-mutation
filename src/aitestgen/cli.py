"""Interface en ligne de commande : ``python -m aitestgen <commande>``.

Commandes
  run       pipeline complet (générer -> valider -> mesurer -> renforcer) sur un ou plusieurs modules
  evaluate  mesure une suite de tests EXISTANTE (couverture + mutation score)
  fl        extension bonus : localisation de défauts (Tarantula / Ochiai vs IA)
  report    (re)génère REPORT.md / summary.csv / chart.png d'un dossier de run
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from aitestgen.config import Settings, Target
from aitestgen.envfile import load_env

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXAMPLES_DIR = PROJECT_ROOT / "examples" / "targets"


def _add_common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--source", action="append", default=[], metavar="FICHIER.py",
                   help="module Python à tester (répétable)")
    p.add_argument("--all", action="store_true", help="tous les modules de examples/targets/")
    p.add_argument("--src-root", metavar="DOSSIER",
                   help="racine d'import (défaut : dossier du module)")
    p.add_argument("--engine", choices=["builtin", "mutmut"], default="builtin", help="moteur de mutation")
    p.add_argument("--workers", type=int, default=None, help="processus parallèles pour la mutation")
    p.add_argument("--mutant-timeout", type=float, default=None, help="timeout par mutant (s)")
    p.add_argument("--use-hypothesis", action="store_true", help="autoriser les tests Hypothesis")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="results", help="dossier de sortie")


def _add_llm(p: argparse.ArgumentParser) -> None:
    p.add_argument("--llm", default=os.environ.get("LLM_PROVIDER", "mock").strip().lower(),
                   choices=["mock", "anthropic", "openai", "ollama", "groq", "mistral", "nvidia"],
                   help="fournisseur (défaut : $LLM_PROVIDER du .env, sinon mock ; mock = heuristique, PAS un LLM)")
    p.add_argument("--model", default=None, help="nom du modèle (sinon $AITESTGEN_MODEL ou défaut du fournisseur)")
    p.add_argument("--temperature", type=float, default=0.2)
    p.add_argument("--mock-error-rate", type=float, default=0.15,
                   help="[mock] proportion de valeurs attendues volontairement fausses")


def _targets(args) -> list[Target]:
    files = [Path(f) for f in args.source]
    if args.all:
        files += sorted(p for p in EXAMPLES_DIR.glob("*.py") if p.name != "__init__.py")
    if not files:
        raise SystemExit("Précisez --source FICHIER.py (répétable) ou --all.")
    return [Target.from_file(f, args.src_root) for f in files]


def _settings(args, **extra) -> Settings:
    s = Settings(
        llm=getattr(args, "llm", "mock"), model=getattr(args, "model", None),
        temperature=getattr(args, "temperature", 0.2),
        mutation_engine=args.engine, use_hypothesis=args.use_hypothesis, seed=args.seed,
        out_dir=Path(args.out), mutant_timeout=args.mutant_timeout,
        mock_error_rate=getattr(args, "mock_error_rate", 0.15), **extra,
    )
    if args.workers:
        s.workers = args.workers
    return s


def cmd_run(args) -> int:
    from aitestgen.llm import TrackedLLM, make_client
    from aitestgen.pipeline import Pipeline
    from aitestgen.report import build_report

    settings = _settings(args, iterations=args.iterations, max_repair=args.max_repair,
                         target_score=args.target_score, max_survivors_in_prompt=args.max_survivors,
                         manual_minutes_per_test=args.manual_minutes_per_test,
                         manual_minutes_per_fix=args.manual_minutes_per_fix)
    targets = _targets(args)
    run_name = args.run_name or f"{time.strftime('%Y%m%d-%H%M%S')}_{settings.llm}"
    run_dir = settings.out_dir / run_name
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "config.json").write_text(json.dumps(settings.to_dict(), indent=2), encoding="utf-8")

    client = make_client(settings)
    llm = TrackedLLM(client, run_dir / "llm_calls.jsonl")
    print(f"Run : {run_dir}  |  LLM : {llm.name}  |  moteur de mutation : {settings.mutation_engine}"
          f"  |  workers : {settings.workers}")
    if settings.llm == "mock":
        print("⚠ moteur MOCK (heuristique, pas un LLM) : résultats valables pour valider la chaîne d'outils seulement.")
    pipe = Pipeline(llm, settings, run_dir)
    for t in targets:
        pipe.run_target(t)
    report = build_report(run_dir)
    print(f"\nRapport : {report}")
    return 0


def cmd_evaluate(args) -> int:
    from aitestgen.pipeline import IterationRecord, Pipeline
    from aitestgen.llm import TrackedLLM, make_client

    settings = _settings(args)
    (target,) = _targets(args)[:1]
    code = Path(args.tests).read_text(encoding="utf-8")
    pipe = Pipeline(TrackedLLM(make_client(Settings(llm="mock"))), settings, Path(args.out))
    rec = IterationRecord(iteration=0)
    run = pipe._run_suite(target, code)
    if not run.ok:
        print("✗ la suite ne passe pas sur le code d'origine :\n" + pipe._describe_problem(run))
        return 1
    mut = pipe.evaluate(target, code, rec)
    out = {"line_cov": rec.line_cov, "branch_cov": rec.branch_cov, "tests": rec.n_collected,
           "mutation": mut.summary(), "survivors": [m.to_dict() for m in mut.survivors]}
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for m in mut.survivors[:20]:
        print(f"  survivant {m.id}  {m.function}  L{m.line}  {m.diff.replace(chr(10), ' | ')}")
    return 0


def cmd_fl(args) -> int:
    from aitestgen.fault_localization.experiment import run_fl_cli

    return run_fl_cli(args, _targets(args), _settings)


def cmd_ui(args) -> int:
    from aitestgen.ui.server import serve

    return serve(port=args.port, open_browser=not args.no_browser)


def cmd_report(args) -> int:
    from aitestgen.report import build_report

    print(build_report(args.run))
    return 0


def main(argv: list[str] | None = None) -> int:
    load_env()  # lit .env AVANT la construction du parseur (LLM_PROVIDER sert de défaut à --llm)
    parser = argparse.ArgumentParser(prog="aitestgen", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("run", help="pipeline complet de génération + renforcement")
    _add_common(p)
    _add_llm(p)
    p.add_argument("--iterations", type=int, default=2, help="tours de renforcement par mutants survivants")
    p.add_argument("--max-repair", type=int, default=2, help="tentatives de réparation par suite invalide")
    p.add_argument("--max-survivors", type=int, default=25, help="survivants maximum envoyés dans un prompt")
    p.add_argument("--target-score", type=float, default=0.95, help="arrêt anticipé à ce mutation score")
    p.add_argument("--run-name", default=None)
    p.add_argument("--manual-minutes-per-test", type=float, default=4.0,
                   help="hypothèse : minutes pour écrire un test à la main")
    p.add_argument("--manual-minutes-per-fix", type=float, default=2.0,
                   help="hypothèse : minutes pour corriger un test défectueux")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("evaluate", help="mesurer une suite de tests existante")
    _add_common(p)
    p.add_argument("--tests", required=True, metavar="test_x.py")
    p.add_argument("--json", metavar="SORTIE.json")
    p.set_defaults(func=cmd_evaluate)

    p = sub.add_parser("fl", help="bonus : localisation de défauts SBFL vs IA")
    _add_common(p)
    _add_llm(p)
    p.add_argument("--tests", required=True, metavar="test_x.py", help="suite de tests de référence (oracle)")
    p.add_argument("--max-bugs", type=int, default=15, help="nombre de bugs injectés")
    p.add_argument("--ai-mode", choices=["plain", "hybrid", "both"], default="both",
                   help="plain = IA seule ; hybrid = IA + indice spectral ; both = les deux")
    p.add_argument("--tie-break", choices=["average", "worst", "best"], default="average",
                   help="gestion des ex-aequo dans le calcul du rang")
    p.add_argument("--run-name", default=None)
    p.set_defaults(func=cmd_fl)

    p = sub.add_parser("ui", help="interface web locale (choix du LLM, lancement, résultats)")
    p.add_argument("--port", type=int, default=8765, help="port local (défaut : 8765)")
    p.add_argument("--no-browser", action="store_true", help="ne pas ouvrir le navigateur automatiquement")
    p.set_defaults(func=cmd_ui)

    p = sub.add_parser("report", help="regénérer le rapport d'un run")
    p.add_argument("run", help="dossier results/<run>")
    p.set_defaults(func=cmd_report)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
