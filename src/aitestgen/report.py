"""Génération du rapport de résultats (Markdown + CSV + graphique) à partir d'un dossier de run."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path


def _num(x: float, nd: int = 1) -> str:
    """Nombre au format français (virgule décimale)."""
    return f"{x:.{nd}f}".replace(".", ",")


def _int(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def _pct(x: float | None) -> str:
    return "–" if x is None else f"{_num(x * 100)} %"


def _arrow(a: str, b: str) -> str:
    return f"{a} → {b}"


def load_summaries(run_dir: Path) -> list[dict]:
    out = []
    for p in sorted(run_dir.glob("*/summary.json")):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            continue
    return out


def _chart(run_dir: Path, summaries: list[dict]) -> Path | None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    rows = [s for s in summaries if s["before"].get("mutation")]
    if not rows:
        return None
    labels = [s["module"] for s in rows]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    x = range(len(rows))
    w = 0.38
    for ax, key, title in (
        (axes[0], "mutation", "Mutation score"),
        (axes[1], "line_cov", "Couverture de lignes"),
    ):
        def val(s, which):
            d = s[which]
            return (d["mutation"]["score"] if key == "mutation" else d["line_cov"]) * 100

        b = [val(s, "before") for s in rows]
        a = [val(s, "after") for s in rows]
        r1 = ax.bar([i - w / 2 for i in x], b, w, label="Avant (génération initiale)", color="#9aa5b1")
        r2 = ax.bar([i + w / 2 for i in x], a, w, label="Après renforcement", color="#2f7fd1")
        for rect in list(r1) + list(r2):
            ax.annotate(f"{rect.get_height():.0f}", (rect.get_x() + rect.get_width() / 2, rect.get_height()),
                        ha="center", va="bottom", fontsize=8)
        ax.set_xticks(list(x))
        ax.set_xticklabels(labels, rotation=15)
        ax.set_ylim(0, 110)
        ax.set_ylabel("%")
        ax.set_title(title)
        ax.spines[["top", "right"]].set_visible(False)
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, names, loc="upper center", ncol=2, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    path = run_dir / "chart.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def build_report(run_dir: str | Path) -> Path:
    run_dir = Path(run_dir)
    summaries = load_summaries(run_dir)
    if not summaries:
        raise SystemExit(f"Aucun summary.json trouvé dans {run_dir}")
    cfg_path = run_dir / "config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    llm = summaries[0].get("llm", "?")
    is_mock = llm.startswith("mock")

    L: list[str] = []
    L.append("# Rapport de résultats – tests unitaires générés par IA\n")
    L.append(f"_Généré le {datetime.now():%d/%m/%Y %H:%M} – modèle : `{llm}` – moteur de mutation : "
             f"`{summaries[0]['settings'].get('mutation_engine', 'builtin')}`_\n")
    if is_mock:
        L.append("> ⚠️ **Exécution avec le moteur `mock` (heuristique, ce n'est PAS un LLM).** Ces chiffres valident la "
                 "chaîne d'outils uniquement ; ils ne mesurent pas la qualité d'un modèle de langage. "
                 "Relancez avec `--llm anthropic|openai|ollama` pour vos résultats de projet.\n")

    # --- tableau 1
    L.append("## 1. Synthèse avant / après renforcement\n")
    L.append("| Module | Fonctions de test | Cas de test | Couverture lignes | Couverture branches | **Mutation score** | Mutants survivants |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    csv_rows = []
    for s in summaries:
        b, a = s["before"], s["after"]
        bm, am = b.get("mutation") or {}, a.get("mutation") or {}
        if not bm:
            L.append(f"| `{s['module']}` | – | – | – | – | génération échouée | – |")
            continue
        L.append(
            f"| `{s['module']}` | {_arrow(str(b['n_test_functions']), str(a['n_test_functions']))} "
            f"| {_arrow(str(b['n_collected']), str(a['n_collected']))} "
            f"| {_arrow(_pct(b['line_cov']), _pct(a['line_cov']))} "
            f"| {_arrow(_pct(b['branch_cov']), _pct(a['branch_cov']))} "
            f"| **{_arrow(_pct(bm['score']), _pct(am['score']))}** "
            f"| {_arrow(str(bm['survived']), str(am['survived']))} |"
        )
        csv_rows.append({
            "module": s["module"], "llm": s["llm"],
            "tests_before": b["n_collected"], "tests_after": a["n_collected"],
            "line_cov_before": round(b["line_cov"], 4), "line_cov_after": round(a["line_cov"], 4),
            "branch_cov_before": round(b["branch_cov"], 4), "branch_cov_after": round(a["branch_cov"], 4),
            "mutation_score_before": bm["score"], "mutation_score_after": am["score"],
            "mutants_total": am["total"], "survivors_before": bm["survived"], "survivors_after": am["survived"],
            "first_run_fail_rate": b["first_run_fail_rate"], "repair_attempts": s["totals"]["repair_attempts"],
            "pruned_tests": s["totals"]["pruned_tests"], "llm_calls": s["totals"]["llm"]["calls"],
            "input_tokens": s["totals"]["llm"]["input_tokens"], "output_tokens": s["totals"]["llm"]["output_tokens"],
            "llm_seconds": s["totals"]["llm"]["seconds"],
        })
    if csv_rows:
        with (run_dir / "summary.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(csv_rows[0]))
            w.writeheader()
            w.writerows(csv_rows)
        sb = sum(r["mutation_score_before"] for r in csv_rows) / len(csv_rows)
        sa = sum(r["mutation_score_after"] for r in csv_rows) / len(csv_rows)
        L.append(f"\nMoyenne des mutation scores : **{_pct(sb)} → {_pct(sa)}** "
                 f"(couverture de lignes moyenne : "
                 f"{_pct(sum(r['line_cov_before'] for r in csv_rows) / len(csv_rows))} → "
                 f"{_pct(sum(r['line_cov_after'] for r in csv_rows) / len(csv_rows))}).\n")
    chart = _chart(run_dir, summaries)
    if chart:
        L.append(f"![Avant/après]({chart.name})\n")

    # --- tableau 2 : par itération
    L.append("## 2. Évolution itération par itération\n")
    L.append("L'itération 0 est la génération initiale ; les suivantes renvoient les mutants survivants à l'IA.\n")
    L.append("| Module | Itér. | Statut | Tests | 1er run en échec | Réparations | Élagués | Cov. lignes | Cov. branches | Mutation score | Survivants |")
    L.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for s in summaries:
        for r in s["iterations"]:
            m = r.get("mutation") or {}
            status = "✅ acceptée" if r["accepted"] else f"❌ {r['note']}"
            L.append(
                f"| `{s['module']}` | {r['iteration']} | {status} | {r['n_collected']} "
                f"| {r['first_run_failed']}/{r['first_run_collected']} ({_pct(r['first_run_fail_rate'])}) "
                f"| {r['repair_attempts']} | {len(r['pruned_tests'])} "
                f"| {_pct(r['line_cov']) if m else '–'} | {_pct(r['branch_cov']) if m else '–'} "
                f"| {_pct(m['score']) if m else '–'} | {m.get('survived', '–')} |"
            )

    # --- tableau 3 : coût / temps
    L.append("\n## 3. Fiabilité de l'IA, coût et temps\n")
    L.append("Le **taux d'échec au premier run** mesure les tests générés qui échouent sur le code correct "
             "(valeur attendue halluciquée, mauvaise exception, import erroné…). C'est la métrique d'erreur directe de l'IA.\n")
    L.append("| Module | Appels LLM | Tokens (entrée / sortie) | Temps LLM | Réparations | Tests élagués | "
             "Écriture manuelle (estim.) | Correction humaine (estim.) | Temps machine (couv.+mutation) | **Gain humain estimé** |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for s in summaries:
        t, e = s["totals"], s["totals"]["time_estimate_min"]
        L.append(
            f"| `{s['module']}` | {t['llm']['calls']} | {_int(t['llm']['input_tokens'])} / {_int(t['llm']['output_tokens'])} "
            f"| {t['llm']['seconds']:.0f} s | {t['repair_attempts']} | {t['pruned_tests']} "
            f"| {_num(e['manual_writing'])} min | {_num(e['manual_fixing'])} min | {_num(e.get('machine_eval', 0))} min "
            f"| **{_num(e['saved'])} min** |"
        )
    a = summaries[0]["totals"]["time_estimate_min"]["assumptions"]
    L.append(f"\n_Gain humain estimé = écriture manuelle estimée − attente du LLM − correction humaine estimée. "
             f"Hypothèses (à remplacer par vos propres mesures chronométrées) : {_num(a['min_per_test'])} min pour écrire "
             f"un test à la main, {_num(a['min_per_fix'])} min par test défectueux à corriger/valider. "
             f"Le temps machine est indiqué mais n'est pas déduit._\n")

    # --- survivants persistants
    L.append("## 4. Mutants survivants après renforcement (équivalents probables ou tests manquants)\n")
    for s in summaries:
        surv = s["after"].get("survivors") or []
        L.append(f"### `{s['module']}` – {len(surv)} survivant(s)\n")
        if not surv:
            L.append("Aucun. 🎉\n")
            continue
        L.append("| Mutant | Fonction | Ligne | Opérateur | Modification |")
        L.append("|---|---|---:|---|---|")
        for m in surv[:15]:
            diff = m["diff"].replace("\n", " ⏎ ").replace("|", "\\|")
            L.append(f"| `{m['id']}` | `{m['function']}` | {m['line']} | {m['operator']} | `{diff[:110]}` |")
        if len(surv) > 15:
            L.append(f"\n… et {len(surv) - 15} autres (voir `{s['target']}/iter*/mutants.json`).")
        L.append("")

    L.append("## 5. Fichiers produits\n")
    L.append("- `<module>/iterN/test_*.py` : suite de tests à chaque itération ; `<module>/final/` : suite retenue.")
    L.append("- `<module>/iterN/mutants.json` : statut de chaque mutant ; `metrics.json` : métriques de l'itération.")
    L.append("- `llm_calls.jsonl` : **tous** les prompts et réponses (traçabilité pour le rapport).")
    L.append("- `summary.csv` : tableau exploitable dans Excel / pandas.")
    path = run_dir / "REPORT.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return path
