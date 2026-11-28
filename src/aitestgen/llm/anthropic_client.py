"""Client Anthropic (Claude) – nécessite ``pip install anthropic`` et ANTHROPIC_API_KEY."""

from __future__ import annotations

import os
import time

from aitestgen.llm.base import LLMClient, LLMRequest, LLMResponse

DEFAULT_MODEL = "claude-sonnet-5-5"


class AnthropicClient(LLMClient):
    name = "anthropic"

    def __init__(self, model: str | None = None, temperature: float | None = 0.2, max_tokens: int = 8000):
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("Installez le SDK : pip install anthropic") from exc
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("Variable d'environnement ANTHROPIC_API_KEY manquante.")
        self._anthropic = anthropic
        self.client = anthropic.Anthropic()
        self.model = model or os.environ.get("AITESTGEN_MODEL") or DEFAULT_MODEL
        self.temperature = temperature
        self.max_tokens = max_tokens

    def complete(self, request: LLMRequest) -> LLMResponse:
        kwargs = dict(
            model=self.model,
            max_tokens=self.max_tokens,
            system=request.system,
            messages=[{"role": "user", "content": request.user}],
        )
        if self.temperature is not None:
            kwargs["temperature"] = self.temperature
        t0 = time.time()
        try:
            msg = self.client.messages.create(**kwargs)
        except self._anthropic.BadRequestError as exc:
            # Certains modèles refusent le paramètre temperature : on réessaie sans.
            if "temperature" in str(exc).lower() and "temperature" in kwargs:
                kwargs.pop("temperature")
                self.temperature = None
                msg = self.client.messages.create(**kwargs)
            else:
                raise
        text = "".join(block.text for block in msg.content if getattr(block, "type", "") == "text")
        return LLMResponse(
            text=text,
            input_tokens=getattr(msg.usage, "input_tokens", 0),
            output_tokens=getattr(msg.usage, "output_tokens", 0),
            latency_s=time.time() - t0,
            model=self.model,
        )
