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
    pytest.param((), [], ('Été à Paris', 51, ), ('value', 'ete-a-paris'), None, id="c3"),
    pytest.param((), [], ('  Été à Paris !! ', 49, ), ('value', 'ete-a-paris'), None, id="c4"),
    pytest.param((), [], ('ascii', 100, ), ('value', 'ascii'), None, id="c5"),
    pytest.param((), [], ('a--b__c', 50, ), ('value', 'a-b-c'), None, id="c6"),
    pytest.param((), [], ('  Spaced   out  ', 1, ), ('value', 's'), None, id="c7"),
    pytest.param((), [], ('  Spaced   out  ', 50, ), ('value', 'spaced-out'), None, id="c8"),
    pytest.param((), [], ('x' * 60, 50, ), ('value', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'), None, id="c9"),
    pytest.param((), [], ('Déjà vu', 10, ), ('value', 'deja-vu'), None, id="c10"),
    pytest.param((), [], ('NFKD', 50, ), ('value', 'nfkd'), None, id="c11"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param((), [], ('---', -1, ), ValueError, 'max_length must be >= 1', id="c0"),
    pytest.param((), [], ('NFKD', -1, ), ValueError, 'max_length must be >= 1', id="c1"),
    pytest.param((), [], ('Hello, World!', 0, ), ValueError, 'max_length must be >= 1', id="c2"),
    pytest.param((), [], ('a--b__c', -1, ), ValueError, 'max_length must be >= 1', id="c3"),
])
def test_slugify_raises(ctor, setup, args, exc, message):
    with pytest.raises(exc, match=re.escape(message)):
        slugify(*args)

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
    pytest.param((), [], ('Hello World', 10, ), ('value', 'Rovvy Gybvn'), None, id="c3"),
    pytest.param((), [], ('a', 5, ), ('value', 'f'), None, id="c4"),
    pytest.param((), [], ('  Spaced   out  ', 27, ), ('value', '  Tqbdfe   pvu  '), None, id="c5"),
    pytest.param((), [], ('z', 100, ), ('value', 'v'), None, id="c6"),
    pytest.param((), [], ('  Spaced   out  ', 1, ), ('value', '  Tqbdfe   pvu  '), None, id="c7"),
    pytest.param((), [], ('a', 0, ), ('value', 'a'), None, id="c8"),
    pytest.param((), [], ('xxxxxxxxxxxx', -1, ), ('value', 'wwwwwwwwwwww'), None, id="c9"),
    pytest.param((), [], ('a', 26, ), ('value', 'a'), None, id="c10"),
    pytest.param((), [], ('a', -1, ), ('value', 'z'), None, id="c11"),
    pytest.param((), [], ('Hello World', 26, ), ('value', 'Hello World'), None, id="c12"),
    pytest.param((), [], ('Z', 0, ), ('value', 'Z'), None, id="c13"),
    pytest.param((), [], ('A', 0, ), ('value', 'A'), None, id="c14"),
    pytest.param((), [], ('abcba', 100, ), ('value', 'wxyxw'), None, id="c15"),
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
    pytest.param((), [], ('the cat and the hat and THE bat', 0, ), ('value', []), None, id="c3"),
    pytest.param((), [], ('Hello World', 10, ), ('value', [('hello', 1), ('world', 1)]), None, id="c4"),
    pytest.param((), [], ("[a-z']+", 5, ), ('value', [('a', 1), ("z'", 1)]), None, id="c5"),
    pytest.param((), [], ('abcba', 5, ), ('value', [('abcba', 1)]), None, id="c6"),
    pytest.param((), [], ('Hello World', 100, ), ('value', [('hello', 1), ('world', 1)]), None, id="c7"),
    pytest.param((), [], ('abcba', 100, ), ('value', [('abcba', 1)]), None, id="c8"),
    pytest.param((), [], ('Hello World', 1, ), ('value', [('hello', 1)]), None, id="c9"),
    pytest.param((), [], ('  Spaced   out  ', 10, ), ('value', [('out', 1), ('spaced', 1)]), None, id="c10"),
    pytest.param((), [], ('b a b a c', 5, ), ('value', [('a', 2), ('b', 2), ('c', 1)]), None, id="c11"),
    pytest.param((), [], ('top must be >= 0', None, ), ('value', [('be', 1), ('must', 1), ('top', 1)]), None, id="c12"),
    pytest.param((), [], ('top must be >= 0', 100, ), ('value', [('be', 1), ('must', 1), ('top', 1)]), None, id="c13"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param((), [], ('the cat and the hat and THE bat', -1, ), ValueError, 'top must be >= 0', id="c0"),
    pytest.param((), [], ('', -1, ), ValueError, 'top must be >= 0', id="c1"),
])
def test_word_frequencies_raises(ctor, setup, args, exc, message):
    with pytest.raises(exc, match=re.escape(message)):
        word_frequencies(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('', 5, '...', ), ('value', ''), None, id="c0"),
    pytest.param((), [], ('abcba', 100, '', ), ('value', 'abcba'), None, id="c1"),
    pytest.param((), [], ('...', 100, 'short', ), ('value', '...'), None, id="c2"),
    pytest.param((), [], ('xxxxxxxxxxxx', 10, 'abcdefghij', ), ('value', 'abcdefghij'), None, id="c3"),
    pytest.param((), [], ('exactly10!', 1, '', ), ('value', 'e'), None, id="c4"),
    pytest.param((), [], ('abcba', 5, '...', ), ('value', 'abcba'), None, id="c5"),
    pytest.param((), [], ('exactly10!', 5, '...', ), ('value', 'ex...'), None, id="c6"),
    pytest.param((), [], ('', 1, '~', ), ('value', ''), None, id="c7"),
    pytest.param((), [], ('xxxxxxxxxxxx', 5, '...', ), ('value', 'xx...'), None, id="c8"),
    pytest.param((), [], ('Hello, World!', 100, '...', ), ('value', 'Hello, World!'), None, id="c9"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param((), [], ('abcdefghij', 0, '...', ), ValueError, 'width is smaller than the suffix', id="c0"),
    pytest.param((), [], ('abcba', -1, '...', ), ValueError, 'width is smaller than the suffix', id="c1"),
    pytest.param((), [], ('...', 0, 'abcdefghij', ), ValueError, 'width is smaller than the suffix', id="c2"),
    pytest.param((), [], ('Été à Paris', -1, 'short', ), ValueError, 'width is smaller than the suffix', id="c3"),
    pytest.param((), [], ('', 1, 'short', ), ValueError, 'width is smaller than the suffix', id="c4"),
    pytest.param((), [], ('abcdefghij', -1, 'exactly10!', ), ValueError, 'width is smaller than the suffix', id="c5"),
])
def test_truncate_raises(ctor, setup, args, exc, message):
    with pytest.raises(exc, match=re.escape(message)):
        truncate(*args)
