from __future__ import annotations

import os

from aitestgen.config import Settings
from aitestgen.llm.base import LLMClient, LLMRequest, LLMResponse, LLMStats, TrackedLLM

PROVIDERS = ("mock", "anthropic", "openai", "ollama", "groq", "mistral", "nvidia")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_DEFAULT_MODEL = "openai/gpt-oss-20b"

# API distantes qui parlent le protocole OpenAI : même client, URL/clé/modèle différents.
OPENAI_COMPATIBLE = {
    "groq": dict(base_url=GROQ_BASE_URL, base_env="GROQ_BASE_URL", key_env="GROQ_API_KEY",
                 model_env="GROQ_MODEL", default_model=GROQ_DEFAULT_MODEL),
    "mistral": dict(base_url="https://api.mistral.ai/v1", base_env="MISTRAL_BASE_URL", key_env="MISTRAL_API_KEY",
                    model_env="MISTRAL_MODEL", default_model="mistral-small-latest"),
    "nvidia": dict(base_url="https://integrate.api.nvidia.com/v1", base_env="NVIDIA_BASE_URL", key_env="NVIDIA_API_KEY",
                   model_env="NVIDIA_MODEL", default_model="nvidia/nemotron-3-ultra-550b-a55b"),
}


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
    if name in OPENAI_COMPATIBLE:
        from aitestgen.llm.openai_client import OpenAIClient

        spec = OPENAI_COMPATIBLE[name]
        key = os.environ.get(spec["key_env"])
        if not key:
            raise RuntimeError(f"{spec['key_env']} manquante : renseignez-la dans .env ({spec['key_env']}=...) "
                               "ou dans l'interface (page « Modèle IA »).")
        kw["model"] = settings.model or os.environ.get(spec["model_env"]) or os.environ.get("AITESTGEN_MODEL") \
            or spec["default_model"]
        client = OpenAIClient(api_key=key, base_url=os.environ.get(spec["base_env"]) or spec["base_url"], **kw)
        client.name = name
        return client
    if name == "ollama":
        from aitestgen.llm.ollama_client import OllamaClient

        return OllamaClient(**kw)
    raise ValueError(f"Fournisseur LLM inconnu : {settings.llm!r} (choix : {', '.join(PROVIDERS)})")


__all__ = ["LLMClient", "LLMRequest", "LLMResponse", "LLMStats", "TrackedLLM", "make_client", "PROVIDERS"]
