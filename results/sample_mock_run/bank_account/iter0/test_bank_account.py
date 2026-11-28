"""Tests générés par le moteur heuristique « mock » (pas un LLM)."""
import re

import pytest

from bank_account import (
    BankAccount,
    InsufficientFundsError,
)


@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('alice', 0.0, 0.0, ), ('value', None), None, id="c0"),
    pytest.param((), [], ('alice', 2.5, 1.0, ), ('value', None), None, id="c1"),
    pytest.param((), [], ('bob', -1.0, 2.5, ), ('value', None), None, id="c2"),
])
def test_BankAccount_init_values(ctor, setup, args, expected, state):
    obj = BankAccount(*args)
    result = None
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
    pytest.param(('alice', 0.0, 0.0, ), [], (1.0, ), ('value', 1.0), None, id="c0"),
    pytest.param(('alice', 100.0, 0.0, ), [], (1.0, ), ('value', 101.0), None, id="c1"),
    pytest.param(('deposit', 2.5, 100.0, ), [], (10.0, ), ('value', 12.5), None, id="c2"),
])
def test_BankAccount_deposit_values(ctor, setup, args, expected, state):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.deposit(*args)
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
    pytest.param(('insufficient funds', 2.5, 100.0, ), [('transfer', (BankAccount('alice', 0.0, 0.0), 1.0, ))], (100.0, ), ('value', -98.5), None, id="c0"),
    pytest.param(('insufficient funds', 1.0, 1.0, ), [('apply_interest', (0.5, )), ('deposit', (50.0, ))], (50.0, ), ('value', 1.5), None, id="c1"),
    pytest.param(('alice', 10.0, 100.0, ), [('deposit', (10.0, )), ('deposit', (1.0, )), ('statement', (6, ))], (50.0, ), ('value', -29.0), None, id="c2"),
])
def test_BankAccount_withdraw_values(ctor, setup, args, expected, state):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.withdraw(*args)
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
    pytest.param(('alice', 0.0, 100.0, ), [('apply_interest', (0.5, ))], (BankAccount('alice', 0.0, 0.0), 50.0, ), ('value', None), None, id="c0"),
    pytest.param(('bob', 1.0, 100.0, ), [('withdraw', (1.0, )), ('statement', (100, ))], (BankAccount('alice', 0.0, 0.0), 10.0, ), ('value', None), None, id="c1"),
    pytest.param(('alice', 1.0, 100.0, ), [], (BankAccount('alice', 0.0, 0.0), 10.0, ), ('value', None), None, id="c2"),
])
def test_BankAccount_transfer_values(ctor, setup, args, expected, state):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.transfer(*args)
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
    pytest.param(('alice', 0.0, 0.0, ), [], (0.0, ), ('value', 0.0), None, id="c0"),
    pytest.param(('alice', 1.0, 2.0, ), [], (0.05, ), ('value', 0.05), None, id="c1"),
    pytest.param(('bob', 0.0, 0.0, ), [('deposit', (1000.0, )), ('statement', (1, )), ('deposit', (50.0, ))], (0.0, ), ('value', 0.0), None, id="c2"),
])
def test_BankAccount_apply_interest_values(ctor, setup, args, expected, state):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.apply_interest(*args)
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
    pytest.param(('alice', 0.0, 0.0, ), [], (5, ), ('value', []), None, id="c0"),
    pytest.param(('bob', 10.0, 0.0, ), [], (1, ), ('value', []), None, id="c1"),
    pytest.param(('last must be >= 1', 0.0, 1.0, ), [], (6, ), ('value', []), None, id="c2"),
])
def test_BankAccount_statement_values(ctor, setup, args, expected, state):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.statement(*args)
    kind, want = expected
    if kind == 'value':
        assert result == want
    elif kind == 'repr':
        assert repr(result) == want
    elif kind == 'type':
        assert type(result).__name__ == want
    if state is not None:
        assert repr(vars(obj)) == state
