from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TARGETS = PROJECT_ROOT / "examples" / "targets"

TINY_SOURCE = '''\
"""Module minuscule pour les tests de l'outil."""


def clamp(value, low, high):
    """Borne ``value`` dans [low, high]."""
    if value < low:
        return low
    if value > high:
        return high
    return value


def is_even(n):
    return n % 2 == 0  # pragma: no mutate


class Counter:
    def __init__(self, start=0):
        self.value = start

    def inc(self, by=1):
        self.value += by
        return self.value
'''

TINY_STRONG_TESTS = '''\
import pytest
from tiny import clamp, Counter, is_even


@pytest.mark.parametrize("v, lo, hi, want", [(5, 0, 10, 5), (-1, 0, 10, 0), (11, 0, 10, 10), (0, 0, 10, 0), (10, 0, 10, 10)])
def test_clamp(v, lo, hi, want):
    assert clamp(v, lo, hi) == want


def test_counter():
    c = Counter()
    assert c.inc() == 1
    assert c.inc(5) == 6
    assert c.value == 6
    assert Counter(10).value == 10


def test_even():
    assert is_even(2) and not is_even(3)
'''

TINY_WEAK_TESTS = '''\
from tiny import clamp, Counter


def test_clamp_runs():
    assert clamp(5, 0, 10) is not None
'''


@pytest.fixture()
def tiny_target(tmp_path):
    from aitestgen.config import Target

    src = tmp_path / "pkg"
    src.mkdir()
    (src / "tiny.py").write_text(TINY_SOURCE, encoding="utf-8")
    return Target.from_file(src / "tiny.py")
