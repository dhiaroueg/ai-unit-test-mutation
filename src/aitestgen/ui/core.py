"""Logique de l'interface web : catalogue des fournisseurs, lancement des runs, lecture des résultats.

Tout est en bibliothèque standard. Aucune clé d'API n'est écrite sur disque, sauf demande explicite
(« Enregistrer dans .env », fichier ignoré par git).
"""

from __future__ import annotations

import ast
import contextlib
import csv
import importlib.util
import io
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from aitestgen.envfile import PROJECT_ROOT, parse_env

EXAMPLES_DIR = PROJECT_ROOT / "examples" / "targets"

# --------------------------------------------------------------------------- catalogue des fournisseurs
PROVIDERS: list[dict] = [
    {
        "id": "nvidia", "label": "NVIDIA", "tagline": "Nemotron 3 Ultra, API gratuite", "cli": "nvidia",
        "badges": ["Cloud", "Offre gratuite"], "needs_key": True, "key_env": "NVIDIA_API_KEY",
        "default_model": "nvidia/nemotron-3-ultra-550b-a55b",
        "models": ["nvidia/nemotron-3-ultra-550b-a55b", "nvidia/nemotron-3-super-120b-a12b",
                   "nvidia/nemotron-3-nano-30b-a3b"],
        "facts": [["Coût", "Gratuit (limites de débit)"], ["Internet", "Oui"],
                  ["Confidentialité", "Code envoyé à NVIDIA"], ["Vitesse", "Moyenne (modèle de raisonnement)"]],
        "hint": "Clé gratuite : build.nvidia.com → choisis le modèle → « Get API Key » (elle commence par nvapi-).",
    },
    {
        "id": "ollama", "label": "Ollama", "tagline": "Modèle local sur ton PC", "cli": "ollama",
        "badges": ["Local", "Gratuit"], "needs_key": False, "key_env": None,
        "default_model": "qwen2.5-coder:7b",
        "models": ["qwen2.5-coder:7b", "qwen2.5-coder:3b", "mistral:latest", "llama3.1:8b", "deepseek-coder-v2:16b"],
        "facts": [["Coût", "Gratuit"], ["Internet", "Non, après téléchargement"],
                  ["Confidentialité", "Le code reste sur ton PC"], ["Vitesse", "Selon ton PC"]],
        "hint": "Aucune clé. Installe Ollama (ollama.com), puis télécharge un modèle de code.",
    },
    {
        "id": "groq", "label": "Groq", "tagline": "API cloud très rapide", "cli": "groq",
        "badges": ["Cloud", "Offre gratuite"], "needs_key": True, "key_env": "GROQ_API_KEY",
        "default_model": "openai/gpt-oss-20b",
        "models": ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
        "facts": [["Coût", "Offre gratuite limitée"], ["Internet", "Oui"],
                  ["Confidentialité", "Code envoyé à Groq"], ["Vitesse", "Très rapide"]],
        "hint": "Clé gratuite sur console.groq.com. L'offre gratuite limite les tokens par minute : "
                "garde 1 worker et laisse le programme patienter si besoin.",
    },
    {
        "id": "mistral", "label": "Mistral", "tagline": "API française, limites larges", "cli": "mistral",
        "badges": ["Cloud", "Offre gratuite"], "needs_key": True, "key_env": "MISTRAL_API_KEY",
        "default_model": "mistral-small-latest",
        "models": ["mistral-small-latest", "codestral-latest", "devstral-small-latest", "mistral-medium-latest",
                   "mistral-large-latest"],
        "facts": [["Coût", "Offre gratuite « Experiment »"], ["Internet", "Oui"],
                  ["Confidentialité", "Code envoyé à Mistral"], ["Vitesse", "Rapide"]],
        "hint": "Clé gratuite sans carte bancaire : console.mistral.ai → API Keys → Create new key. "
                "Les limites gratuites sont bien plus larges que celles de Groq.",
    },
    {
        "id": "openai", "label": "OpenAI", "tagline": "GPT ou serveur compatible", "cli": "openai",
        "badges": ["Cloud", "Payant"], "needs_key": True, "key_env": "OPENAI_API_KEY",
        "default_model": "gpt-4.1", "models": ["gpt-4.1", "gpt-4.1-mini", "gpt-4o-mini"],
        "facts": [["Coût", "Payant à l'usage"], ["Internet", "Oui"],
                  ["Confidentialité", "Code envoyé à OpenAI"], ["Vitesse", "Rapide"]],
        "hint": "Accepte aussi LM Studio, vLLM… via l'URL de base.",
        "base_url": True,
    },
    {
        "id": "anthropic", "label": "Anthropic", "tagline": "Modèles Claude", "cli": "anthropic",
        "badges": ["Cloud", "Payant"], "needs_key": True, "key_env": "ANTHROPIC_API_KEY",
        "default_model": "claude-sonnet-5-5", "models": ["claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5"],
        "facts": [["Coût", "Payant à l'usage"], ["Internet", "Oui"],
                  ["Confidentialité", "Code envoyé à Anthropic"], ["Vitesse", "Rapide"]],
        "hint": "Clé sur console.anthropic.com.",
    },
    {
        "id": "mock", "label": "Mock", "tagline": "Test hors-ligne, pas une IA", "cli": "mock",
        "badges": ["Hors-ligne", "Pas un LLM"], "needs_key": False, "key_env": None,
        "default_model": "", "models": [],
        "facts": [["Coût", "Gratuit"], ["Internet", "Non"],
                  ["Confidentialité", "Tout reste local"], ["Vitesse", "Instantané"]],
        "hint": "Heuristique qui imite un LLM pour vérifier la chaîne d'outils. "
                "À ne jamais présenter comme un résultat d'IA.",
    },
]
PROVIDER_BY_ID = {p["id"]: p for p in PROVIDERS}


def out_dir() -> Path:
    return Path.cwd() / "results"


def inputs_dir() -> Path:
    return out_dir() / "_inputs"


def logs_dir() -> Path:
    return out_dir() / "_logs"


def safe_name(text: str, default: str = "run") -> str:
    text = re.sub(r"[^A-Za-z0-9_.-]+", "-", text.strip()).strip("-.")
    return text[:80] or default


# --------------------------------------------------------------------------- état de l'environnement
def env_status() -> dict:
    keys = {p["id"]: bool(p["key_env"] and os.environ.get(p["key_env"])) for p in PROVIDERS}
    return {
        "keys": keys,
        "llm_provider": (os.environ.get("LLM_PROVIDER") or "").lower(),
        "models": {"nvidia": os.environ.get("NVIDIA_MODEL"), "groq": os.environ.get("GROQ_MODEL"), "mistral": os.environ.get("MISTRAL_MODEL"),
                   "ollama": os.environ.get("OLLAMA_MODEL"),
                   "any": os.environ.get("AITESTGEN_MODEL")},
        "ollama_host": os.environ.get("OLLAMA_HOST") or os.environ.get("OLLAMA_BASE_URL") or "http://localhost:11434",
        "openai_base_url": os.environ.get("OPENAI_BASE_URL") or "",
        "cpu": os.cpu_count() or 2,
        "env_file": (Path.cwd() / ".env").is_file(),
    }


# --------------------------------------------------------------------------- inspection du code
def inspect_source(code: str) -> dict:
    info = {"lines": len(code.splitlines()), "functions": 0, "classes": 0, "names": [], "error": None, "missing_imports": []}
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        info["error"] = f"Erreur de syntaxe ligne {exc.lineno} : {exc.msg}"
        return info
    names: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            info["functions"] += 1
            names.append(node.name)
        elif isinstance(node, ast.ClassDef):
            info["classes"] += 1
            names.append(node.name)
            info["functions"] += sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in node.body)
    info["names"] = names[:12]
    mods: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            mods.add(node.module.split(".")[0])
    stdlib = getattr(sys, "stdlib_module_names", set())
    for m in sorted(mods):
        if m in stdlib:
            continue
        try:
            if importlib.util.find_spec(m) is None:
                info["missing_imports"].append(m)
        except (ImportError, ValueError):
            info["missing_imports"].append(m)
    return info


def list_examples() -> list[dict]:
    out = []
    for p in sorted(EXAMPLES_DIR.glob("*.py")) if EXAMPLES_DIR.is_dir() else []:
        if p.name == "__init__.py":
            continue
        code = p.read_text(encoding="utf-8")
        out.append({"name": p.name, "path": str(p), "origin": "exemple", **inspect_source(code)})
    return out


def save_input(name: str, code: str) -> dict:
    stem = safe_name(Path(name).stem, "module")
    if not stem.isidentifier():
        stem = "m_" + re.sub(r"\W", "_", stem)
    d = inputs_dir()
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{stem}.py"
    path.write_text(code, encoding="utf-8")
    return {"name": path.name, "path": str(path), "origin": "importé", **inspect_source(code)}


def read_source(path: str) -> str:
    p = Path(path).resolve()
    allowed = [EXAMPLES_DIR.resolve(), inputs_dir().resolve()]
    if p.suffix != ".py" or not any(a == p.parent for a in allowed):
        raise PermissionError("Fichier non autorisé")
    return p.read_text(encoding="utf-8")


# --------------------------------------------------------------------------- Ollama, test de connexion, .env
def ollama_models(host: str, timeout: float = 3.0) -> list[str]:
    host = (host or "http://localhost:11434").strip().rstrip("/")
    if not host.startswith("http"):
        host = "http://" + host
    with urllib.request.urlopen(f"{host}/api/tags", timeout=timeout) as fh:
        data = json.loads(fh.read().decode("utf-8"))
    return sorted(m.get("name", "") for m in data.get("models", []) if m.get("name"))


_ENV_LOCK = threading.Lock()


@contextlib.contextmanager
def _patched_env(values: dict[str, str]):
    with _ENV_LOCK:
        old = {k: os.environ.get(k) for k in values}
        os.environ.update({k: v for k, v in values.items() if v})
        try:
            yield
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v


def provider_env(p: dict) -> dict[str, str]:
    """Variables d'environnement propres à un fournisseur (clé, URL, hôte)."""
    spec = PROVIDER_BY_ID.get(p.get("provider", ""), {})
    env: dict[str, str] = {}
    if spec.get("key_env") and p.get("api_key"):
        env[spec["key_env"]] = p["api_key"].strip()
    if p.get("provider") == "openai" and p.get("base_url"):
        env["OPENAI_BASE_URL"] = p["base_url"].strip()
    if p.get("provider") == "ollama" and p.get("host"):
        env["OLLAMA_HOST"] = p["host"].strip()
    return env


def llm_ping(p: dict) -> dict:
    """Envoie une très courte requête pour vérifier clé, modèle et réseau."""
    from aitestgen.config import Settings
    from aitestgen.llm import make_client
    from aitestgen.llm.base import LLMRequest

    provider = p.get("provider", "mock")
    if provider == "mock":
        return {"ok": True, "text": "Moteur mock : aucun appel réseau nécessaire.", "latency_s": 0, "model": "mock"}
    t0 = time.time()
    try:
        with _patched_env(provider_env(p)):
            client = make_client(Settings(llm=provider, model=(p.get("model") or None), max_output_tokens=200))
            resp = client.complete(LLMRequest(role="generate", system="Réponds très brièvement.",
                                              user="Écris le mot « prêt » et rien d'autre."))
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": _friendly_error(provider, exc)}
    return {"ok": True, "text": (resp.text or "").strip()[:200] or "Connexion OK (réponse vide : le modèle réfléchit avant de répondre).", "latency_s": round(time.time() - t0, 2),
            "model": resp.model or p.get("model", ""), "tokens": [resp.input_tokens, resp.output_tokens]}


def _friendly_error(provider: str, exc: Exception) -> str:
    msg = str(exc)
    low = msg.lower()
    if "401" in low or "invalid api key" in low or "authentication" in low:
        return "Clé refusée (401). Vérifie qu'elle est complète, sans espace, et encore valide."
    if "413" in low or "request too large" in low or "trop grande" in low:
        return ("Requête trop grande pour la limite par minute de ton offre. Choisis un modèle à limite plus haute "
                "(Mistral, llama-3.3-70b-versatile sur Groq) ou Ollama.")
    if "429" in low or "rate limit" in low:
        return "Limite de débit atteinte (429). Attends une minute, la connexion est pourtant bonne."
    if "404" in low or "model" in low and ("not found" in low or "does not exist" in low):
        return "Modèle introuvable. Vérifie son nom dans la liste du fournisseur."
    if "injoignable" in low or "connection refused" in low or "urlopen" in low:
        return "Serveur injoignable. Pour Ollama : lance l'application Ollama ou « ollama serve »."
    if "manquante" in low or "missing" in low:
        return msg
    return msg[:300]


def update_env_file(path: Path, updates: dict[str, str]) -> None:
    """Met à jour/ajoute des lignes CLE=valeur en conservant le reste (commentaires compris)."""
    lines = path.read_text(encoding="utf-8-sig").splitlines() if path.is_file() else []
    done: set[str] = set()
    out: list[str] = []
    for line in lines:
        key = line.strip().removeprefix("export ").split("=", 1)[0].strip() if "=" in line and not line.strip().startswith("#") else None
        if key in updates:
            out.append(f"{key}={updates[key]}")
            done.add(key)
        else:
            out.append(line)
    for k, v in updates.items():
        if k not in done:
            out.append(f"{k}={v}")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def save_env_choice(p: dict) -> list[str]:
    spec = PROVIDER_BY_ID[p["provider"]]
    updates = {"LLM_PROVIDER": p["provider"]}
    if p["provider"] in ("groq", "mistral", "nvidia"):
        if p.get("model"):
            updates[p["provider"].upper() + "_MODEL"] = p["model"]
    elif p["provider"] == "ollama":
        if p.get("model"):
            updates["OLLAMA_MODEL"] = p["model"]
    elif p.get("model"):
        updates["AITESTGEN_MODEL"] = p["model"]
    if spec.get("key_env") and p.get("api_key"):
        updates[spec["key_env"]] = p["api_key"].strip()
    env_file = Path.cwd() / ".env"
    update_env_file(env_file, updates)
    return sorted(k for k in updates if "KEY" not in k) + [k + " (valeur masquée)" for k in updates if "KEY" in k]


# --------------------------------------------------------------------------- commandes
def _llm_args(p: dict) -> list[str]:
    spec = PROVIDER_BY_ID[p["provider"]]
    args = ["--llm", spec["cli"]]
    if p.get("model"):
        args += ["--model", p["model"]]
    return args


def build_run_command(params: dict, run_name: str) -> list[str]:
    s = params.get("settings", {})
    cmd = [sys.executable, "-m", "aitestgen", "run"]
    for src in params["sources"]:
        cmd += ["--source", src]
    cmd += _llm_args(params["llm"])
    cmd += ["--iterations", str(int(s.get("iterations", 3))), "--max-repair", str(int(s.get("max_repair", 2))),
            "--max-survivors", str(int(s.get("max_survivors", 25))),
            "--target-score", str(float(s.get("target_score", 0.95))),
            "--engine", s.get("engine", "builtin"), "--workers", str(max(1, int(s.get("workers", 1)))),
            "--temperature", str(float(s.get("temperature", 0.2))), "--seed", str(int(s.get("seed", 0))),
            "--out", str(out_dir()), "--run-name", run_name]
    if s.get("hypothesis"):
        cmd.append("--use-hypothesis")
    if s.get("mutant_timeout"):
        cmd += ["--mutant-timeout", str(float(s["mutant_timeout"]))]
    if params["llm"]["provider"] == "mock":
        cmd += ["--mock-error-rate", str(float(s.get("mock_error_rate", 0.15)))]
    return cmd


def build_fl_command(params: dict, run_name: str) -> list[str]:
    s = params.get("settings", {})
    cmd = [sys.executable, "-m", "aitestgen", "fl", "--source", params["source"], "--tests", params["tests"]]
    cmd += _llm_args(params["llm"])
    cmd += ["--max-bugs", str(int(params.get("max_bugs", 15))), "--ai-mode", params.get("ai_mode", "both"),
            "--tie-break", params.get("tie_break", "average"), "--engine", s.get("engine", "builtin"),
            "--workers", str(max(1, int(s.get("workers", 1)))), "--temperature", str(float(s.get("temperature", 0.2))),
            "--out", str(out_dir()), "--run-name", run_name]
    return cmd


def build_env(llm: dict) -> dict[str, str]:
    env = dict(os.environ)
    env.update({"PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
    env.update(provider_env(llm))
    return env


# --------------------------------------------------------------------------- suivi de progression
_RE_MODULE = re.compile(r"^=== (\S+) \(")
_RE_PHASE = re.compile(r"^\s+\[(\d+)\] (génération initiale|renforcement)")
_RE_MUT = re.compile(r"mutants (\d+)/(\d+)")
_RE_SCORE = re.compile(r"mutation : score ([\d.]+)%")
_RE_DONE = re.compile(r"^\s+=> mutation score ([\d.]+)% -> ([\d.]+)%")


def parse_progress(text: str, n_modules: int, iterations: int) -> dict:
    """Estime l'avancement à partir de la sortie de `aitestgen run`."""
    phases = iterations + 1
    modules_done = 0
    cur_module = None
    phases_done_cur = 0
    mut_frac = 0.0
    step = "Démarrage…"
    scores: list[float] = []
    last_score = None
    warnings = 0
    for line in text.splitlines():
        if line.lstrip().startswith("!"):
            warnings += 1
        m = _RE_MODULE.match(line)
        if m:
            cur_module, phases_done_cur, mut_frac = m.group(1), 0, 0.0
            step = f"Module {cur_module}"
            continue
        m = _RE_PHASE.match(line)
        if m:
            label = "Génération initiale" if m.group(2).startswith("gén") else f"Renforcement n°{m.group(1)}"
            step = f"{cur_module or ''} · {label}".strip(" ·")
            mut_frac = 0.0
            continue
        if "réparation" in line:
            step = f"{cur_module or ''} · Réparation des tests".strip(" ·")
        m = _RE_MUT.search(line)
        if m and int(m.group(2)):
            mut_frac = int(m.group(1)) / int(m.group(2))
            step = f"{cur_module or ''} · Mutation {m.group(1)}/{m.group(2)}".strip(" ·")
            continue
        m = _RE_SCORE.search(line)
        if m:
            phases_done_cur += 1
            mut_frac = 0.0
            last_score = float(m.group(1))
            scores.append(last_score)
            continue
        m = _RE_DONE.match(line)
        if m:
            modules_done += 1
            phases_done_cur, mut_frac = 0, 0.0
            cur_module = None
    done = "Rapport :" in text
    inner = (phases_done_cur + mut_frac) / phases if phases else 0
    frac = (modules_done + inner) / max(1, n_modules)
    return {"fraction": 1.0 if done else min(0.99, frac), "step": "Terminé" if done else step,
            "module": cur_module, "modules_done": modules_done, "modules_total": n_modules,
            "last_score": last_score, "scores": scores[-12:], "warnings": warnings}


# --------------------------------------------------------------------------- gestion d'un job (un seul à la fois)
def kill_tree(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True, check=False)
        else:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
    except (ProcessLookupError, PermissionError, OSError):
        with contextlib.suppress(Exception):
            proc.terminate()


class JobManager:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.proc: subprocess.Popen | None = None
        self.meta: dict = {}
        self.log_path: Path | None = None
        self.started = 0.0
        self.ended: float | None = None
        self.stopped = False
        self._fh = None

    def running(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def start(self, kind: str, cmd: list[str], env: dict, run_name: str, n_modules: int, iterations: int) -> dict:
        with self.lock:
            if self.running():
                raise RuntimeError("Un run est déjà en cours.")
            logs_dir().mkdir(parents=True, exist_ok=True)
            self.log_path = logs_dir() / f"{run_name}.log"
            if self._fh:
                self._fh.close()
            self._fh = open(self.log_path, "w", encoding="utf-8", errors="replace")
            kw: dict = {}
            if os.name == "nt":
                kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
            else:
                kw["start_new_session"] = True
            self.proc = subprocess.Popen(cmd, env=env, cwd=str(Path.cwd()), stdout=self._fh,
                                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, **kw)
            self.meta = {"kind": kind, "run_name": run_name, "n_modules": n_modules, "iterations": iterations}
            self.started, self.ended, self.stopped = time.time(), None, False
            return self.status()

    def stop(self) -> dict:
        with self.lock:
            if self.proc is not None and self.running():
                self.stopped = True
                kill_tree(self.proc)
                with contextlib.suppress(Exception):
                    self.proc.wait(timeout=5)
        return self.status()

    def status(self) -> dict:
        if self.proc is None:
            return {"state": "idle"}
        rc = self.proc.poll()
        if rc is not None and self.ended is None:
            self.ended = time.time()
        text = ""
        if self.log_path and self.log_path.is_file():
            text = self.log_path.read_text(encoding="utf-8", errors="replace")
        tail = "\n".join(text.splitlines()[-80:])
        state = "running" if rc is None else ("stopped" if self.stopped else ("done" if rc == 0 else "failed"))
        prog = parse_progress(text, self.meta.get("n_modules", 1), self.meta.get("iterations", 1)) \
            if self.meta.get("kind") == "run" else {"fraction": 1.0 if state == "done" else 0.0, "step": "", "warnings": 0,
                                                    "scores": [], "last_score": None}
        if state == "done":
            prog["fraction"] = 1.0
        issues: list[str] = []
        for line in text.splitlines():
            t = line.strip()
            if t and (t.startswith(("!", "✗")) or "Traceback" in t or "Error" in t) and t not in issues:
                issues.append(t[:300])
        return {"state": state, "returncode": rc, "elapsed": round((self.ended or time.time()) - self.started, 1),
                "log": tail, "progress": prog, "issues": issues[:30],
                "no_suite": "aucune suite exploitable" in text, **self.meta}


JOBS = JobManager()


# --------------------------------------------------------------------------- lecture des résultats
def _num(x: str):
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return [{k: _num(v) for k, v in row.items()} for row in csv.DictReader(fh)]


def list_runs() -> list[dict]:
    root = out_dir()
    runs = []
    if not root.is_dir():
        return runs
    for d in sorted((p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_")),
                    key=lambda p: p.stat().st_mtime, reverse=True):
        kind, llm, modules = None, "", []
        if (d / "summary.csv").is_file():
            rows = read_csv(d / "summary.csv")
            kind, llm, modules = "run", (rows[0].get("llm", "") if rows else ""), [r["module"] for r in rows]
        else:
            fl = sorted(d.glob("fl_*.json"))
            if fl:
                kind = "fl"
                data = json.loads(fl[0].read_text(encoding="utf-8"))
                llm, modules = data.get("llm", ""), [data.get("target", "")]
        if kind:
            runs.append({"name": d.name, "kind": kind, "llm": llm, "modules": modules, "mtime": d.stat().st_mtime})
    return runs


def run_dir(name: str) -> Path:
    d = (out_dir() / name).resolve()
    if out_dir().resolve() not in d.parents or not d.is_dir():
        raise FileNotFoundError(name)
    return d


def read_run(name: str) -> dict:
    d = run_dir(name)
    rows = read_csv(d / "summary.csv") if (d / "summary.csv").is_file() else []
    config = {}
    if (d / "config.json").is_file():
        config = json.loads((d / "config.json").read_text(encoding="utf-8"))
    modules = []
    for r in rows:
        mod = r["module"]
        its = []
        sj = d / mod / "summary.json"
        if sj.is_file():
            for it in json.loads(sj.read_text(encoding="utf-8")).get("iterations", []):
                mut = it.get("mutation") or {}
                its.append({"iteration": it.get("iteration"), "accepted": it.get("accepted"), "note": it.get("note", ""),
                            "tests": it.get("n_collected"), "line_cov": it.get("line_cov"),
                            "branch_cov": it.get("branch_cov"), "score": mut.get("score"),
                            "killed": mut.get("killed"), "total": mut.get("total"), "survived": mut.get("survived")})
        modules.append({**r, "iterations": its})
    return {"name": name, "config": config, "modules": modules,
            "has_report": (d / "REPORT.md").is_file(), "has_chart": (d / "chart.png").is_file()}


def read_insights(name: str) -> dict:
    """Données détaillées pour les graphiques de la page Résultats (une entrée par module et par itération)."""
    d = run_dir(name)
    out = []
    for sj in sorted(d.glob("*/summary.json")):
        data = json.loads(sj.read_text(encoding="utf-8"))
        its = []
        for it in data.get("iterations", []):
            mut = it.get("mutation") or {}
            llm = it.get("llm") or {}
            sec = it.get("seconds") or {}
            surv = it.get("survivors") or []
            its.append({
                "iteration": it.get("iteration"), "accepted": bool(it.get("accepted", True)), "note": it.get("note", ""),
                "tests": it.get("n_collected") or 0, "first_failed": it.get("first_run_failed") or 0,
                "first_collected": it.get("first_run_collected") or 0, "repairs": it.get("repair_attempts") or 0,
                "pruned": len(it.get("pruned_tests") or []), "syntax_errors": it.get("syntax_errors") or 0,
                "line_cov": it.get("line_cov"), "branch_cov": it.get("branch_cov"), "score": mut.get("score"),
                "total": mut.get("total") or 0, "killed": mut.get("killed") or 0, "survived": mut.get("survived") or 0,
                "timeout": mut.get("timeout") or 0, "error": mut.get("error") or 0,
                "in_tokens": llm.get("input_tokens") or 0, "out_tokens": llm.get("output_tokens") or 0,
                "calls": llm.get("calls") or 0,
                "sec_llm": round(sum(v for k, v in sec.items() if k.startswith("llm")), 2),
                "sec_cov": sec.get("coverage") or 0, "sec_mut": sec.get("mutation") or 0,
                "survivors": [{"operator": x.get("operator"), "function": x.get("function") or "(module)"} for x in surv],
            })
        te = (data.get("totals") or {}).get("time_estimate_min") or {}
        out.append({"module": data.get("module") or sj.parent.name, "iterations": its, "time": te})
    return {"name": name, "modules": out}


def read_module(name: str, module: str) -> dict:
    d = run_dir(name) / safe_name(module)
    sj = d / "summary.json"
    data = json.loads(sj.read_text(encoding="utf-8"))
    final_rel = data.get("final_tests")
    tests = ""
    if final_rel and (run_dir(name) / final_rel).is_file():
        tests = (run_dir(name) / final_rel).read_text(encoding="utf-8")
    after = data.get("after") or {}
    return {"module": module, "tests": tests, "tests_file": Path(final_rel).name if final_rel else "",
            "survivors": after.get("survivors", []), "totals": data.get("totals", {}),
            "mutation": after.get("mutation", {})}


def read_fl(name: str) -> dict:
    d = run_dir(name)
    files = sorted(d.glob("fl_*.json"))
    if not files:
        raise FileNotFoundError("fl")
    return json.loads(files[0].read_text(encoding="utf-8"))


def read_text_file(name: str, rel: str, limit: int = 400_000) -> str:
    d = run_dir(name)
    p = (d / rel).resolve()
    if d not in p.parents or not p.is_file() or p.suffix not in {".md", ".csv", ".json", ".py", ".txt"}:
        raise PermissionError(rel)
    return p.read_text(encoding="utf-8", errors="replace")[:limit]


def final_test_files() -> list[dict]:
    """Suites finales disponibles (pour l'expérience de localisation de défauts)."""
    out = []
    for r in list_runs():
        if r["kind"] != "run":
            continue
        d = out_dir() / r["name"]
        for m in r["modules"]:
            f = d / m / "final" / f"test_{m}.py"
            if f.is_file():
                out.append({"run": r["name"], "module": m, "path": str(f), "llm": r["llm"]})
    return out


def zip_run(name: str) -> bytes:
    d = run_dir(name)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in d.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts:
                z.write(p, Path(name) / p.relative_to(d))
    return buf.getvalue()


def env_file_summary() -> dict:
    f = Path.cwd() / ".env"
    return {k: ("***" if "KEY" in k else v) for k, v in parse_env(f.read_text(encoding="utf-8-sig")).items()} if f.is_file() else {}
