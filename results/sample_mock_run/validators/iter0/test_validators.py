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
