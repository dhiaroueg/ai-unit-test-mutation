"""Compare plusieurs runs (ex. modèles ou prompts différents) dans un seul tableau Markdown.

Usage :
    python scripts/compare_models.py results/run_claude results/run_gpt results/run_ollama
"""

import csv
import sys
from pathlib import Path


def load(run: Path) -> list[dict]:
    with (run / "summary.csv").open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main(runs: list[str]) -> None:
    if not runs:
        raise SystemExit(__doc__)
    print("| Run | Module | Tests | Cov. lignes | Mutation score (avant → après) | 1er run en échec | Réparations | Élagués | Tokens in/out | Temps LLM (s) |")
    print("|---|---|---:|---:|---|---:|---:|---:|---|---:|")
    for run in map(Path, runs):
        for r in load(run):
            print(f"| {run.name} | {r['module']} | {r['tests_after']} | {float(r['line_cov_after']) * 100:.0f} % "
                  f"| {float(r['mutation_score_before']) * 100:.0f} % → **{float(r['mutation_score_after']) * 100:.0f} %** "
                  f"| {float(r['first_run_fail_rate']) * 100:.0f} % | {r['repair_attempts']} | {r['pruned_tests']} "
                  f"| {r['input_tokens']}/{r['output_tokens']} | {r['llm_seconds']} |")


if __name__ == "__main__":
    main(sys.argv[1:])
