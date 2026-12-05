"""Client OpenAI ou compatible OpenAI (LM Studio, vLLM, Groq, Mistral, ...).

Nécessite ``pip install openai``. Variables : OPENAI_API_KEY, OPENAI_BASE_URL (optionnelle).
"""

from __future__ import annotations

import os
import time

from aitestgen.llm.base import LLMClient, LLMRequest, LLMResponse

DEFAULT_MODEL = "gpt-4.1"


class OpenAIClient(LLMClient):
    name = "openai"

    def __init__(self, model: str | None = None, temperature: float | None = 0.2, max_tokens: int = 8000,
                 api_key: str | None = None, base_url: str | None = None):
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("Installez le SDK : pip install openai") from exc
        base_url = base_url or os.environ.get("OPENAI_BASE_URL")
        api_key = api_key or os.environ.get("OPENAI_API_KEY") or ("not-needed" if base_url else None)
        if not api_key:
            raise RuntimeError("Variable d'environnement OPENAI_API_KEY manquante.")
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model or os.environ.get("AITESTGEN_MODEL") or DEFAULT_MODEL
        self.temperature = temperature
        self.max_tokens = max_tokens

    def complete(self, request: LLMRequest) -> LLMResponse:
        kwargs = dict(
            model=self.model,
            messages=[
                {"role": "system", "content": request.system},
                {"role": "user", "content": request.user},
            ],
        )
        if self.temperature is not None:
            kwargs["temperature"] = self.temperature
        t0 = time.time()
        try:
            resp = self.client.chat.completions.create(max_tokens=self.max_tokens, **kwargs)
        except Exception as exc:  # noqa: BLE001
            # Les modèles « raisonnement » exigent max_completion_tokens et refusent temperature.
            msg = str(exc).lower()
            if "max_tokens" in msg or "temperature" in msg:
                kwargs.pop("temperature", None)
                resp = self.client.chat.completions.create(max_completion_tokens=self.max_tokens, **kwargs)
            else:
                raise
        usage = getattr(resp, "usage", None)
        return LLMResponse(
            text=resp.choices[0].message.content or "",
            input_tokens=getattr(usage, "prompt_tokens", 0) or 0,
            output_tokens=getattr(usage, "completion_tokens", 0) or 0,
            latency_s=time.time() - t0,
            model=self.model,
        )
