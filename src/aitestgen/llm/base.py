"""Interface commune des modèles de langage + suivi (journal des appels, tokens, temps)."""

from __future__ import annotations

import json
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class LLMRequest:
    role: str          # generate | repair | improve | localize
    system: str
    user: str
    # Données structurées pour le moteur « mock » (ignorées par les vrais LLM).
    context: dict = field(default_factory=dict)


@dataclass
class LLMResponse:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_s: float = 0.0
    model: str = ""


class LLMClient(ABC):
    name: str = "base"
    model: str = ""

    @abstractmethod
    def complete(self, request: LLMRequest) -> LLMResponse: ...


@dataclass
class LLMStats:
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0

    def minus(self, other: "LLMStats") -> "LLMStats":
        return LLMStats(
            self.calls - other.calls,
            self.input_tokens - other.input_tokens,
            self.output_tokens - other.output_tokens,
            self.seconds - other.seconds,
        )

    def to_dict(self) -> dict:
        return {
            "calls": self.calls, "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens, "seconds": round(self.seconds, 2),
        }


class TrackedLLM:
    """Enveloppe un client : cumule les statistiques et journalise chaque échange (JSONL)."""

    def __init__(self, client: LLMClient, log_path: Path | None = None):
        self.client = client
        self.log_path = log_path
        self.stats = LLMStats()
        if log_path:
            log_path.parent.mkdir(parents=True, exist_ok=True)

    @property
    def name(self) -> str:
        return f"{self.client.name}:{self.client.model}" if self.client.model else self.client.name

    def snapshot(self) -> LLMStats:
        return LLMStats(**self.stats.__dict__)

    def complete(self, request: LLMRequest, tag: str = "") -> LLMResponse:
        t0 = time.time()
        response = self.client.complete(request)
        latency = response.latency_s or (time.time() - t0)
        self.stats.calls += 1
        self.stats.input_tokens += response.input_tokens
        self.stats.output_tokens += response.output_tokens
        self.stats.seconds += latency
        if self.log_path:
            entry = {
                "tag": tag, "role": request.role, "model": response.model or self.client.model,
                "latency_s": round(latency, 2),
                "input_tokens": response.input_tokens, "output_tokens": response.output_tokens,
                "system": request.system, "prompt": request.user, "response": response.text,
            }
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return response
