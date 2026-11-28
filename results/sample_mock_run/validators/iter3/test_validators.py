"""Tests générés par le moteur heuristique « mock » (pas un LLM)."""
import re

import pytest

from validators import (
    is_valid_email,
    luhn_check,
    parse_duration,
    password_strength,
)


@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('john.doe@example.com', ), ('value', True), None, id="c0"),
    pytest.param((), [], ('x@y.org', ), ('value', True), None, id="c1"),
    pytest.param((), [], ('a@b', ), ('value', False), None, id="c2"),
    pytest.param((), [], ('a@b.c', ), ('value', False), None, id="c3"),
    pytest.param((), [], ('@', ), ('value', False), None, id="c4"),
    pytest.param((), [], ('bad', ), ('value', False), None, id="c5"),
])
def test_is_valid_email_values(ctor, setup, args, expected, state):
    obj = None
    result = is_valid_email(*args)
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
    pytest.param((), [], ('', ), ('value', 'weak'), None, id="c0"),
    pytest.param((), [], ('strong', ), ('value', 'weak'), None, id="c1"),
    pytest.param((), [], ('weak', ), ('value', 'weak'), None, id="c2"),
    pytest.param((), [], ("it's it's a dog's", ), ('value', 'medium'), None, id="c3"),
    pytest.param((), [], ('the cat and the hat and THE bat', ), ('value', 'strong'), None, id="c4"),
    pytest.param((), [], ('b a b a c', ), ('value', 'medium'), None, id="c5"),
    pytest.param((), [], ('medium', ), ('value', 'weak'), None, id="c6"),
    pytest.param((), [], ('ABCDEFGH', ), ('value', 'weak'), None, id="c7"),
    pytest.param((), [], ('Abcdefghijk1!', ), ('value', 'strong'), None, id="c8"),
    pytest.param((), [], ('Abcdefg1', ), ('value', 'medium'), None, id="c9"),
    pytest.param((), [], ('abc', ), ('value', 'weak'), None, id="c10"),
    pytest.param((), [], ('abcdefgh', ), ('value', 'weak'), None, id="c11"),
    pytest.param((), [], ('Abcdefg1!', ), ('value', 'strong'), None, id="c12"),
    pytest.param((), [], ('12345678', ), ('value', 'weak'), None, id="c13"),
])
def test_password_strength_values(ctor, setup, args, expected, state):
    obj = None
    result = password_strength(*args)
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
    pytest.param((), [], ('4539 5787 6362 1486', ), ('value', True), None, id="c0"),
    pytest.param((), [], ('18', ), ('value', True), None, id="c1"),
    pytest.param((), [], ('1234', ), ('value', False), None, id="c2"),
    pytest.param((), [], ('0', ), ('value', False), None, id="c3"),
    pytest.param((), [], ('12a4', ), ('value', False), None, id="c4"),
    pytest.param((), [], ('79927398713', ), ('value', True), None, id="c5"),
    pytest.param((), [], (' ', ), ('value', False), None, id="c6"),
    pytest.param((), [], ('', ), ('value', False), None, id="c7"),
    pytest.param((), [], ('59', ), ('value', True), None, id="c8"),
])
def test_luhn_check_values(ctor, setup, args, expected, state):
    obj = None
    result = luhn_check(*args)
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
    pytest.param((), [], ('1h30m', ), ('value', 5400), None, id="c0"),
    pytest.param((), [], ('1h', ), ('value', 3600), None, id="c1"),
    pytest.param((), [], ('1d2h3m4s', ), ('value', 93784), None, id="c2"),
    pytest.param((), [], ('2d', ), ('value', 172800), None, id="c3"),
    pytest.param((), [], (' 5m ', ), ('value', 300), None, id="c4"),
    pytest.param((), [], ('45s', ), ('value', 45), None, id="c5"),
])
def test_parse_duration_values(ctor, setup, args, expected, state):
    obj = None
    result = parse_duration(*args)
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
    pytest.param((), [], ('', ), ValueError, "invalid duration: ''", id="c0"),
    pytest.param((), [], ('a', ), ValueError, "invalid duration: 'a'", id="c1"),
    pytest.param((), [], ('bad', ), ValueError, "invalid duration: 'bad'", id="c2"),
    pytest.param((), [], ('3m 5s', ), ValueError, "invalid duration: '3m 5s'", id="c3"),
    pytest.param((), [], ('invalid duration: ', ), ValueError, "invalid duration: 'invalid duration: '", id="c4"),
    pytest.param((), [], ('Hello, World!', ), ValueError, "invalid duration: 'Hello, World!'", id="c5"),
])
def test_parse_duration_raises(ctor, setup, args, exc, message):
    with pytest.raises(exc, match=re.escape(message)):
        parse_duration(*args)
