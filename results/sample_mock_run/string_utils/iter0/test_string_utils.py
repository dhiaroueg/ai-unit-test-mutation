"""Tests générés par le moteur heuristique « mock » (pas un LLM)."""
import re

import pytest

from string_utils import (
    caesar_cipher,
    is_palindrome,
    slugify,
    truncate,
    word_frequencies,
)


@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('Hello World', 50, ), ('value', 'hello-world'), None, id="c0"),
    pytest.param((), [], ('Été à Paris', 10, ), ('value', 'ete-a-pari'), None, id="c1"),
    pytest.param((), [], ('NFKD', 100, ), ('value', 'nfkd'), None, id="c2"),
])
def test_slugify_values(ctor, setup, args, expected, state):
    obj = None
    result = slugify(*args)
    kind, want = expected
    if kind == 'value':
        assert result == want
    elif kind == 'repr':
        assert repr(result) == want
    elif kind == 'type':
        assert type(result).__name__ == want
    if state is not None:
        assert repr(vars(obj)) == state

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('Level', ), ('value', True), None, id="c0"),
    pytest.param((), [], ('été', ), ('value', True), None, id="c1"),
    pytest.param((), [], ('abc', ), ('value', False), None, id="c2"),
])
def test_is_palindrome_values(ctor, setup, args, expected, state):
    obj = None
    result = is_palindrome(*args)
    kind, want = expected
    if kind == 'value':
        assert result == want
    elif kind == 'repr':
        assert repr(result) == want
    elif kind == 'type':
        assert type(result).__name__ == want
    if state is not None:
        assert repr(vars(obj)) == state

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('abc xyz', 25, ), ('value', 'zab wxy'), None, id="c0"),
    pytest.param((), [], ('xxxxxxxxxxxx', 100, ), ('value', 'tttttttttttt'), None, id="c1"),
    pytest.param((), [], ('', 2, ), ('value', ''), None, id="c2"),
])
def test_caesar_cipher_values(ctor, setup, args, expected, state):
    obj = None
    result = caesar_cipher(*args)
    kind, want = expected
    if kind == 'value':
        assert result == want
    elif kind == 'repr':
        assert repr(result) == want
    elif kind == 'type':
        assert type(result).__name__ == want
    if state is not None:
        assert repr(vars(obj)) == state

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('the cat and the hat and THE bat', None, ), ('value', [('the', 3), ('and', 2), ('bat', 1), ('cat', 1), ('hat', 1)]), None, id="c0"),
    pytest.param((), [], ('xxxxxxxxxxxx', None, ), ('value', [('xxxxxxxxxxxx', 1)]), None, id="c1"),
    pytest.param((), [], ('a', 100, ), ('value', [('a', 1)]), None, id="c2"),
])
def test_word_frequencies_values(ctor, setup, args, expected, state):
    obj = None
    result = word_frequencies(*args)
    kind, want = expected
    if kind == 'value':
        assert result == want
    elif kind == 'repr':
        assert repr(result) == want
    elif kind == 'type':
        assert type(result).__name__ == want
    if state is not None:
        assert repr(vars(obj)) == state

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('', 5, '...', ), ('value', ''), None, id="c0"),
    pytest.param((), [], ('abcba', 100, '', ), ('value', 'abcba'), None, id="c1"),
    pytest.param((), [], ('...', 100, 'short', ), ('value', '...'), None, id="c2"),
])
def test_truncate_values(ctor, setup, args, expected, state):
    obj = None
    result = truncate(*args)
    kind, want = expected
    if kind == 'value':
        assert result == want
    elif kind == 'repr':
        assert repr(result) == want
    elif kind == 'type':
        assert type(result).__name__ == want
    if state is not None:
        assert repr(vars(obj)) == state
