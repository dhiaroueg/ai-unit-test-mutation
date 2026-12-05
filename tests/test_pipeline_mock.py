"""Tests de bout en bout du pipeline avec le moteur « mock » (hors-ligne, déterministe)."""

import json

import pytest

from aitestgen.codeutil import check_syntax, extract_code
from aitestgen.config import Settings, Target
from aitestgen.llm import TrackedLLM, make_client
from aitestgen.llm.base import LLMRequest
from aitestgen.llm.mock_client import MockLLM
from aitestgen.pipeline import Pipeline
from aitestgen.report import build_report
from aitestgen.runner import make_workspace, run_pytest

from conftest import TARGETS


@pytest.mark.parametrize("module", ["string_utils", "bank_account", "shopping_cart", "validators"])
def test_mock_generates_valid_green_suite_without_hallucinations(module):
    target = Target.from_file(TARGETS / f"{module}.py")
    source = target.module_file.read_text(encoding="utf-8")
    llm = MockLLM(error_rate=0.0)
    resp = llm.complete(LLMRequest("generate", "", "", {
        "module_name": target.module_name, "source": source, "src_root": target.src_root}))
    code = extract_code(resp.text)
    assert check_syntax(code) is None
    ws = make_workspace(target.src_root, code)
    try:
        assert run_pytest(ws).ok
    finally:
        ws.cleanup()


def test_full_pipeline_improves_and_reports(tiny_target, tmp_path):
    cfg = Settings(llm="mock", iterations=2, workers=2, out_dir=tmp_path / "out", mock_error_rate=0.5)
    run_dir = tmp_path / "out" / "run"
    run_dir.mkdir(parents=True)
    llm = TrackedLLM(make_client(cfg), run_dir / "llm_calls.jsonl")
    summary = Pipeline(llm, cfg, run_dir).run_target(tiny_target)

    before, after = summary["before"], summary["after"]
    assert before["mutation"]["score"] <= after["mutation"]["score"]
    assert after["line_cov"] >= before["line_cov"]
    # le taux d'hallucination simulé a déclenché la boucle de réparation
    assert summary["totals"]["repair_attempts"] >= 1
    assert (run_dir / tiny_target.name / "final" / f"test_{tiny_target.name}.py").exists()
    calls = [json.loads(line) for line in (run_dir / "llm_calls.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {"generate", "repair"} <= {c["role"] for c in calls}
    report = build_report(run_dir)
    text = report.read_text(encoding="utf-8")
    assert "Mutation score" in text and "mock" in text
    assert (run_dir / "summary.csv").exists()


def test_make_client_rejects_unknown_provider():
    with pytest.raises(ValueError):
        make_client(Settings(llm="inconnu"))
