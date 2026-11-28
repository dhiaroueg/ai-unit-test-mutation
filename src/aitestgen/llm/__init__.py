from __future__ import annotations

from aitestgen.config import Settings
from aitestgen.llm.base import LLMClient, LLMRequest, LLMResponse, LLMStats, TrackedLLM

PROVIDERS = ("mock", "anthropic", "openai", "ollama")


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
    if name == "ollama":
        from aitestgen.llm.ollama_client import OllamaClient

        return OllamaClient(**kw)
    raise ValueError(f"Fournisseur LLM inconnu : {settings.llm!r} (choix : {', '.join(PROVIDERS)})")


__all__ = ["LLMClient", "LLMRequest", "LLMResponse", "LLMStats", "TrackedLLM", "make_client", "PROVIDERS"]
