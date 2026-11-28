from collections import Counter

from aitestgen.mutation.engine import generate_mutants

SRC = '''\
"""doc"""


def f(a, b):
    """docstring jamais mutée"""
    if a < b and not b == 0:
        return a + b
    x = a * 2
    return "ok"  # pragma: no mutate
'''


def test_all_mutants_compile_and_differ():
    mutants = generate_mutants(SRC)
    assert mutants
    for m in mutants:
        compile(m.mutated_source, "<m>", "exec")
        assert m.mutated_source != SRC


def test_line_numbers_are_preserved():
    for m in generate_mutants(SRC):
        assert len(m.mutated_source.splitlines()) == len(SRC.splitlines())
        changed = [i for i, (a, b) in enumerate(zip(SRC.splitlines(), m.mutated_source.splitlines()), 1) if a != b]
        assert changed and changed[0] == m.line


def test_expected_operators_are_present():
    ops = Counter(m.operator for m in generate_mutants(SRC))
    assert {"ROR", "LCR", "UOI", "AOR", "CRP", "RVR", "SDL"} <= set(ops)


def test_docstrings_and_pragma_lines_are_not_mutated():
    for m in generate_mutants(SRC):
        assert m.line not in (1, 5, 9), m
        assert "docstring" in m.mutated_source


def test_specific_replacements():
    by = {(m.operator, m.original, m.replacement) for m in generate_mutants(SRC)}
    assert ("ROR", "<", "<=") in by and ("ROR", "<", ">=") in by
    assert ("LCR", "and", "or") in by
    assert ("AOR", "+", "-") in by and ("AOR", "*", "/") in by
    assert ("UOI", "not", "") in by
    assert ("SDL", "x = a * 2", "pass") in by


def test_function_attribution_for_methods():
    src = "class A:\n    def m(self):\n        return 1 + 2\n"
    assert {m.function for m in generate_mutants(src)} == {"A.m"}


def test_main_guard_is_ignored():
    src = "def f():\n    return 1\n\nif __name__ == '__main__':\n    print(1 + 2)\n"
    assert all(m.line < 4 for m in generate_mutants(src))


def test_unicode_columns_are_handled():
    src = 'def f(x):\n    s = "été" + str(x)\n    return x + 1\n'
    ops = [(m.original, m.replacement) for m in generate_mutants(src) if m.operator == "AOR"]
    assert ("+", "-") in ops
