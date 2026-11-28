"""Tests d'intégration : exécution isolée, couverture, contextes par test, mutation."""

from aitestgen.config import Settings
from aitestgen.mutation import run_mutation
from aitestgen.runner import coverage_summary, make_workspace, run_pytest

from conftest import TINY_STRONG_TESTS, TINY_WEAK_TESTS


def test_isolated_run_with_coverage(tiny_target):
    ws = make_workspace(tiny_target.src_root, TINY_STRONG_TESTS)
    try:
        run = run_pytest(ws, cov_target=ws.module_path(tiny_target.rel_path))
        assert run.ok, run.stdout
        assert len(run.passed_ids) == 5 + 1 + 1
        cov = coverage_summary(run.cov_json)
        assert cov["line"] > 0.9 and cov["branch"] > 0.9
    finally:
        ws.cleanup()


def test_failing_suite_is_reported_with_frames(tiny_target):
    bad = "from tiny import clamp\n\ndef test_wrong():\n    assert clamp(5, 0, 10) == 6\n"
    ws = make_workspace(tiny_target.src_root, bad)
    try:
        run = run_pytest(ws)
        assert not run.ok and len(run.failed_ids) == 1
        assert "assert" in next(iter(run.tests.values()))["message"]
    finally:
        ws.cleanup()


def test_syntax_error_is_a_collection_error(tiny_target):
    ws = make_workspace(tiny_target.src_root, "def test_x(:\n    pass\n")
    try:
        run = run_pytest(ws)
        assert not run.ok and run.collect_errors
    finally:
        ws.cleanup()


def test_per_test_coverage_contexts_match_node_ids(tiny_target):
    """Hypothèse centrale du SBFL : contextes coverage.py == identifiants de test du plugin."""
    ws = make_workspace(tiny_target.src_root, TINY_STRONG_TESTS)
    try:
        run = run_pytest(ws, cov_target=ws.module_path(tiny_target.rel_path), per_test_context=True)
        info = next(iter(run.cov_json["files"].values()))
        seen = {c.rsplit("|", 1)[0] for ctxs in info["contexts"].values() for c in ctxs if c}
        assert seen and seen <= set(run.tests)
    finally:
        ws.cleanup()


def test_mutation_strong_vs_weak_suite(tiny_target):
    cfg = Settings(workers=2)
    strong = run_mutation(tiny_target, TINY_STRONG_TESTS, cfg)
    weak = run_mutation(tiny_target, TINY_WEAK_TESTS, cfg)
    assert strong.total == weak.total > 10
    assert strong.score > 0.8
    assert weak.score < strong.score
    assert weak.survived > strong.survived
    # chaque survivant porte les infos nécessaires au prompt
    for m in weak.survivors:
        assert m.diff and m.line and m.function


def test_pragma_no_mutate_excludes_lines(tiny_target):
    result = run_mutation(tiny_target, TINY_STRONG_TESTS, Settings(workers=2))
    assert all(m.function != "is_even" for m in result.mutants)
