import math

import pytest

from aitestgen.fault_localization import sbfl
from aitestgen.fault_localization.ai_localizer import parse_suspects


def test_tarantula_known_values():
    # ef=1,nf=0,ep=0,np=3 -> ligne exécutée uniquement par le test en échec : suspicion maximale
    assert sbfl.tarantula(1, 0, 0, 3) == 1.0
    # exécutée par tous les tests -> 0.5
    assert sbfl.tarantula(1, 0, 3, 0) == pytest.approx(0.5)
    assert sbfl.tarantula(0, 1, 2, 2) == 0.0
    assert sbfl.tarantula(0, 0, 0, 0) == 0.0


def test_ochiai_known_values():
    assert sbfl.ochiai(1, 0, 0, 3) == 1.0
    assert sbfl.ochiai(1, 0, 3, 0) == pytest.approx(1 / math.sqrt(1 * 4))
    assert sbfl.ochiai(0, 2, 3, 0) == 0.0


def test_rank_tie_breaks():
    scores = {1: 0.9, 2: 0.5, 3: 0.5, 4: 0.5, 5: 0.0}
    assert sbfl.rank_of_bug(scores, {1}) == 1
    assert sbfl.rank_of_bug(scores, {3}, "best") == 2
    assert sbfl.rank_of_bug(scores, {3}, "worst") == 4
    assert sbfl.rank_of_bug(scores, {3}, "average") == 3
    # plusieurs lignes fautives : on garde la meilleure
    assert sbfl.rank_of_bug(scores, {5, 1}) == 1


def test_rank_in_list_and_exam():
    assert sbfl.rank_in_list([7, 3, 9], {3}, 40) == 2
    assert sbfl.rank_in_list([7, 9], {3}, 40) == 41
    assert sbfl.exam_score(4, 40) == 0.1
    assert sbfl.exam_score(100, 40) == 1.0


def test_summarize():
    s = sbfl.summarize([0.1, 0.5], [1, 6])
    assert s["top1"] == 1 and s["top5"] == 1 and s["top10"] == 2
    assert s["mean_exam"] == pytest.approx(0.3)


def test_spectrum_from_coverage_and_scores():
    cov = {"files": {"m.py": {
        "executed_lines": [1, 2, 3], "missing_lines": [4],
        "contexts": {
            "1": [""],                                   # exécutée à l'import -> tous les tests
            "2": ["t.py::a|run", "t.py::b|run"],
            "3": ["t.py::a|run"],
        },
    }}}
    outcomes = {"t.py::a": {"outcome": "failed"}, "t.py::b": {"outcome": "passed"},
                "t.py::c": {"outcome": "passed"}}
    sp = sbfl.spectrum_from_coverage(cov, outcomes)
    assert sp.executable_lines == {1, 2, 3, 4}
    assert sp.covered[1] == {"t.py::a", "t.py::b", "t.py::c"}
    scores = sbfl.suspiciousness(sp, "ochiai")
    assert scores[3] > scores[2] > scores[1] > scores[4] == 0.0


def test_parse_suspects_validates_lines():
    text = '```json\n{"suspects": [{"line": 5, "reason": "x"}, {"line": 500}, {"line": "7"}, {"line": 5}, "bad"]}\n```'
    assert parse_suspects(text, 20) == [5, 7]
    assert parse_suspects("pas du json", 20) == []
    assert parse_suspects("[3, 4]", 20) == [3, 4]
