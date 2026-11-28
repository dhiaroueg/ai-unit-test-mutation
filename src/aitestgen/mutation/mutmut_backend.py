"""Backend « mutmut » : lance mutmut >= 3 et convertit ses résultats au format du projet.

Limites connues : mutmut 3 ne fonctionne pas sous Windows natif (utiliser WSL) ; le moteur
« builtin » reste disponible partout. Testé avec mutmut 3.9.

Comment on lit les résultats : mutmut écrit ``mutants/<module>.py.meta`` (JSON) contenant le
code de sortie de pytest pour chaque mutant ; les diffs sont obtenus avec ``mutmut show``.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from importlib import metadata
from pathlib import Path

from aitestgen.codeutil import function_ranges
from aitestgen.config import Settings, Target
from aitestgen.mutation.runner import ERROR, KILLED, SURVIVED, TIMEOUT, MutantResult, MutationResult
from aitestgen.runner import _IGNORE, CONFTEST

_KILLED_CODES = {1, 3}
_TIMEOUT_CODES = {36, 24, -24, 152, 255}
_SURVIVED_CODES = {0, 5, 33}   # 5/33 = « no tests » : code jamais exécuté par la suite = non détecté
MAX_DIFFS = 80                 # nombre maximal de survivants dont on récupère le diff


def _mutmut_version() -> tuple[int, int]:
    try:
        parts = metadata.version("mutmut").split(".")
        return int(parts[0]), int(parts[1])
    except Exception:  # noqa: BLE001
        return (3, 0)


def _config(rel: str, extra_copy: list[str]) -> str:
    also = ", ".join(json.dumps(x) for x in extra_copy)
    if _mutmut_version() >= (3, 9):
        mm = f'source_paths = ["{rel}"]\npytest_add_cli_args_test_selection = ["tests/"]\n'
    else:
        mm = f'paths_to_mutate = ["{rel}"]\ntests_dir = ["tests/"]\n'
    return (f"[tool.mutmut]\n{mm}also_copy = [{also}]\n\n"
            '[tool.pytest.ini_options]\npythonpath = ["."]\n')


def _parse_diff(diff_text: str) -> tuple[int, str]:
    """Renvoie (ligne d'origine modifiée, diff compact -/+) depuis un diff unifié de mutmut."""
    line_no, old_line, kept = 0, 0, []
    for raw in diff_text.splitlines():
        m = re.match(r"@@ -(\d+)(?:,\d+)? \+\d+", raw)
        if m:
            old_line = int(m.group(1)) - 1
            continue
        if raw.startswith(("---", "+++")) or not old_line and not raw.startswith(("-", "+")):
            continue
        if raw.startswith("-"):
            old_line += 1
            if not line_no:
                line_no = old_line
            kept.append(raw)
        elif raw.startswith("+"):
            kept.append(raw)
        else:
            old_line += 1
    return line_no, "\n".join(kept)


def _qualname_from_key(key: str) -> str | None:
    """``mod.x_slugify__mutmut_3`` -> ``slugify`` ; ``mod.xǁBankAccountǁdeposit__mutmut_2`` -> ``BankAccount.deposit``."""
    m = re.search(r"\.x(ǁ.+|_.+?)__mutmut_\d+$", key)
    if not m:
        return None
    body = m.group(1)
    return body[1:].replace("ǁ", ".") if body.startswith("ǁ") else body[1:]


def _absolute_line(source: str, key: str, relative_line: int, diff: str) -> tuple[int, str]:
    """mutmut numérote les lignes depuis le début de la FONCTION : on les ramène au fichier."""
    qual = _qualname_from_key(key)
    ranges = {name: (a, b) for name, a, b in function_ranges(source)}
    if qual in ranges:
        return ranges[qual][0] + relative_line - 1, qual
    # repli : on cherche le texte de la ligne d'origine dans le fichier
    first_removed = next((ln[1:].strip() for ln in diff.splitlines() if ln.startswith("-")), "")
    for i, ln in enumerate(source.splitlines(), 1):
        if first_removed and ln.strip() == first_removed:
            return i, "<module>"
    return 0, "<module>"


def run_mutmut(target: Target, test_code: str, settings: Settings, progress=None) -> MutationResult:
    if os.name == "nt":
        raise RuntimeError("mutmut 3 ne fonctionne pas sous Windows natif : utilisez WSL ou --engine builtin.")
    start = time.time()
    root = Path(tempfile.mkdtemp(prefix="aitestgen_mm_")).resolve()
    try:
        shutil.copytree(target.src_root, root, ignore=_IGNORE, dirs_exist_ok=True)
        rel = target.rel_path.as_posix()
        extra = sorted(p.name for p in root.iterdir() if p.name not in {"tests", "mutants", "pyproject.toml"}
                       and p.as_posix() != (root / rel).as_posix() and not p.name.startswith("."))
        tests = root / "tests"
        tests.mkdir(exist_ok=True)
        (tests / "test_generated.py").write_text(test_code, encoding="utf-8")
        if settings.use_hypothesis:
            (tests / "conftest.py").write_text(CONFTEST, encoding="utf-8")
        (root / "pyproject.toml").write_text(_config(rel, extra), encoding="utf-8")

        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        cmd = [sys.executable, "-m", "mutmut", "run", "--max-children", str(max(1, settings.workers))]
        subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, timeout=3600)

        meta = root / "mutants" / (rel + ".meta")
        if not meta.exists():
            raise RuntimeError("mutmut n'a produit aucun résultat (voir `mutmut run` dans un dossier de test).")
        codes: dict[str, int | None] = json.loads(meta.read_text(encoding="utf-8")).get("exit_code_by_key", {})
        source = target.module_file.read_text(encoding="utf-8")

        result = MutationResult(engine="mutmut", total=len(codes))
        survivors_seen = 0
        for key, code in codes.items():
            if code in _KILLED_CODES:
                status = KILLED
            elif code in _TIMEOUT_CODES:
                status = TIMEOUT
            elif code in _SURVIVED_CODES:
                status = SURVIVED
            else:
                status = ERROR
            line, diff, func = 0, "", "<module>"
            if status == SURVIVED and survivors_seen < MAX_DIFFS:
                survivors_seen += 1
                shown = subprocess.run([sys.executable, "-m", "mutmut", "show", key], cwd=root, env=env,
                                       capture_output=True, text=True)
                rel_line, diff = _parse_diff(shown.stdout)
                if rel_line:
                    line, func = _absolute_line(source, key, rel_line, diff)
            result.mutants.append(MutantResult(key, "mutmut", line, line, func, status, "", "", diff))
            setattr(result, status, getattr(result, status) + 1)
        result.duration = time.time() - start
        return result
    finally:
        shutil.rmtree(root, ignore_errors=True)
