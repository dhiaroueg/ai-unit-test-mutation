"""Client OpenAI ou compatible OpenAI (LM Studio, vLLM, Groq, Mistral, ...).

Nécessite ``pip install openai``. Variables : OPENAI_API_KEY, OPENAI_BASE_URL (optionnelle).
"""

from __future__ import annotations

import os
import re
import time

from aitestgen.llm.base import LLMClient, LLMRequest, LLMResponse

DEFAULT_MODEL = "gpt-4.1"
MAX_RATE_LIMIT_RETRIES = 6


def _retry_delay(message: str, attempt: int) -> float:
    """Délai d'attente après une erreur 429 : lit « try again in 1m2.5s / 127.5ms / 3s », sinon exponentiel."""
    m = re.search(r"try again in\s+(?:(\d+)m)?\s*(?:(\d+(?:\.\d+)?)(ms|s))?", message, re.I)
    if m and (m.group(1) or m.group(2)):
        secs = int(m.group(1) or 0) * 60
        if m.group(2):
            secs += float(m.group(2)) / (1000 if m.group(3) == "ms" else 1)
        return min(secs + 0.5, 90.0)
    return min(2.0 ** attempt, 60.0)


def _is_rate_limit(exc: Exception) -> bool:
    code = getattr(exc, "status_code", None)
    if isinstance(code, int):  # le code HTTP fait foi (évite de confondre avec un « 429 » dans un identifiant)
        return code == 429
    msg = str(exc).lower()
    return "429" in msg or "rate limit" in msg


class RequestTooLarge(RuntimeError):
    """La requête dépasse à elle seule la limite par minute du fournisseur (HTTP 413)."""


_TPM_RE = re.compile(r"limit\s+(\d+)\s*,\s*requested\s+(\d+)", re.I)
MIN_OUTPUT_TOKENS = 512
TOKEN_MARGIN = 150


def _is_too_large(exc: Exception) -> bool:
    code = getattr(exc, "status_code", None)
    msg = str(exc).lower()
    return code == 413 or "request too large" in msg or "reduce your message size" in msg


def _shrunk_max_tokens(message: str, current: int) -> tuple[int, int] | None:
    """Depuis « Limit 8000, Requested 9332 » : (nouvelle taille de réponse, limite). None si illisible.

    Le fournisseur compte « entrée + réponse maximale demandée » dans sa limite par minute :
    on retire l'excédent de la réponse demandée (et une petite marge).
    """
    m = _TPM_RE.search(message)
    if not m:
        return None
    limit, requested = int(m.group(1)), int(m.group(2))
    return current - (requested - limit) - TOKEN_MARGIN, limit


def _with_rate_limit_retry(call):
    """Rejoue ``call`` quand le fournisseur répond 429 (quota par minute), puis laisse passer les autres erreurs."""
    for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
        try:
            return call()
        except Exception as exc:  # noqa: BLE001
            if not _is_rate_limit(exc) or attempt == MAX_RATE_LIMIT_RETRIES:
                raise
            time.sleep(_retry_delay(str(exc), attempt))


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
        self.tpm_limit: int | None = None      # appris à la première erreur 413
        self._token_param = "max_tokens"

    def _output_budget(self, request: LLMRequest) -> int:
        """Taille de réponse demandée, plafonnée une fois la limite par minute connue."""
        if not self.tpm_limit:
            return self.max_tokens
        est_input = (len(request.system) + len(request.user)) // 3 + 100
        return max(MIN_OUTPUT_TOKENS, min(self.max_tokens, self.tpm_limit - est_input - TOKEN_MARGIN))

    def _create(self, kwargs: dict, max_tokens: int):
        def call():
            return self.client.chat.completions.create(**{self._token_param: max_tokens}, **kwargs)

        try:
            return _with_rate_limit_retry(call)
        except Exception as exc:  # noqa: BLE001
            # Les modèles « raisonnement » exigent max_completion_tokens et refusent temperature.
            msg = str(exc).lower()
            if self._token_param == "max_tokens" and not _is_too_large(exc) and ("max_tokens" in msg or "temperature" in msg):
                kwargs.pop("temperature", None)
                self._token_param = "max_completion_tokens"
                return _with_rate_limit_retry(call)
            raise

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
        budget = self._output_budget(request)
        for _ in range(3):
            try:
                resp = self._create(kwargs, budget)
                break
            except Exception as exc:  # noqa: BLE001
                if not _is_too_large(exc):
                    raise
                shrunk = _shrunk_max_tokens(str(exc), budget)
                if shrunk is None or shrunk[0] < MIN_OUTPUT_TOKENS:
                    raise RequestTooLarge(
                        "Requête trop grande pour la limite de tokens par minute de ce modèle"
                        + (f" ({shrunk[1]} tokens)" if shrunk else "")
                        + " : choisis un modèle avec une limite plus haute (Mistral, ou llama-3.3-70b-versatile "
                          "sur Groq) ou utilise Ollama. Détail : " + str(exc)[:200]) from exc
                budget, self.tpm_limit = shrunk
        else:
            raise RequestTooLarge("Requête toujours trop grande après réduction de la réponse demandée.")
        usage = getattr(resp, "usage", None)
        return LLMResponse(
            text=resp.choices[0].message.content or "",
            input_tokens=getattr(usage, "prompt_tokens", 0) or 0,
            output_tokens=getattr(usage, "completion_tokens", 0) or 0,
            latency_s=time.time() - t0,
            model=self.model,
        )
