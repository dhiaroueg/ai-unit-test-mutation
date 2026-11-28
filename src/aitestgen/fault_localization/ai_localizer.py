"""Localisation de défauts par LLM : sortie JSON structurée {"suspects": [{"line", "reason"}]}."""

from __future__ import annotations

from aitestgen import prompts
from aitestgen.codeutil import extract_json
from aitestgen.llm import LLMRequest, TrackedLLM


def parse_suspects(text: str, n_source_lines: int) -> list[int]:
    """Valide la réponse JSON : numéros de ligne entiers dans le fichier, sans doublon, ordre conservé."""
    data = extract_json(text)
    items = []
    if isinstance(data, dict):
        items = data.get("suspects") or data.get("lines") or []
    elif isinstance(data, list):
        items = data
    lines: list[int] = []
    for it in items:
        raw = it.get("line") if isinstance(it, dict) else it
        try:
            ln = int(raw)
        except (TypeError, ValueError):
            continue
        if 1 <= ln <= n_source_lines and ln not in lines:
            lines.append(ln)
    return lines[:10]


def ai_localize(
    llm: TrackedLLM,
    buggy_source: str,
    module_file: str,
    failing: list[dict],
    hybrid_hint: list[tuple[int, float]] | None,
    tag: str,
) -> list[int]:
    request = LLMRequest(
        role="localize",
        system=prompts.FL_SYSTEM,
        user=prompts.localize_prompt(buggy_source, failing, hybrid_hint),
        context={"source": buggy_source, "module_file": module_file, "failing": failing},
    )
    try:
        response = llm.complete(request, tag=tag)
    except Exception as exc:  # noqa: BLE001
        print(f"    ! appel LLM en échec (localize) : {exc}", flush=True)
        return []
    return parse_suspects(response.text, len(buggy_source.splitlines()))
