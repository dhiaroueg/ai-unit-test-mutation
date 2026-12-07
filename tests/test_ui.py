"""Interface web : logique (core) et serveur HTTP local (sans réseau extérieur, sans vrai LLM)."""

import json
import shutil
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aitestgen.ui import core
from aitestgen.ui.server import make_server

ROOT = Path(__file__).resolve().parents[1]

LOG = """Run : /x/results/r  |  LLM : mock:heuristic-v1  |  moteur de mutation : builtin  |  workers : 1

=== string_utils (string_utils.py) ===
  [0] génération initiale
    réparation 1/2 (1 problème(s))
    couverture : lignes 86%, branches 73% (15 tests) – mutation en cours…
      mutants 1/85
      mutants 75/85
    mutation : score 61.2% (52/85 détectés, 33 survivants, 47s)
  [1] renforcement à partir de 33 mutants survivants
    ! appel LLM en échec (repair) : Error code: 429
      mutants 42/85
"""


def test_parse_progress_reads_phases_and_scores():
    p = core.parse_progress(LOG, n_modules=2, iterations=2)
    assert p["module"] == "string_utils" and p["last_score"] == 61.2 and p["warnings"] == 1
    assert "Mutation 42/85" in p["step"]
    assert 0.1 < p["fraction"] < 0.5  # 1 phase finie + une moitié sur 2 modules x 3 phases
    done = core.parse_progress(LOG + "\n  => mutation score 61.2% -> 88.2% | x\n\nRapport : r.md", 1, 2)
    assert done["fraction"] == 1.0 and done["step"] == "Terminé"


def test_update_env_file_keeps_comments_and_updates(tmp_path):
    f = tmp_path / ".env"
    f.write_text("# note\nLLM_PROVIDER=ollama\nOTHER=1\n", encoding="utf-8")
    core.update_env_file(f, {"LLM_PROVIDER": "groq", "GROQ_MODEL": "m"})
    lines = f.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "# note" and "LLM_PROVIDER=groq" in lines and "OTHER=1" in lines and "GROQ_MODEL=m" in lines
    assert lines.count("LLM_PROVIDER=groq") == 1


def test_inspect_source():
    ok = core.inspect_source("import os\nclass A:\n    def f(self): pass\ndef g(): pass\n")
    assert ok["classes"] == 1 and ok["functions"] == 2 and ok["error"] is None
    assert core.inspect_source("def (")["error"].startswith("Erreur de syntaxe")
    assert core.inspect_source("import module_qui_nexiste_pas_xyz\n")["missing_imports"] == ["module_qui_nexiste_pas_xyz"]


def test_commands_use_groq_flags_and_never_the_key(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    params = {"llm": {"provider": "groq", "model": "openai/gpt-oss-20b", "api_key": "gsk_secret"},
              "sources": ["a.py", "b.py"], "settings": {"iterations": 2, "target_score": 0.9, "workers": 1}}
    cmd = core.build_run_command(params, "r1")
    assert cmd[cmd.index("--llm") + 1] == "groq" and cmd.count("--source") == 2
    assert cmd[cmd.index("--iterations") + 1] == "2" and cmd[cmd.index("--run-name") + 1] == "r1"
    assert "gsk_secret" not in " ".join(cmd)  # la clé passe par l'environnement, pas par la ligne de commande
    assert core.build_env(params["llm"])["GROQ_API_KEY"] == "gsk_secret"


@pytest.fixture()
def web(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "results").mkdir()
    shutil.copytree(ROOT / "results" / "sample_mock_run", tmp_path / "results" / "sample_mock_run")
    shutil.copytree(ROOT / "results" / "sample_mock_fl", tmp_path / "results" / "sample_mock_fl")
    httpd, app = make_server(0)
    app.port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{app.port}"
    yield base, app
    httpd.shutdown()
    httpd.server_close()


def call(base, path, token=None, body=None, headers=None):
    h = dict(headers or {})
    if token:
        h["X-Token"] = token
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(base + path, data=data, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def test_server_security_and_pages(web):
    base, app = web
    status, html = call(base, "/")
    assert status == 200 and app.token.encode() in html and b"AI Test Lab" in html
    assert call(base, "/api/state")[0] == 401                       # sans jeton
    assert call(base, "/api/state", token="mauvais")[0] == 401
    assert call(base, "/", headers={"Host": "evil.example"})[0] == 403  # anti DNS-rebinding
    status, body = call(base, "/api/state", token=app.token)
    state = json.loads(body)
    assert status == 200 and {p["id"] for p in state["providers"]} == {"nvidia", "ollama", "groq", "mistral", "openai", "anthropic", "mock"}
    assert any(r["name"] == "sample_mock_run" for r in state["runs"])


def test_results_endpoints_and_path_safety(web):
    base, app = web
    t = app.token
    run = json.loads(call(base, "/api/runs/sample_mock_run", t)[1])
    assert len(run["modules"]) == 4 and run["modules"][0]["iterations"]
    mod = json.loads(call(base, "/api/runs/sample_mock_run/module/string_utils", t)[1])
    assert "def test_" in mod["tests"] and mod["survivors"]
    ins = json.loads(call(base, "/api/runs/sample_mock_run/insights", t)[1])
    assert len(ins["modules"]) == 4
    first = ins["modules"][0]["iterations"][0]
    assert {"score", "killed", "survived", "tests", "in_tokens", "sec_mut", "survivors"} <= set(first)
    assert all("operator" in x and "function" in x for x in first["survivors"])
    assert call(base, "/api/runs/inconnu/insights", t)[0] == 404
    fl = json.loads(call(base, "/api/runs/sample_mock_fl/fl", t)[1])
    assert "ochiai" in fl["aggregate"]
    assert call(base, "/api/runs/sample_mock_run/zip", t)[1][:2] == b"PK"
    assert call(base, "/api/runs/sample_mock_run/file?p=../../pyproject.toml", t)[0] == 404
    assert call(base, "/api/source?path=/etc/passwd", t)[0] == 403


def test_upload_ping_and_run_validation(web, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)  # jamais de vrai run lancé par un test
    base, app = web
    t = app.token
    up = json.loads(call(base, "/api/targets/upload", t, {"name": "calc.py", "code": "def add(a, b):\n    return a + b\n"})[1])
    assert up["functions"] == 1 and Path(up["path"]).is_file()
    assert json.loads(call(base, "/api/source?path=" + up["path"], t)[1])["code"].startswith("def add")
    assert json.loads(call(base, "/api/llm/test", t, {"provider": "mock"})[1])["ok"] is True
    status, body = call(base, "/api/run", t, {"kind": "run", "llm": {"provider": "groq"}, "sources": [up["path"]], "settings": {}})
    assert status == 400 and "manquante" in json.loads(body)["error"]
    assert call(base, "/api/run", t, {"kind": "run", "llm": {"provider": "mock"}, "sources": [], "settings": {}})[0] == 400
