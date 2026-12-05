"""Lecture du .env et fournisseur Groq (SDK simulé : aucun appel réseau)."""

import sys
import types

import pytest

from aitestgen.config import Settings
from aitestgen.envfile import load_env, parse_env
from aitestgen.llm import make_client
from aitestgen.llm.base import LLMRequest

REQ = LLMRequest(role="generate", system="sys", user="u")


def test_parse_env_rules():
    text = (
        "# commentaire\n"
        "LLM_PROVIDER=groq\n"
        "OLLAMA_BASE_URL=http://localhost:11434 \n"
        "export A='x y'\n"
        'B="q" # fin de ligne\n'
        "C=val # commentaire\n"
        "GROQ_API_KEY=\n"
        "mauvaise ligne\n"
    )
    v = parse_env(text)
    assert v["LLM_PROVIDER"] == "groq"
    assert v["OLLAMA_BASE_URL"] == "http://localhost:11434"
    assert v["A"] == "x y" and v["B"] == "q" and v["C"] == "val"
    assert "GROQ_API_KEY" not in v  # valeur vide ignorée


def test_load_env_never_overrides_existing(tmp_path, monkeypatch):
    f = tmp_path / ".env"
    f.write_text("AT_TEST_ONE=fichier\nAT_TEST_TWO=fichier\n", encoding="utf-8")
    monkeypatch.setenv("AT_TEST_ONE", "terminal")
    monkeypatch.delenv("AT_TEST_TWO", raising=False)
    assert load_env(f) == f
    import os
    assert os.environ["AT_TEST_ONE"] == "terminal" and os.environ["AT_TEST_TWO"] == "fichier"
    monkeypatch.delenv("AT_TEST_TWO", raising=False)


def test_groq_client_uses_groq_endpoint_and_model(monkeypatch):
    seen = {}

    class Completions:
        def create(self, **kw):
            seen["call"] = kw
            msg = types.SimpleNamespace(content="ok")
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)],
                                         usage=types.SimpleNamespace(prompt_tokens=1, completion_tokens=1))

    class OpenAI:
        def __init__(self, **kw):
            seen["init"] = kw
            self.chat = types.SimpleNamespace(completions=Completions())

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=OpenAI))
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test")
    monkeypatch.setenv("GROQ_MODEL", "openai/gpt-oss-20b")
    monkeypatch.delenv("GROQ_BASE_URL", raising=False)
    client = make_client(Settings(llm="groq"))
    assert client.name == "groq"
    assert client.complete(REQ).text == "ok"
    assert seen["init"]["base_url"] == "https://api.groq.com/openai/v1" and seen["init"]["api_key"] == "gsk_test"
    assert seen["call"]["model"] == "openai/gpt-oss-20b"


def test_groq_without_key_gives_clear_error(monkeypatch):
    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=object))
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GROQ_API_KEY"):
        make_client(Settings(llm="groq"))


def test_ollama_reads_ollama_model_and_base_url(monkeypatch):
    monkeypatch.setenv("OLLAMA_MODEL", "mistral:latest")
    monkeypatch.delenv("OLLAMA_HOST", raising=False)
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:9999 ")
    c = make_client(Settings(llm="ollama"))
    assert c.model == "mistral:latest" and c.host == "http://127.0.0.1:9999"
