"""Prompts du système (en anglais : meilleure performance des modèles sur le code).

Quatre « rôles » pour un seul agent LLM :
  generate  -> première suite de tests à partir du code source
  repair    -> corrige une suite qui ne passe pas (syntaxe, assertions fausses)
  improve   -> renforce la suite à partir des mutants survivants (boucle de rétroaction)
  localize  -> localisation de défauts (extension bonus)

Sorties structurées : un bloc ```python pour les tests ; un objet JSON pour la localisation.
"""

from __future__ import annotations

from aitestgen.codeutil import number_lines, truncate_text
from aitestgen.config import Target

TEST_ENGINEER_SYSTEM = """\
You are a senior Python test engineer. You write rigorous pytest unit tests.

Hard requirements for every answer:
- Reply with ONE complete test file inside a single ```python code block, and nothing else of substance.
- Import the module under test exactly as instructed (e.g. `from string_utils import slugify`).
- Test only the public API. Never modify the module under test. Do not mock the module under test.
- Derive expected values from the docstrings AND by carefully executing the code in your head.
  A wrong expected value is worse than a missing test: double-check every literal you assert.
- Assert exact values (==), not just types or truthiness. Check return values AND state changes
  (attributes, history, mutated arguments).
- Cover: nominal cases, boundaries (just below / at / just above every threshold and comparison),
  every branch, every documented exception (`pytest.raises(..., match=...)`), empty/None/zero inputs.
- Tests must be deterministic and fast: no network, no sleeping, no randomness, no file system
  (use the `tmp_path` fixture if you really need files).
- Use `@pytest.mark.parametrize` to keep the file compact. Give tests descriptive names.
- Standard library + pytest only{hypothesis_note}.
"""

HYPOTHESIS_NOTE = (
    " (plus `hypothesis` for a few property-based tests with `@given`, in addition to example-based "
    "tests; keep strategies small and bounded)"
)


def system_prompt(use_hypothesis: bool) -> str:
    return TEST_ENGINEER_SYSTEM.format(hypothesis_note=HYPOTHESIS_NOTE if use_hypothesis else "")


def generate_prompt(target: Target, source: str) -> str:
    return f"""\
Write a pytest test file for the module `{target.module_name}`.

Import it with: `import {target.module_name}` or `from {target.module_name} import ...`.

Module source (`{target.rel_path.as_posix()}`):
```python
{source}
```

Return the complete test file in one ```python block."""


def repair_prompt(target: Target, source: str, tests: str, problem: str) -> str:
    return f"""\
The test file below does not pass against the CURRENT, correct implementation of `{target.module_name}`.
Fix the TEST FILE (never the module). Typical causes: syntax errors, wrong expected values
(re-derive them from the code), wrong exception types/messages, wrong argument order, missing imports.
If a test cannot be made correct, delete it rather than keep a wrong assertion.

Module under test:
```python
{source}
```

Current test file:
```python
{tests}
```

Problems reported by pytest:
```
{truncate_text(problem, 3500)}
```

Return the COMPLETE corrected test file in one ```python block."""


def improve_prompt(target: Target, source: str, tests: str, survivors: list[dict], score: float, attempt: int) -> str:
    items = []
    for s in survivors:
        flag = " (already targeted in a previous round and still survives)" if s.get("retargeted") else ""
        items.append(
            f"- mutant `{s['id']}` in `{s['function']}`, line {s['line']}, operator {s['operator']}{flag}\n"
            f"  diff:\n    " + s["diff"].replace("\n", "\n    ") + "\n"
            f"  context:\n" + "\n".join("    " + ln for ln in s["context"].splitlines())
        )
    mutants_block = "\n".join(items)
    return f"""\
Mutation testing was run on your test suite for `{target.module_name}` (round {attempt}).
Current mutation score: {score:.0%}. Each SURVIVING mutant below is a small change to the source
(shown as a diff) that your tests did NOT detect: no test failed when it was applied.

Your job: strengthen the suite so that each of these mutants would make at least one test FAIL,
while all tests still PASS on the original code.

Guidelines:
- For every survivor, ask: what input/assertion would behave differently between the original and the mutant?
  Typical answers: a boundary value, an exact return value, a state/attribute/history check,
  an exception type or `match=` message, a branch that was never reached, a default argument value.
- Keep ALL existing tests that are correct; add new ones (parametrized when possible).
- Some mutants may be EQUIVALENT (the behaviour is truly identical, e.g. changing `x >= 0` to `x > 0`
  when x == 0 gives the same result). Do not write wrong tests for them; add a short comment
  `# equivalent mutant: <id>` instead.
- Expected values must be exactly right: derive them from the ORIGINAL code.

Module under test:
```python
{number_lines(source)}
```

Current test file:
```python
{tests}
```

Surviving mutants ({len(survivors)} shown):
{mutants_block}

Return the COMPLETE updated test file (existing + new tests) in one ```python block."""


# ---------------------------------------------------------------- localisation de défauts

FL_SYSTEM = """\
You are an expert Python debugger doing fault localization. Given a buggy module and the failing
tests, point at the source line(s) that contain the defect. Reply with JSON only, no prose:
{"suspects": [{"line": <int>, "reason": "<short reason>"}, ...]}
List at most 10 suspects, most suspicious first. Lines are those of the numbered listing."""


def localize_prompt(source: str, failing: list[dict], hybrid_lines: list[tuple[int, float]] | None) -> str:
    fails = []
    for f in failing[:8]:
        fails.append(f"- {f['test']}\n    " + f.get("message", "").replace("\n", "\n    "))
    spectrum = ""
    if hybrid_lines:
        spectrum = (
            "\nSpectrum-based hint (lines executed mostly by failing tests, Ochiai score):\n"
            + "\n".join(f"  line {ln}: {sc:.2f}" for ln, sc in hybrid_lines)
            + "\n"
        )
    return f"""\
The module below contains ONE injected defect. These tests fail:
{chr(10).join(fails)}
{spectrum}
Numbered source:
```python
{number_lines(source)}
```

Return the JSON object with the suspicious lines."""
