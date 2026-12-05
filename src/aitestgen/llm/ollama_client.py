"""Client Ollama (modèle local) – aucune dépendance, simple appel HTTP.

Prérequis : ``ollama serve`` + ``ollama pull qwen2.5-coder:7b`` (ou autre modèle de code).
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

from aitestgen.llm.base import LLMClient, LLMRequest, LLMResponse

DEFAULT_MODEL = "qwen2.5-coder:7b"


class OllamaClient(LLMClient):
    name = "ollama"

    def __init__(self, model: str | None = None, temperature: float | None = 0.2, max_tokens: int = 8000):
        self.model = model or os.environ.get("OLLAMA_MODEL") or os.environ.get("AITESTGEN_MODEL") or DEFAULT_MODEL
        self.host = (os.environ.get("OLLAMA_HOST") or os.environ.get("OLLAMA_BASE_URL")
                     or "http://localhost:11434").strip().rstrip("/")
        if not self.host.startswith("http"):
            self.host = "http://" + self.host
        self.temperature = 0.2 if temperature is None else temperature
        self.max_tokens = max_tokens

    def complete(self, request: LLMRequest) -> LLMResponse:
        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": request.system},
                {"role": "user", "content": request.user},
            ],
            "options": {"temperature": self.temperature, "num_predict": self.max_tokens, "num_ctx": 16384},
        }
        req = urllib.request.Request(
            f"{self.host}/api/chat", data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=900) as fh:
                data = json.loads(fh.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Ollama injoignable sur {self.host} : {exc}") from exc
        return LLMResponse(
            text=data.get("message", {}).get("content", ""),
            input_tokens=data.get("prompt_eval_count", 0),
            output_tokens=data.get("eval_count", 0),
            latency_s=time.time() - t0,
            model=self.model,
        )
