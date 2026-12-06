"""Serveur web local (bibliothèque standard uniquement) pour l'interface AI Test Lab.

Sécurité : écoute sur 127.0.0.1 seulement, jeton aléatoire exigé pour toute requête d'API, en-tête Host vérifié
(contre le « DNS rebinding »), accès aux fichiers limité au dossier results/ et aux exemples.
"""

from __future__ import annotations

import json
import mimetypes
import secrets
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from aitestgen.envfile import load_env
from aitestgen.ui import core

STATIC = Path(__file__).parent / "static"
# Types explicites : sous Windows, le registre peut déclarer .js en text/plain, ce que le navigateur refuse d'exécuter.
MIME = {".js": "application/javascript", ".css": "text/css", ".html": "text/html", ".svg": "image/svg+xml",
        ".png": "image/png", ".json": "application/json", ".md": "text/markdown", ".csv": "text/csv",
        ".py": "text/x-python", ".zip": "application/zip"}


def _mime(name: str) -> str:
    return MIME.get(Path(name).suffix.lower()) or mimetypes.guess_type(name)[0] or "application/octet-stream"
MAX_BODY = 2_000_000


class App:
    def __init__(self, port: int) -> None:
        self.token = secrets.token_urlsafe(18)
        self.port = port


class Handler(BaseHTTPRequestHandler):
    server_version = "AITestLab/1.0"
    app: App

    # ---------------------------------------------------------------- utilitaires
    def log_message(self, *args) -> None:  # silence
        pass

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").lower()
        return host in {f"127.0.0.1:{self.app.port}", f"localhost:{self.app.port}"}

    def _send(self, status: int, body: bytes, ctype: str, extra: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, data, status: int = 200) -> None:
        self._send(status, json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _error(self, status: int, message: str) -> None:
        self._json({"error": message}, status)

    def _authorized(self, query: dict) -> bool:
        tok = self.headers.get("X-Token") or (query.get("t") or [""])[0]
        return secrets.compare_digest(tok, self.app.token)

    def _body(self) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BODY:
            raise ValueError("Requête trop volumineuse")
        return json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n else {}

    # ---------------------------------------------------------------- routage
    def do_GET(self) -> None:  # noqa: N802
        self._route("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._route("POST")

    def _route(self, method: str) -> None:
        if not self._host_ok():
            return self._error(HTTPStatus.FORBIDDEN, "Hôte non autorisé")
        url = urlparse(self.path)
        path, query = unquote(url.path), parse_qs(url.query)
        try:
            if method == "GET" and not path.startswith("/api/"):
                return self._static(path)
            if not self._authorized(query):
                return self._error(HTTPStatus.UNAUTHORIZED, "Jeton invalide : recharge la page")
            if method == "GET":
                return self._api_get(path, query)
            return self._api_post(path, self._body())
        except (FileNotFoundError, KeyError):
            self._error(HTTPStatus.NOT_FOUND, "Introuvable")
        except PermissionError as exc:
            self._error(HTTPStatus.FORBIDDEN, str(exc) or "Interdit")
        except (ValueError, json.JSONDecodeError) as exc:
            self._error(HTTPStatus.BAD_REQUEST, str(exc))
        except RuntimeError as exc:
            self._error(HTTPStatus.CONFLICT, str(exc))
        except Exception as exc:  # noqa: BLE001
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, f"Erreur interne : {exc}")

    def _static(self, path: str) -> None:
        name = "index.html" if path in ("/", "") else path.lstrip("/")
        f = (STATIC / name).resolve()
        if STATIC.resolve() not in f.parents or not f.is_file():
            return self._error(HTTPStatus.NOT_FOUND, "Introuvable")
        data = f.read_bytes()
        if f.name == "index.html":
            data = data.replace(b"__TOKEN__", self.app.token.encode())
        ctype = _mime(f.name)
        if ctype.startswith("text/") or ctype in ("application/javascript", "image/svg+xml"):
            ctype += "; charset=utf-8"
        self._send(200, data, ctype)

    def _api_get(self, path: str, q: dict) -> None:
        if path == "/api/state":
            return self._json({"providers": core.PROVIDERS, "env": core.env_status(), "examples": core.list_examples(),
                               "runs": core.list_runs(), "job": core.JOBS.status(), "cwd": str(Path.cwd())})
        if path == "/api/job":
            return self._json(core.JOBS.status())
        if path == "/api/runs":
            return self._json({"runs": core.list_runs(), "finals": core.final_test_files()})
        if path == "/api/source":
            return self._json({"code": core.read_source((q.get("path") or [""])[0])})
        parts = path.strip("/").split("/")  # api runs <name> ...
        if len(parts) >= 3 and parts[1] == "runs":
            name = parts[2]
            if len(parts) == 3:
                return self._json(core.read_run(name))
            if parts[3] == "module" and len(parts) == 5:
                return self._json(core.read_module(name, parts[4]))
            if parts[3] == "fl":
                return self._json(core.read_fl(name))
            if parts[3] == "text":
                rel = (q.get("p") or [""])[0]
                return self._send(200, core.read_text_file(name, rel).encode("utf-8"), "text/plain; charset=utf-8")
            if parts[3] == "file":
                rel = (q.get("p") or [""])[0]
                d = core.run_dir(name)
                f = (d / rel).resolve()
                if d not in f.parents or not f.is_file():
                    raise FileNotFoundError(rel)
                ctype = _mime(f.name)
                extra = {"Content-Disposition": f'attachment; filename="{f.name}"'} if (q.get("dl") or [""])[0] else None
                return self._send(200, f.read_bytes(), ctype, extra)
            if parts[3] == "zip":
                return self._send(200, core.zip_run(name), "application/zip",
                                  {"Content-Disposition": f'attachment; filename="{core.safe_name(name)}.zip"'})
        raise FileNotFoundError(path)

    def _api_post(self, path: str, b: dict) -> None:
        if path == "/api/ollama/models":
            try:
                return self._json({"ok": True, "models": core.ollama_models(b.get("host", ""))})
            except Exception as exc:  # noqa: BLE001
                return self._json({"ok": False, "error": "Ollama injoignable : lance l'application Ollama "
                                                           f"ou « ollama serve ». ({type(exc).__name__})"})
        if path == "/api/llm/test":
            return self._json(core.llm_ping(b))
        if path == "/api/env/save":
            return self._json({"ok": True, "saved": core.save_env_choice(b)})
        if path == "/api/targets/upload":
            return self._json(core.save_input(b.get("name", "module.py"), b.get("code", "")))
        if path == "/api/targets/inspect":
            return self._json(core.inspect_source(b.get("code", "")))
        if path == "/api/job/stop":
            return self._json(core.JOBS.stop())
        if path == "/api/run":
            return self._json(self._start_run(b))
        raise FileNotFoundError(path)

    def _start_run(self, b: dict) -> dict:
        kind = b.get("kind", "run")
        llm = b.get("llm") or {}
        if llm.get("provider") not in core.PROVIDER_BY_ID:
            raise ValueError("Fournisseur inconnu")
        name = core.safe_name(b.get("run_name") or "", "") or time.strftime("run-%Y%m%d-%H%M%S")
        if (core.out_dir() / name).exists():
            name += time.strftime("-%H%M%S")
        spec = core.PROVIDER_BY_ID[llm["provider"]]
        if spec["needs_key"] and not (llm.get("api_key") or core.env_status()["keys"].get(llm["provider"])):
            raise ValueError(f"Clé {spec['label']} manquante : renseigne-la dans l'étape « Modèle IA ».")
        env = core.build_env(llm)
        if kind == "fl":
            for key in ("source", "tests"):
                if not b.get(key):
                    raise ValueError("Module ou suite de tests manquant")
            core.read_source(b["source"])
            tests = Path(b["tests"]).resolve()
            if core.out_dir().resolve() not in tests.parents or tests.suffix != ".py" or not tests.is_file():
                raise PermissionError("Suite de tests non autorisée")
            cmd = core.build_fl_command(b, name)
            return core.JOBS.start("fl", cmd, env, name, 1, 1)
        sources = b.get("sources") or []
        if not sources:
            raise ValueError("Aucun module sélectionné")
        for s in sources:
            core.read_source(s)
        cmd = core.build_run_command(b, name)
        return core.JOBS.start("run", cmd, env, name, len(sources), int((b.get("settings") or {}).get("iterations", 3)))


def make_server(port: int) -> tuple[ThreadingHTTPServer, App]:
    app = App(port)
    handler = type("BoundHandler", (Handler,), {"app": app})
    return ThreadingHTTPServer(("127.0.0.1", port), handler), app


def serve(port: int = 8765, open_browser: bool = True) -> int:
    load_env()
    httpd = None
    for p in range(port, port + 25):
        try:
            httpd, app = make_server(p)
            port = p
            break
        except OSError:
            continue
    if httpd is None:
        print(f"Aucun port libre entre {port} et {port + 24}.")
        return 1
    url = f"http://127.0.0.1:{port}/"
    print(f"AI Test Lab — interface prête : {url}\n(Ctrl+C pour arrêter)")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt demandé.")
    finally:
        core.JOBS.stop()
        httpd.server_close()
    return 0
