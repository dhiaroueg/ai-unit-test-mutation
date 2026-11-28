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
    pytest.param((), [], ('---', 1, ), ('value', ''), None, id="c12"),
    pytest.param((), [], ('Hello World', 5, ), ('value', 'hello'), None, id="c13"),
    pytest.param((), [], ('a', 49, ), ('value', 'a'), None, id="c14"),
    pytest.param((), [], ('', 1, ), ('value', ''), None, id="c15"),
    pytest.param((), [], ('', 5, ), ('value', ''), None, id="c16"),
    pytest.param((), [], ('ascii', 51, ), ('value', 'ascii'), None, id="c17"),
    pytest.param((), [], ('  Été à Paris !! ', 2, ), ('value', 'et'), None, id="c18"),
    pytest.param((), [], ('NFKD', 5, ), ('value', 'nfkd'), None, id="c19"),
    pytest.param((), [], ('---', 49, ), ('value', ''), None, id="c20"),
    pytest.param((), [], ('  Été à Paris !! ', 50, ), ('value', 'ete-a-paris'), None, id="c21"),
    pytest.param((), [], ('-', 50, ), ('value', ''), None, id="c22"),
    pytest.param((), [], ('x' * 60, 100, ), ('value', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'), None, id="c23"),
    pytest.param((), [], ('Hello, World!', 10, ), ('value', 'hello-worl'), None, id="c24"),
    pytest.param((), [], ('NFKD', 10, ), ('value', 'nfkd'), None, id="c25"),
    pytest.param((), [], ('  Été à Paris !! ', 1, ), ('value', 'e'), None, id="c26"),
    pytest.param((), [], ('-', 49, ), ('value', ''), None, id="c27"),
    pytest.param((), [], ('Été à Paris', 49, ), ('value', 'ete-a-paris'), None, id="c28"),
    pytest.param((), [], ('x' * 60, 10, ), ('value', 'xxxxxxxxxx'), None, id="c29"),
    pytest.param((), [], ('---', 50, ), ('value', ''), None, id="c30"),
    pytest.param((), [], ('---', 10, ), ('value', ''), None, id="c31"),
    pytest.param((), [], ('Hello World', 100, ), ('value', 'hello-world'), None, id="c32"),
    pytest.param((), [], ('-', 2, ), ('value', ''), None, id="c33"),
    pytest.param((), [], ('', 50, ), ('value', ''), None, id="c34"),
    pytest.param((), [], ('Hello, World!', 50, ), ('value', 'hello-world'), None, id="c35"),
    pytest.param((), [], ('NFKD', 49, ), ('value', 'nfkd'), None, id="c36"),
    pytest.param((), [], ('Été à Paris', 5, ), ('value', 'ete-a'), None, id="c37"),
    pytest.param((), [], ('Hello, World!', 49, ), ('value', 'hello-world'), None, id="c38"),
    pytest.param((), [], ('Hello, World!', 100, ), ('value', 'hello-world'), None, id="c39"),
    pytest.param((), [], ('Hello World', 2, ), ('value', 'he'), None, id="c40"),
    pytest.param((), [], ('Été à Paris', 2, ), ('value', 'et'), None, id="c41"),
    pytest.param((), [], ('a--b__c', 51, ), ('value', 'a-b-c'), None, id="c42"),
    pytest.param((), [], ('Déjà vu', 100, ), ('value', 'deja-vu'), None, id="c43"),
    pytest.param((), [], ('ascii', 50, ), ('value', 'ascii'), None, id="c44"),
    pytest.param((), [], ('  Été à Paris !! ', 10, ), ('value', 'ete-a-pari'), None, id="c45"),
    pytest.param((), [], ('a', 2, ), ('value', 'a'), None, id="c46"),
    pytest.param((), [], ('ascii', 49, ), ('value', 'ascii'), None, id="c47"),
    pytest.param((), [], ('', 100, ), ('value', ''), None, id="c48"),
    pytest.param((), [], ('x' * 60, 49, ), ('value', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'), None, id="c49"),
    pytest.param((), [], ('ascii', 5, ), ('value', 'ascii'), None, id="c50"),
    pytest.param((), [], ('Hello, World!', 51, ), ('value', 'hello-world'), None, id="c51"),
    pytest.param((), [], ('a--b__c', 49, ), ('value', 'a-b-c'), None, id="c52"),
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
    pytest.param((), [], ('---', 0, ), ValueError, 'max_length must be >= 1', id="c4"),
    pytest.param((), [], ('x' * 60, -1, ), ValueError, 'max_length must be >= 1', id="c5"),
    pytest.param((), [], ('  Spaced   out  ', 0, ), ValueError, 'max_length must be >= 1', id="c6"),
    pytest.param((), [], ('Été à Paris', 0, ), ValueError, 'max_length must be >= 1', id="c7"),
    pytest.param((), [], ('a', 0, ), ValueError, 'max_length must be >= 1', id="c8"),
    pytest.param((), [], ('a--b__c', 0, ), ValueError, 'max_length must be >= 1', id="c9"),
    pytest.param((), [], ('a', -1, ), ValueError, 'max_length must be >= 1', id="c10"),
    pytest.param((), [], ('', -1, ), ValueError, 'max_length must be >= 1', id="c11"),
    pytest.param((), [], ('Hello World', 0, ), ValueError, 'max_length must be >= 1', id="c12"),
    pytest.param((), [], ('', 0, ), ValueError, 'max_length must be >= 1', id="c13"),
    pytest.param((), [], ('Hello World', -1, ), ValueError, 'max_length must be >= 1', id="c14"),
    pytest.param((), [], ('-', 0, ), ValueError, 'max_length must be >= 1', id="c15"),
    pytest.param((), [], ('-', -1, ), ValueError, 'max_length must be >= 1', id="c16"),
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
    pytest.param((), [], ('abc xyz', 26, ), ('value', 'abc xyz'), None, id="c16"),
    pytest.param((), [], ('Z', 26, ), ('value', 'Z'), None, id="c17"),
    pytest.param((), [], ('Été à Paris', 0, ), ('value', 'Été à Paris'), None, id="c18"),
    pytest.param((), [], ('abc xyz', 27, ), ('value', 'bcd yza'), None, id="c19"),
    pytest.param((), [], ('z', 2, ), ('value', 'b'), None, id="c20"),
    pytest.param((), [], ('Hello, World!', 100, ), ('value', 'Dahhk, Sknhz!'), None, id="c21"),
    pytest.param((), [], ('a', 1, ), ('value', 'b'), None, id="c22"),
    pytest.param((), [], ('  Spaced   out  ', 2, ), ('value', '  Urcegf   qwv  '), None, id="c23"),
    pytest.param((), [], ('ZzAa', 100, ), ('value', 'VvWw'), None, id="c24"),
    pytest.param((), [], ('xxxxxxxxxxxx', 25, ), ('value', 'wwwwwwwwwwww'), None, id="c25"),
    pytest.param((), [], ('Z', 1, ), ('value', 'A'), None, id="c26"),
    pytest.param((), [], ('xxxxxxxxxxxx', 0, ), ('value', 'xxxxxxxxxxxx'), None, id="c27"),
    pytest.param((), [], ('ZzAa', -1, ), ('value', 'YyZz'), None, id="c28"),
    pytest.param((), [], ('A', 100, ), ('value', 'W'), None, id="c29"),
    pytest.param((), [], ('abc xyz', 100, ), ('value', 'wxy tuv'), None, id="c30"),
    pytest.param((), [], ('z', 1, ), ('value', 'a'), None, id="c31"),
    pytest.param((), [], ('Hello World', 27, ), ('value', 'Ifmmp Xpsme'), None, id="c32"),
    pytest.param((), [], ('abcba', 10, ), ('value', 'klmlk'), None, id="c33"),
    pytest.param((), [], ('abc xyz', 5, ), ('value', 'fgh cde'), None, id="c34"),
    pytest.param((), [], ('Hello World', -1, ), ('value', 'Gdkkn Vnqkc'), None, id="c35"),
    pytest.param((), [], ('Hello, World!', 5, ), ('value', 'Mjqqt, Btwqi!'), None, id="c36"),
    pytest.param((), [], ('abcba', 2, ), ('value', 'cdedc'), None, id="c37"),
    pytest.param((), [], ('Z', 100, ), ('value', 'V'), None, id="c38"),
    pytest.param((), [], ('abc xyz', 1, ), ('value', 'bcd yza'), None, id="c39"),
    pytest.param((), [], ('Hello, World!', 10, ), ('value', 'Rovvy, Gybvn!'), None, id="c40"),
    pytest.param((), [], ('Hello World', 1, ), ('value', 'Ifmmp Xpsme'), None, id="c41"),
    pytest.param((), [], ('Hello World', 25, ), ('value', 'Gdkkn Vnqkc'), None, id="c42"),
    pytest.param((), [], ('ZzAa', 2, ), ('value', 'BbCc'), None, id="c43"),
    pytest.param((), [], ('z', 25, ), ('value', 'y'), None, id="c44"),
    pytest.param((), [], ('ZzAa', 0, ), ('value', 'ZzAa'), None, id="c45"),
    pytest.param((), [], ('Hello, World!', 26, ), ('value', 'Hello, World!'), None, id="c46"),
    pytest.param((), [], ('A', 27, ), ('value', 'B'), None, id="c47"),
    pytest.param((), [], ('xxxxxxxxxxxx', 1, ), ('value', 'yyyyyyyyyyyy'), None, id="c48"),
    pytest.param((), [], ('abcba', 26, ), ('value', 'abcba'), None, id="c49"),
    pytest.param((), [], ('xxxxxxxxxxxx', 10, ), ('value', 'hhhhhhhhhhhh'), None, id="c50"),
    pytest.param((), [], ('Été à Paris', 10, ), ('value', 'Édé à Zkbsc'), None, id="c51"),
    pytest.param((), [], ('abcba', 0, ), ('value', 'abcba'), None, id="c52"),
    pytest.param((), [], ('z', 0, ), ('value', 'z'), None, id="c53"),
    pytest.param((), [], ('abcba', 27, ), ('value', 'bcdcb'), None, id="c54"),
    pytest.param((), [], ('Z', -1, ), ('value', 'Y'), None, id="c55"),
    pytest.param((), [], ('abcba', -1, ), ('value', 'zabaz'), None, id="c56"),
    pytest.param((), [], ('a', 100, ), ('value', 'w'), None, id="c57"),
    pytest.param((), [], ('ZzAa', 26, ), ('value', 'ZzAa'), None, id="c58"),
    pytest.param((), [], ('Été à Paris', 100, ), ('value', 'Épé à Lwneo'), None, id="c59"),
    pytest.param((), [], ('A', -1, ), ('value', 'Z'), None, id="c60"),
    pytest.param((), [], ('  Spaced   out  ', 10, ), ('value', '  Czkmon   yed  '), None, id="c61"),
    pytest.param((), [], ('Hello, World!', 1, ), ('value', 'Ifmmp, Xpsme!'), None, id="c62"),
    pytest.param((), [], ('a', 10, ), ('value', 'k'), None, id="c63"),
    pytest.param((), [], ('xxxxxxxxxxxx', 5, ), ('value', 'cccccccccccc'), None, id="c64"),
    pytest.param((), [], ('A', 2, ), ('value', 'C'), None, id="c65"),
    pytest.param((), [], ('A', 5, ), ('value', 'F'), None, id="c66"),
    pytest.param((), [], ('a', 25, ), ('value', 'z'), None, id="c67"),
    pytest.param((), [], ('xxxxxxxxxxxx', 2, ), ('value', 'zzzzzzzzzzzz'), None, id="c68"),
    pytest.param((), [], ('z', 26, ), ('value', 'z'), None, id="c69"),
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
    pytest.param((), [], ('b a b a c', None, ), ('value', [('a', 2), ('b', 2), ('c', 1)]), None, id="c14"),
    pytest.param((), [], ('abcba', 0, ), ('value', []), None, id="c15"),
    pytest.param((), [], ('', 2, ), ('value', []), None, id="c16"),
    pytest.param((), [], ('the cat and the hat and THE bat', 100, ), ('value', [('the', 3), ('and', 2), ('bat', 1), ('cat', 1), ('hat', 1)]), None, id="c17"),
    pytest.param((), [], ('  Spaced   out  ', None, ), ('value', [('out', 1), ('spaced', 1)]), None, id="c18"),
    pytest.param((), [], ('Été à Paris', 10, ), ('value', [('paris', 1), ('t', 1)]), None, id="c19"),
    pytest.param((), [], ("it's it's a dog's", None, ), ('value', [("it's", 2), ('a', 1), ("dog's", 1)]), None, id="c20"),
    pytest.param((), [], ('abcba', 10, ), ('value', [('abcba', 1)]), None, id="c21"),
    pytest.param((), [], ('abcba', 1, ), ('value', [('abcba', 1)]), None, id="c22"),
    pytest.param((), [], ('  Spaced   out  ', 5, ), ('value', [('out', 1), ('spaced', 1)]), None, id="c23"),
    pytest.param((), [], ('  Spaced   out  ', 0, ), ('value', []), None, id="c24"),
    pytest.param((), [], ('  Spaced   out  ', 2, ), ('value', [('out', 1), ('spaced', 1)]), None, id="c25"),
    pytest.param((), [], ("[a-z']+", 1, ), ('value', [('a', 1)]), None, id="c26"),
    pytest.param((), [], ("it's it's a dog's", 5, ), ('value', [("it's", 2), ('a', 1), ("dog's", 1)]), None, id="c27"),
    pytest.param((), [], ('Hello, World!', 2, ), ('value', [('hello', 1), ('world', 1)]), None, id="c28"),
    pytest.param((), [], ('xxxxxxxxxxxx', 5, ), ('value', [('xxxxxxxxxxxx', 1)]), None, id="c29"),
    pytest.param((), [], ('abcba', 2, ), ('value', [('abcba', 1)]), None, id="c30"),
    pytest.param((), [], ("it's it's a dog's", 10, ), ('value', [("it's", 2), ('a', 1), ("dog's", 1)]), None, id="c31"),
    pytest.param((), [], ('xxxxxxxxxxxx', 2, ), ('value', [('xxxxxxxxxxxx', 1)]), None, id="c32"),
    pytest.param((), [], ('a', 0, ), ('value', []), None, id="c33"),
    pytest.param((), [], ('Hello, World!', 100, ), ('value', [('hello', 1), ('world', 1)]), None, id="c34"),
    pytest.param((), [], ('', 0, ), ('value', []), None, id="c35"),
    pytest.param((), [], ('Hello World', None, ), ('value', [('hello', 1), ('world', 1)]), None, id="c36"),
    pytest.param((), [], ('b a b a c', 1, ), ('value', [('a', 2)]), None, id="c37"),
    pytest.param((), [], ('  Spaced   out  ', 1, ), ('value', [('out', 1)]), None, id="c38"),
    pytest.param((), [], ('top must be >= 0', 5, ), ('value', [('be', 1), ('must', 1), ('top', 1)]), None, id="c39"),
    pytest.param((), [], ("[a-z']+", 100, ), ('value', [('a', 1), ("z'", 1)]), None, id="c40"),
    pytest.param((), [], ('a', 10, ), ('value', [('a', 1)]), None, id="c41"),
    pytest.param((), [], ("[a-z']+", 10, ), ('value', [('a', 1), ("z'", 1)]), None, id="c42"),
    pytest.param((), [], ('Hello, World!', 10, ), ('value', [('hello', 1), ('world', 1)]), None, id="c43"),
    pytest.param((), [], ('top must be >= 0', 0, ), ('value', []), None, id="c44"),
    pytest.param((), [], ('abcba', None, ), ('value', [('abcba', 1)]), None, id="c45"),
    pytest.param((), [], ('the cat and the hat and THE bat', 10, ), ('value', [('the', 3), ('and', 2), ('bat', 1), ('cat', 1), ('hat', 1)]), None, id="c46"),
    pytest.param((), [], ('top must be >= 0', 10, ), ('value', [('be', 1), ('must', 1), ('top', 1)]), None, id="c47"),
    pytest.param((), [], ("it's it's a dog's", 1, ), ('value', [("it's", 2)]), None, id="c48"),
    pytest.param((), [], ('Été à Paris', 1, ), ('value', [('paris', 1)]), None, id="c49"),
    pytest.param((), [], ('', 1, ), ('value', []), None, id="c50"),
    pytest.param((), [], ('a', 2, ), ('value', [('a', 1)]), None, id="c51"),
    pytest.param((), [], ('b a b a c', 10, ), ('value', [('a', 2), ('b', 2), ('c', 1)]), None, id="c52"),
    pytest.param((), [], ('Hello World', 2, ), ('value', [('hello', 1), ('world', 1)]), None, id="c53"),
    pytest.param((), [], ('', 5, ), ('value', []), None, id="c54"),
    pytest.param((), [], ('the cat and the hat and THE bat', 2, ), ('value', [('the', 3), ('and', 2)]), None, id="c55"),
    pytest.param((), [], ('Été à Paris', 5, ), ('value', [('paris', 1), ('t', 1)]), None, id="c56"),
    pytest.param((), [], ('the cat and the hat and THE bat', 5, ), ('value', [('the', 3), ('and', 2), ('bat', 1), ('cat', 1), ('hat', 1)]), None, id="c57"),
    pytest.param((), [], ("[a-z']+", 2, ), ('value', [('a', 1), ("z'", 1)]), None, id="c58"),
    pytest.param((), [], ('the cat and the hat and THE bat', 1, ), ('value', [('the', 3)]), None, id="c59"),
    pytest.param((), [], ('Été à Paris', 100, ), ('value', [('paris', 1), ('t', 1)]), None, id="c60"),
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
    pytest.param((), [], ('a', -1, ), ValueError, 'top must be >= 0', id="c2"),
    pytest.param((), [], ('abcba', -1, ), ValueError, 'top must be >= 0', id="c3"),
    pytest.param((), [], ('xxxxxxxxxxxx', -1, ), ValueError, 'top must be >= 0', id="c4"),
    pytest.param((), [], ('  Spaced   out  ', -1, ), ValueError, 'top must be >= 0', id="c5"),
    pytest.param((), [], ("[a-z']+", -1, ), ValueError, 'top must be >= 0', id="c6"),
    pytest.param((), [], ('b a b a c', -1, ), ValueError, 'top must be >= 0', id="c7"),
    pytest.param((), [], ("it's it's a dog's", -1, ), ValueError, 'top must be >= 0', id="c8"),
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
    pytest.param((), [], ('  Spaced   out  ', 10, 'short', ), ('value', '  Spashort'), None, id="c10"),
    pytest.param((), [], ('Hello, World!', 5, '~', ), ('value', 'Hell~'), None, id="c11"),
    pytest.param((), [], ('a', 10, '...', ), ('value', 'a'), None, id="c12"),
    pytest.param((), [], ('Été à Paris', 100, 'abcdefghij', ), ('value', 'Été à Paris'), None, id="c13"),
    pytest.param((), [], ('...', 10, 'abcdefghij', ), ('value', '...'), None, id="c14"),
    pytest.param((), [], ('  Spaced   out  ', 2, '', ), ('value', '  '), None, id="c15"),
    pytest.param((), [], ('abcdefghij', 2, '~', ), ('value', 'a~'), None, id="c16"),
    pytest.param((), [], ('Été à Paris', 2, '..', ), ('value', '..'), None, id="c17"),
    pytest.param((), [], ('  Spaced   out  ', 10, '..', ), ('value', '  Spaced..'), None, id="c18"),
    pytest.param((), [], ('xxxxxxxxxxxx', 5, 'short', ), ('value', 'short'), None, id="c19"),
    pytest.param((), [], ('abcdefghij', 5, 'short', ), ('value', 'short'), None, id="c20"),
    pytest.param((), [], ('Hello World', 10, '~', ), ('value', 'Hello Wor~'), None, id="c21"),
    pytest.param((), [], ('exactly10!', 0, '', ), ('value', ''), None, id="c22"),
    pytest.param((), [], ('  Spaced   out  ', 100, '...', ), ('value', '  Spaced   out  '), None, id="c23"),
    pytest.param((), [], ('Hello, World!', 5, '...', ), ('value', 'He...'), None, id="c24"),
    pytest.param((), [], ('a', 100, '', ), ('value', 'a'), None, id="c25"),
    pytest.param((), [], ('exactly10!', 5, '..', ), ('value', 'exa..'), None, id="c26"),
    pytest.param((), [], ('short', 2, '~', ), ('value', 's~'), None, id="c27"),
    pytest.param((), [], ('abcba', 2, '', ), ('value', 'ab'), None, id="c28"),
    pytest.param((), [], ('Hello, World!', 0, '', ), ('value', ''), None, id="c29"),
    pytest.param((), [], ('', 100, 'abcdefghij', ), ('value', ''), None, id="c30"),
    pytest.param((), [], ('short', 100, 'abcdefghij', ), ('value', 'short'), None, id="c31"),
    pytest.param((), [], ('exactly10!', 100, 'abcdefghij', ), ('value', 'exactly10!'), None, id="c32"),
    pytest.param((), [], ('xxxxxxxxxxxx', 5, '', ), ('value', 'xxxxx'), None, id="c33"),
    pytest.param((), [], ('', 1, '', ), ('value', ''), None, id="c34"),
    pytest.param((), [], ('abcba', 10, '..', ), ('value', 'abcba'), None, id="c35"),
    pytest.param((), [], ('xxxxxxxxxxxx', 10, '', ), ('value', 'xxxxxxxxxx'), None, id="c36"),
    pytest.param((), [], ('  Spaced   out  ', 2, '..', ), ('value', '..'), None, id="c37"),
    pytest.param((), [], ('short', 100, '..', ), ('value', 'short'), None, id="c38"),
    pytest.param((), [], ('Été à Paris', 100, '...', ), ('value', 'Été à Paris'), None, id="c39"),
    pytest.param((), [], ('  Spaced   out  ', 5, '~', ), ('value', '  Sp~'), None, id="c40"),
    pytest.param((), [], ('Été à Paris', 100, 'exactly10!', ), ('value', 'Été à Paris'), None, id="c41"),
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
    pytest.param((), [], ('exactly10!', -1, 'short', ), ValueError, 'width is smaller than the suffix', id="c6"),
    pytest.param((), [], ('abcdefghij', 1, '..', ), ValueError, 'width is smaller than the suffix', id="c7"),
    pytest.param((), [], ('Hello World', 0, '...', ), ValueError, 'width is smaller than the suffix', id="c8"),
    pytest.param((), [], ('...', -1, 'short', ), ValueError, 'width is smaller than the suffix', id="c9"),
    pytest.param((), [], ('exactly10!', 0, 'exactly10!', ), ValueError, 'width is smaller than the suffix', id="c10"),
    pytest.param((), [], ('xxxxxxxxxxxx', 1, 'abcdefghij', ), ValueError, 'width is smaller than the suffix', id="c11"),
    pytest.param((), [], ('Été à Paris', -1, '...', ), ValueError, 'width is smaller than the suffix', id="c12"),
    pytest.param((), [], ('xxxxxxxxxxxx', 1, '...', ), ValueError, 'width is smaller than the suffix', id="c13"),
    pytest.param((), [], ('Hello, World!', -1, 'exactly10!', ), ValueError, 'width is smaller than the suffix', id="c14"),
    pytest.param((), [], ('', 2, '...', ), ValueError, 'width is smaller than the suffix', id="c15"),
    pytest.param((), [], ('abcba', 0, '..', ), ValueError, 'width is smaller than the suffix', id="c16"),
    pytest.param((), [], ('short', 0, 'abcdefghij', ), ValueError, 'width is smaller than the suffix', id="c17"),
    pytest.param((), [], ('...', 1, '...', ), ValueError, 'width is smaller than the suffix', id="c18"),
    pytest.param((), [], ('Hello, World!', -1, '..', ), ValueError, 'width is smaller than the suffix', id="c19"),
    pytest.param((), [], ('Hello, World!', 2, '...', ), ValueError, 'width is smaller than the suffix', id="c20"),
    pytest.param((), [], ('Hello, World!', 1, '..', ), ValueError, 'width is smaller than the suffix', id="c21"),
    pytest.param((), [], ('', -1, 'exactly10!', ), ValueError, 'width is smaller than the suffix', id="c22"),
    pytest.param((), [], ('...', 1, 'abcdefghij', ), ValueError, 'width is smaller than the suffix', id="c23"),
    pytest.param((), [], ('a', -1, 'exactly10!', ), ValueError, 'width is smaller than the suffix', id="c24"),
    pytest.param((), [], ('abcba', 1, 'exactly10!', ), ValueError, 'width is smaller than the suffix', id="c25"),
    pytest.param((), [], ('  Spaced   out  ', -1, 'short', ), ValueError, 'width is smaller than the suffix', id="c26"),
    pytest.param((), [], ('abcdefghij', 1, 'abcdefghij', ), ValueError, 'width is smaller than the suffix', id="c27"),
])
def test_truncate_raises(ctor, setup, args, exc, message):
    with pytest.raises(exc, match=re.escape(message)):
        truncate(*args)
