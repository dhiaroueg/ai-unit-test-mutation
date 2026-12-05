from __future__ import annotations

import os

from aitestgen.config import Settings
from aitestgen.llm.base import LLMClient, LLMRequest, LLMResponse, LLMStats, TrackedLLM

PROVIDERS = ("mock", "anthropic", "openai", "ollama", "groq")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_DEFAULT_MODEL = "openai/gpt-oss-20b"


def make_client(settings: Settings) -> LLMClient:
    """Fabrique le client correspondant à ``settings.llm`` (imports paresseux)."""
    name = settings.llm.lower()
    kw = dict(model=settings.model, temperature=settings.temperature, max_tokens=settings.max_output_tokens)
    if name == "mock":
        from aitestgen.llm.mock_client import MockLLM

        return MockLLM(seed=settings.seed, error_rate=settings.mock_error_rate)
    if name == "anthropic":
        from aitestgen.llm.anthropic_client import AnthropicClient

        return AnthropicClient(**kw)
    if name == "openai":
        from aitestgen.llm.openai_client import OpenAIClient

        return OpenAIClient(**kw)
    if name == "groq":
        from aitestgen.llm.openai_client import OpenAIClient

        key = os.environ.get("GROQ_API_KEY")
        if not key:
            raise RuntimeError("GROQ_API_KEY manquante : renseignez-la dans .env (GROQ_API_KEY=gsk_...) "
                               "ou dans le terminal ($env:GROQ_API_KEY=\"gsk_...\").")
        kw["model"] = settings.model or os.environ.get("GROQ_MODEL") or os.environ.get("AITESTGEN_MODEL") \
            or GROQ_DEFAULT_MODEL
        client = OpenAIClient(api_key=key, base_url=os.environ.get("GROQ_BASE_URL") or GROQ_BASE_URL, **kw)
        client.name = "groq"
        return client
    if name == "ollama":
        from aitestgen.llm.ollama_client import OllamaClient

        return OllamaClient(**kw)
    raise ValueError(f"Fournisseur LLM inconnu : {settings.llm!r} (choix : {', '.join(PROVIDERS)})")


__all__ = ["LLMClient", "LLMRequest", "LLMResponse", "LLMStats", "TrackedLLM", "make_client", "PROVIDERS"]
