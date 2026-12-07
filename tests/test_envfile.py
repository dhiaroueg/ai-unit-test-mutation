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


def test_rate_limit_is_retried_then_succeeds(monkeypatch):
    from aitestgen.llm import openai_client as oc

    sleeps = []
    monkeypatch.setattr(oc.time, "sleep", lambda s: sleeps.append(s))
    state = {"n": 0}

    class Completions:
        def create(self, **kw):
            state["n"] += 1
            if state["n"] < 3:
                raise RuntimeError("Error code: 429 - Rate limit reached ... Please try again in 127.5ms.")
            msg = types.SimpleNamespace(content="ok")
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)],
                                         usage=types.SimpleNamespace(prompt_tokens=1, completion_tokens=1))

    class OpenAI:
        def __init__(self, **kw):
            self.chat = types.SimpleNamespace(completions=Completions())

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=OpenAI))
    monkeypatch.setenv("OPENAI_API_KEY", "k")
    assert make_client(Settings(llm="openai", model="m")).complete(REQ).text == "ok"
    assert state["n"] == 3 and len(sleeps) == 2 and all(0.6 <= s < 1 for s in sleeps)


def test_retry_delay_parsing():
    from aitestgen.llm.openai_client import _retry_delay

    assert _retry_delay("try again in 1m2.5s", 0) == pytest.approx(63.0)
    assert _retry_delay("Please try again in 3s", 0) == pytest.approx(3.5)
    assert _retry_delay("no hint", 3) == 8.0


# --------------------------------------------------------------------------- Mistral et erreur 413
class _HttpError(Exception):
    def __init__(self, status, msg):
        super().__init__(msg)
        self.status_code = status


def _fake_openai(monkeypatch, create):
    class OpenAI:
        def __init__(self, **kw):
            self.init = kw
            self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=create))

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=OpenAI))


def _ok_response():
    msg = types.SimpleNamespace(content="ok")
    return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)],
                                 usage=types.SimpleNamespace(prompt_tokens=1, completion_tokens=1))


def test_mistral_uses_its_endpoint_key_and_default_model(monkeypatch):
    seen = {}

    def create(**kw):
        seen["call"] = kw
        return _ok_response()

    class OpenAI:
        def __init__(self, **kw):
            seen["init"] = kw
            self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=create))

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=OpenAI))
    monkeypatch.setenv("MISTRAL_API_KEY", "mk-test")
    for var in ("MISTRAL_MODEL", "MISTRAL_BASE_URL", "AITESTGEN_MODEL"):
        monkeypatch.delenv(var, raising=False)
    client = make_client(Settings(llm="mistral"))
    assert client.name == "mistral" and client.complete(REQ).text == "ok"
    assert seen["init"]["base_url"] == "https://api.mistral.ai/v1" and seen["init"]["api_key"] == "mk-test"
    assert seen["call"]["model"] == "mistral-small-latest"
    monkeypatch.setenv("MISTRAL_MODEL", "codestral-latest")
    assert make_client(Settings(llm="mistral")).model == "codestral-latest"


def test_mistral_without_key_gives_clear_error(monkeypatch):
    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=object))
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="MISTRAL_API_KEY manquante"):
        make_client(Settings(llm="mistral"))


def test_413_shrinks_requested_output_then_remembers_limit(monkeypatch):
    calls = []

    def create(**kw):
        calls.append(kw.get("max_tokens"))
        if len(calls) == 1:
            raise _HttpError(413, "Request too large ... tokens per minute (TPM): Limit 8000, Requested 9332")
        return _ok_response()

    _fake_openai(monkeypatch, create)
    monkeypatch.setenv("OPENAI_API_KEY", "k")
    client = make_client(Settings(llm="openai", model="m", max_output_tokens=8000))
    assert client.complete(REQ).text == "ok"
    assert calls == [8000, 8000 - (9332 - 8000) - 150]          # l'excédent est retiré de la réponse demandée
    assert client.tpm_limit == 8000
    assert client.complete(REQ).text == "ok" and calls[-1] < 8000   # la limite apprise s'applique aux appels suivants


def test_413_that_cannot_be_fixed_raises_clear_error(monkeypatch):
    from aitestgen.llm.openai_client import RequestTooLarge

    def create(**kw):
        raise _HttpError(413, "Request too large: Limit 8000, Requested 20000")

    _fake_openai(monkeypatch, create)
    monkeypatch.setenv("OPENAI_API_KEY", "k")
    with pytest.raises(RequestTooLarge, match="Mistral"):
        make_client(Settings(llm="openai", model="m", max_output_tokens=8000)).complete(REQ)


def test_http_status_decides_rate_limit_not_digits_in_message():
    from aitestgen.llm.openai_client import _is_rate_limit, _is_too_large

    assert not _is_rate_limit(_HttpError(413, "org_01k429xyz too large"))
    assert _is_rate_limit(_HttpError(429, "slow down")) and _is_too_large(_HttpError(413, "x"))


def test_nvidia_uses_nim_endpoint_key_and_nemotron_default(monkeypatch):
    seen = {}

    def create(**kw):
        seen["call"] = kw
        return _ok_response()

    class OpenAI:
        def __init__(self, **kw):
            seen["init"] = kw
            self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=create))

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=OpenAI))
    monkeypatch.setenv("NVIDIA_API_KEY", "nvapi-test")
    for var in ("NVIDIA_MODEL", "NVIDIA_BASE_URL", "AITESTGEN_MODEL"):
        monkeypatch.delenv(var, raising=False)
    client = make_client(Settings(llm="nvidia"))
    assert client.name == "nvidia" and client.complete(REQ).text == "ok"
    assert seen["init"]["base_url"] == "https://integrate.api.nvidia.com/v1" and seen["init"]["api_key"] == "nvapi-test"
    assert seen["call"]["model"] == "nvidia/nemotron-3-ultra-550b-a55b"
    monkeypatch.delenv("NVIDIA_API_KEY")
    with pytest.raises(RuntimeError, match="NVIDIA_API_KEY manquante"):
        make_client(Settings(llm="nvidia"))
