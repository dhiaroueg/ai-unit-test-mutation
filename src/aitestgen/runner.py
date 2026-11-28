"""Exécution isolée de pytest (+ couverture) dans un répertoire de travail temporaire.

Principe d'isolation : pour chaque exécution on copie le code source cible et le
fichier de tests dans un dossier temporaire *hors du projet*, et on lance pytest
avec son propre ``pytest.ini``. Ainsi :
  * aucune configuration du projet ne vient « polluer » l'exécution ;
  * un mutant (copie modifiée du module) est la seule version importable ;
  * plusieurs exécutions peuvent tourner en parallèle sans conflit.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

PLUGIN = "aitestgen.pytest_plugin"
_IGNORE = shutil.ignore_patterns(
    "__pycache__", "*.pyc", ".git", ".venv", "venv", "node_modules", ".pytest_cache",
    "results", "mutants", ".hypothesis", ".mypy_cache",
)

CONFTEST = '''\
"""Généré par aitestgen : profil Hypothesis déterministe et rapide (si installé)."""
try:
    from hypothesis import HealthCheck, settings
    settings.register_profile(
        "aitestgen", max_examples=40, deadline=None, derandomize=True,
        suppress_health_check=list(HealthCheck), database=None,
    )
    settings.load_profile("aitestgen")
except ImportError:
    pass
'''


@dataclass
class PytestRun:
    returncode: int
    stdout: str
    duration: float
    tests: dict[str, dict] = field(default_factory=dict)
    collect_errors: list[str] = field(default_factory=list)
    timed_out: bool = False
    cov_json: dict | None = None

    @property
    def failed_ids(self) -> list[str]:
        return [n for n, t in self.tests.items() if t["outcome"] in ("failed", "error")]

    @property
    def passed_ids(self) -> list[str]:
        return [n for n, t in self.tests.items() if t["outcome"] == "passed"]

    @property
    def ok(self) -> bool:
        return (
            self.returncode == 0 and not self.timed_out and not self.collect_errors
            and bool(self.tests)
        )


@dataclass
class Workspace:
    root: Path
    src_dir: Path
    tests_dir: Path

    def module_path(self, rel: Path) -> Path:
        return self.src_dir / rel

    def cleanup(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)


def make_workspace(
    src_root: Path,
    test_code: str | None = None,
    test_name: str = "test_generated.py",
    hypothesis: bool = False,
) -> Workspace:
    """Crée un espace de travail isolé contenant une copie du code et (optionnel) des tests.

    ``hypothesis`` : installe un conftest qui charge un profil Hypothesis déterministe
    (à activer uniquement si les tests générés utilisent Hypothesis : l'import est lent).
    """
    root = Path(tempfile.mkdtemp(prefix="aitestgen_")).resolve()
    src_dir = root / "src"
    tests_dir = root / "tests"
    shutil.copytree(src_root, src_dir, ignore=_IGNORE)
    tests_dir.mkdir()
    if hypothesis:
        (tests_dir / "conftest.py").write_text(CONFTEST, encoding="utf-8")
    (root / "pytest.ini").write_text("[pytest]\naddopts = -p no:cacheprovider\n", encoding="utf-8")
    if test_code is not None:
        (tests_dir / test_name).write_text(test_code, encoding="utf-8")
    return Workspace(root, src_dir, tests_dir)


def _env(ws: Workspace, result_file: Path | None, cov_file: Path | None) -> dict[str, str]:
    env = os.environ.copy()
    pkg_parent = str(Path(__file__).resolve().parent.parent)
    env["PYTHONPATH"] = os.pathsep.join([str(ws.src_dir), pkg_parent])
    env["PYTHONDONTWRITEBYTECODE"] = "1"  # évite tout pyc périmé entre deux mutants
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONIOENCODING"] = "utf-8"
    env.pop("PYTEST_ADDOPTS", None)
    # Pas d'auto-chargement des plugins tiers (hypothesis, xdist, ...) : démarrage ~2x plus
    # rapide et résultats reproductibles. On charge explicitement ce dont on a besoin.
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    if result_file:
        env["AITESTGEN_RESULT_FILE"] = str(result_file)
    if cov_file:
        env["COVERAGE_FILE"] = str(cov_file)
    return env


def run_pytest(
    ws: Workspace,
    *,
    cov_target: Path | None = None,
    per_test_context: bool = False,
    fail_fast: bool = False,
    timeout: float = 300,
    collect_results: bool = True,
) -> PytestRun:
    """Lance pytest sur ``ws.tests_dir``.

    ``cov_target`` : fichier (dans ``ws.src_dir``) dont on mesure la couverture
    ligne+branche. ``per_test_context`` : contextes de couverture par test (SBFL).
    """
    result_file = ws.root / "results.json" if collect_results else None
    cov_file = ws.root / ".coverage"
    cov_json_path = ws.root / "coverage.json"
    if result_file and result_file.exists():
        result_file.unlink()

    cmd = [sys.executable, "-m", "pytest", str(ws.tests_dir), "-c", str(ws.root / "pytest.ini"),
           "--rootdir", str(ws.root), "-q", "--no-header", "--disable-warnings", "-p", PLUGIN]
    if collect_results is False:
        cmd.remove("-p")
        cmd.remove(PLUGIN)
    if fail_fast:
        cmd.append("-x")
    if cov_target is not None:
        cmd += ["-p", "pytest_cov"]
        rc = ws.root / ".coveragerc"
        rc.write_text(
            f"[run]\nbranch = True\ninclude = {cov_target}\n\n[json]\nshow_contexts = True\n",
            encoding="utf-8",
        )
        cmd += ["--cov", f"--cov-config={rc}", f"--cov-report=json:{cov_json_path}", "--cov-report="]
        if per_test_context:
            cmd.append("--cov-context=test")

    start = time.time()
    timed_out = False
    try:
        proc = subprocess.run(
            cmd, cwd=ws.root, env=_env(ws, result_file, cov_file),
            capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace",
        )
        rc_code, out = proc.returncode, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired as exc:
        timed_out, rc_code = True, -9
        out = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
    duration = time.time() - start

    run = PytestRun(returncode=rc_code, stdout=out, duration=duration, timed_out=timed_out)
    if result_file and result_file.exists():
        try:
            data = json.loads(result_file.read_text(encoding="utf-8"))
            run.tests = data.get("tests", {})
            run.collect_errors = data.get("collect_errors", [])
        except (json.JSONDecodeError, OSError):
            pass
    if cov_target is not None and cov_json_path.exists():
        try:
            run.cov_json = json.loads(cov_json_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return run


def coverage_summary(cov_json: dict | None) -> dict:
    """Extrait couverture lignes/branches (en fraction 0..1) d'un JSON de coverage.py."""
    empty = {"line": 0.0, "branch": 0.0, "statements": 0, "missing_lines": [], "executed_lines": []}
    if not cov_json or not cov_json.get("files"):
        return empty
    info = next(iter(cov_json["files"].values()))
    s = info["summary"]
    stmts = s.get("num_statements", 0)
    line = (s.get("covered_lines", 0) / stmts) if stmts else 1.0
    nb = s.get("num_branches", 0)
    branch = (s.get("covered_branches", 0) / nb) if nb else 1.0
    return {
        "line": line,
        "branch": branch,
        "statements": stmts,
        "missing_lines": info.get("missing_lines", []),
        "executed_lines": info.get("executed_lines", []),
    }
