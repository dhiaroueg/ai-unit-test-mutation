from aitestgen.codeutil import (check_syntax, extract_code, extract_json, function_of_line,
                                list_test_functions, prune_tests)

TESTS = '''\
import pytest


@pytest.mark.parametrize("x", [1, 2])
def test_a(x):
    assert x


def test_b():
    assert True


class TestC:
    def test_d(self):
        assert 1
'''


def test_extract_code_variants():
    assert extract_code("blabla\n```python\nx = 1\n```\nfin") == "x = 1\n"
    assert extract_code("```\ny = 2\n```") == "y = 2\n"
    assert extract_code("```python\nz = 3\n").strip() == "z = 3"          # bloc non fermé (troncature)
    assert extract_code("x = 1") == "x = 1\n"                              # code brut
    assert extract_code("ceci n'est pas du code !!") is None
    longest = extract_code("```python\na=1\n```\n```python\nb=2\nc=3\n```")
    assert "c=3" in longest


def test_extract_json():
    assert extract_json('texte {"a": [1, 2]} fin') == {"a": [1, 2]}
    assert extract_json("```json\n[1, 2]\n```") == [1, 2]
    assert extract_json("rien") is None


def test_check_syntax():
    assert check_syntax("x = 1") is None
    assert "ligne 1" in check_syntax("def (:")


def test_prune_tests_removes_decorators_and_methods():
    out = prune_tests(TESTS, {"test_a", "test_d"})
    assert "test_a" not in out and "parametrize" not in out and "test_d" not in out
    assert "test_b" in out and "TestC" not in out    # classe devenue vide : supprimée
    assert check_syntax(out) is None
    partial = prune_tests(TESTS, {"test_b"})
    assert "class TestC" in partial and "test_d" in partial and check_syntax(partial) is None
    assert sorted(list_test_functions(TESTS)) == ["test_a", "test_b", "test_d"]


def test_function_of_line():
    src = "X = 1\n\n\nclass A:\n    def m(self):\n        return 1\n\n\ndef g():\n    return 2\n"
    assert function_of_line(src, 1) == "<module>"
    assert function_of_line(src, 6) == "A.m"
    assert function_of_line(src, 10) == "g"
