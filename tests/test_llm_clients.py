"""Les vraies API ne sont pas appelées : on vérifie l'usage des SDK avec des doublures
et le client Ollama contre un petit serveur HTTP local. (Ne remplace pas un essai réel avec une clé.)"""

import json
import sys
import threading
import types
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from aitestgen.config import Settings
from aitestgen.llm import make_client
from aitestgen.llm.base import LLMRequest, TrackedLLM

REQ = LLMRequest(role="generate", system="sys", user="écris des tests")


def test_anthropic_client_with_fake_sdk(monkeypatch):
    calls = {}

    class BadRequestError(Exception):
        pass

    class Messages:
        def create(self, **kw):
            calls.update(kw)
            block = types.SimpleNamespace(type="text", text="```python\nx=1\n```")
            return types.SimpleNamespace(content=[block], usage=types.SimpleNamespace(input_tokens=11, output_tokens=7))

    fake = types.SimpleNamespace(Anthropic=lambda: types.SimpleNamespace(messages=Messages()),
                                 BadRequestError=BadRequestError)
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    client = make_client(Settings(llm="anthropic", model="m1", temperature=0.1))
    resp = client.complete(REQ)
    assert resp.text.startswith("```python") and (resp.input_tokens, resp.output_tokens) == (11, 7)
    assert calls["model"] == "m1" and calls["system"] == "sys" and calls["temperature"] == 0.1
    assert calls["messages"] == [{"role": "user", "content": "écris des tests"}]


def test_openai_client_with_fake_sdk(monkeypatch):
    calls = {}

    class Completions:
        def create(self, **kw):
            calls.update(kw)
            msg = types.SimpleNamespace(content="réponse")
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)],
                                         usage=types.SimpleNamespace(prompt_tokens=5, completion_tokens=3))

    class OpenAI:
        def __init__(self, **kw):
            self.chat = types.SimpleNamespace(completions=Completions())

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=OpenAI))
    monkeypatch.setenv("OPENAI_API_KEY", "k")
    resp = make_client(Settings(llm="openai", model="gpt-x")).complete(REQ)
    assert resp.text == "réponse" and resp.input_tokens == 5 and resp.output_tokens == 3
    assert calls["messages"][0] == {"role": "system", "content": "sys"} and calls["model"] == "gpt-x"


def test_missing_api_key_gives_clear_error(monkeypatch):
    monkeypatch.setitem(sys.modules, "anthropic", types.SimpleNamespace(Anthropic=object, BadRequestError=Exception))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        make_client(Settings(llm="anthropic"))


def test_ollama_client_against_local_http_server(monkeypatch, tmp_path):
    seen = {}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.update(path=self.path, body=body)
            out = json.dumps({"message": {"content": "ok"}, "prompt_eval_count": 4, "eval_count": 2}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("OLLAMA_HOST", f"127.0.0.1:{server.server_port}")
    try:
        llm = TrackedLLM(make_client(Settings(llm="ollama", model="qwen")), tmp_path / "log.jsonl")
        resp = llm.complete(REQ, tag="t")
    finally:
        server.shutdown()
    assert resp.text == "ok" and llm.stats.calls == 1 and llm.stats.input_tokens == 4
    assert seen["path"] == "/api/chat" and seen["body"]["model"] == "qwen" and seen["body"]["stream"] is False
    entry = json.loads((tmp_path / "log.jsonl").read_text(encoding="utf-8"))
    assert entry["tag"] == "t" and entry["prompt"] == "écris des tests" and entry["response"] == "ok"


def test_ollama_unreachable_is_a_clean_error(monkeypatch):
    monkeypatch.setenv("OLLAMA_HOST", "127.0.0.1:1")
    with pytest.raises(RuntimeError, match="Ollama injoignable"):
        make_client(Settings(llm="ollama")).complete(REQ)
