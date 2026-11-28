"""Plugin pytest minimal : enregistre le résultat de chaque test dans un fichier JSON.

Activé par le runner avec ``-p aitestgen.pytest_plugin`` ; le chemin du fichier de
sortie est donné par la variable d'environnement ``AITESTGEN_RESULT_FILE``.

Pour chaque test échoué on garde un court message et les « frames » de la trace
(fichier:ligne), utiles à la localisation de défauts par IA.
"""

from __future__ import annotations

import json
import os
import time

_results: dict[str, dict] = {}
_collect_errors: list[str] = []
_start = time.time()


def _short_message(report) -> str:
    text = getattr(report, "longreprtext", "") or ""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    errs = [ln for ln in lines if ln.lstrip().startswith("E ")]
    chosen = errs[:6] if errs else lines[-6:]
    return "\n".join(chosen)[:800]


def _frames(report) -> list[dict]:
    frames: list[dict] = []
    try:
        entries = report.longrepr.reprtraceback.reprentries
        for entry in entries:
            loc = getattr(entry, "reprfileloc", None)
            if loc is not None:
                frames.append({"path": str(loc.path), "line": int(loc.lineno)})
    except Exception:  # noqa: BLE001 - la trace est un bonus, jamais bloquante
        pass
    return frames


def pytest_runtest_logreport(report):
    nodeid = report.nodeid
    if report.when == "call":
        outcome = report.outcome  # passed | failed | skipped
    elif report.when in ("setup", "teardown") and report.outcome == "failed":
        outcome = "error"
    elif report.when == "setup" and report.outcome == "skipped":
        outcome = "skipped"
    else:
        return
    previous = _results.get(nodeid, {}).get("outcome")
    if previous in ("failed", "error"):
        return
    entry = {"outcome": outcome, "duration": getattr(report, "duration", 0.0)}
    if outcome in ("failed", "error"):
        entry["message"] = _short_message(report)
        entry["frames"] = _frames(report)
    _results[nodeid] = entry


def pytest_collectreport(report):
    if report.failed:
        _collect_errors.append(_short_message(report) or "collection error")


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("AITESTGEN_RESULT_FILE")
    if not path:
        return
    payload = {
        "tests": _results,
        "collect_errors": _collect_errors,
        "exitstatus": int(exitstatus),
        "duration": time.time() - _start,
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
