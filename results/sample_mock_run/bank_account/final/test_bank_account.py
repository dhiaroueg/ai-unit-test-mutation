"""Tests générés par le moteur heuristique « mock » (pas un LLM)."""
import re

import pytest

from bank_account import (
    BankAccount,
    InsufficientFundsError,
)


@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('alice', 0.0, 0.0, ), ('value', None), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': []}", id="c0"),
    pytest.param((), [], ('alice', 2.5, 1.0, ), ('value', None), "{'owner': 'alice', 'balance': 2.5, 'overdraft_limit': 1.0, 'history': []}", id="c1"),
    pytest.param((), [], ('bob', -1.0, 2.5, ), ('value', None), "{'owner': 'bob', 'balance': -1.0, 'overdraft_limit': 2.5, 'history': []}", id="c2"),
    pytest.param((), [], ('owner is required', 1.0, 2.5, ), ('value', None), "{'owner': 'owner is required', 'balance': 1.0, 'overdraft_limit': 2.5, 'history': []}", id="c3"),
    pytest.param((), [], ('owner is required', 0.0, 0.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': []}", id="c4"),
    pytest.param((), [], ('bob', 1.0, 10.0, ), ('value', None), "{'owner': 'bob', 'balance': 1.0, 'overdraft_limit': 10.0, 'history': []}", id="c5"),
    pytest.param((), [], ('bob', 100.0, 2.5, ), ('value', None), "{'owner': 'bob', 'balance': 100.0, 'overdraft_limit': 2.5, 'history': []}", id="c6"),
    pytest.param((), [], ('owner is required', 2.5, 0.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 2.5, 'overdraft_limit': 0.0, 'history': []}", id="c7"),
    pytest.param((), [], ('alice', 100.0, 100.0, ), ('value', None), "{'owner': 'alice', 'balance': 100.0, 'overdraft_limit': 100.0, 'history': []}", id="c8"),
    pytest.param((), [], ('owner is required', 100.0, 2.5, ), ('value', None), "{'owner': 'owner is required', 'balance': 100.0, 'overdraft_limit': 2.5, 'history': []}", id="c9"),
    pytest.param((), [], ('bob', -1.0, 10.0, ), ('value', None), "{'owner': 'bob', 'balance': -1.0, 'overdraft_limit': 10.0, 'history': []}", id="c10"),
    pytest.param((), [], ('alice', 100.0, 2.5, ), ('value', None), "{'owner': 'alice', 'balance': 100.0, 'overdraft_limit': 2.5, 'history': []}", id="c11"),
    pytest.param((), [], ('alice', -1.0, 0.0, ), ('value', None), "{'owner': 'alice', 'balance': -1.0, 'overdraft_limit': 0.0, 'history': []}", id="c12"),
    pytest.param((), [], ('alice', -1.0, 1.0, ), ('value', None), "{'owner': 'alice', 'balance': -1.0, 'overdraft_limit': 1.0, 'history': []}", id="c13"),
    pytest.param((), [], ('alice', 10.0, 2.5, ), ('value', None), "{'owner': 'alice', 'balance': 10.0, 'overdraft_limit': 2.5, 'history': []}", id="c14"),
    pytest.param((), [], ('alice', 10.0, 100.0, ), ('value', None), "{'owner': 'alice', 'balance': 10.0, 'overdraft_limit': 100.0, 'history': []}", id="c15"),
    pytest.param((), [], ('bob', 10.0, 100.0, ), ('value', None), "{'owner': 'bob', 'balance': 10.0, 'overdraft_limit': 100.0, 'history': []}", id="c16"),
    pytest.param((), [], ('alice', -1.0, 10.0, ), ('value', None), "{'owner': 'alice', 'balance': -1.0, 'overdraft_limit': 10.0, 'history': []}", id="c17"),
    pytest.param((), [], ('bob', 1.0, 2.5, ), ('value', None), "{'owner': 'bob', 'balance': 1.0, 'overdraft_limit': 2.5, 'history': []}", id="c18"),
    pytest.param((), [], ('bob', 10.0, 2.5, ), ('value', None), "{'owner': 'bob', 'balance': 10.0, 'overdraft_limit': 2.5, 'history': []}", id="c19"),
    pytest.param((), [], ('bob', 2.5, 100.0, ), ('value', None), "{'owner': 'bob', 'balance': 2.5, 'overdraft_limit': 100.0, 'history': []}", id="c20"),
    pytest.param((), [], ('alice', 10.0, 10.0, ), ('value', None), "{'owner': 'alice', 'balance': 10.0, 'overdraft_limit': 10.0, 'history': []}", id="c21"),
    pytest.param((), [], ('bob', 0.0, 10.0, ), ('value', None), "{'owner': 'bob', 'balance': 0.0, 'overdraft_limit': 10.0, 'history': []}", id="c22"),
    pytest.param((), [], ('owner is required', 10.0, 0.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 10.0, 'overdraft_limit': 0.0, 'history': []}", id="c23"),
    pytest.param((), [], ('alice', -1.0, 100.0, ), ('value', None), "{'owner': 'alice', 'balance': -1.0, 'overdraft_limit': 100.0, 'history': []}", id="c24"),
    pytest.param((), [], ('bob', 100.0, 1.0, ), ('value', None), "{'owner': 'bob', 'balance': 100.0, 'overdraft_limit': 1.0, 'history': []}", id="c25"),
    pytest.param((), [], ('bob', 10.0, 1.0, ), ('value', None), "{'owner': 'bob', 'balance': 10.0, 'overdraft_limit': 1.0, 'history': []}", id="c26"),
    pytest.param((), [], ('bob', 10.0, 0.0, ), ('value', None), "{'owner': 'bob', 'balance': 10.0, 'overdraft_limit': 0.0, 'history': []}", id="c27"),
    pytest.param((), [], ('owner is required', 1.0, 0.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 1.0, 'overdraft_limit': 0.0, 'history': []}", id="c28"),
    pytest.param((), [], ('owner is required', 100.0, 0.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 100.0, 'overdraft_limit': 0.0, 'history': []}", id="c29"),
    pytest.param((), [], ('alice', 10.0, 1.0, ), ('value', None), "{'owner': 'alice', 'balance': 10.0, 'overdraft_limit': 1.0, 'history': []}", id="c30"),
    pytest.param((), [], ('bob', 1.0, 1.0, ), ('value', None), "{'owner': 'bob', 'balance': 1.0, 'overdraft_limit': 1.0, 'history': []}", id="c31"),
    pytest.param((), [], ('owner is required', 2.5, 10.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 2.5, 'overdraft_limit': 10.0, 'history': []}", id="c32"),
    pytest.param((), [], ('owner is required', 10.0, 100.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 10.0, 'overdraft_limit': 100.0, 'history': []}", id="c33"),
    pytest.param((), [], ('bob', -1.0, 100.0, ), ('value', None), "{'owner': 'bob', 'balance': -1.0, 'overdraft_limit': 100.0, 'history': []}", id="c34"),
    pytest.param((), [], ('bob', 1.0, 0.0, ), ('value', None), "{'owner': 'bob', 'balance': 1.0, 'overdraft_limit': 0.0, 'history': []}", id="c35"),
    pytest.param((), [], ('owner is required', -1.0, 2.5, ), ('value', None), "{'owner': 'owner is required', 'balance': -1.0, 'overdraft_limit': 2.5, 'history': []}", id="c36"),
    pytest.param((), [], ('owner is required', 0.0, 100.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 0.0, 'overdraft_limit': 100.0, 'history': []}", id="c37"),
    pytest.param((), [], ('owner is required', 10.0, 10.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 10.0, 'overdraft_limit': 10.0, 'history': []}", id="c38"),
    pytest.param((), [], ('bob', 2.5, 2.5, ), ('value', None), "{'owner': 'bob', 'balance': 2.5, 'overdraft_limit': 2.5, 'history': []}", id="c39"),
    pytest.param((), [], ('alice', 2.5, 0.0, ), ('value', None), "{'owner': 'alice', 'balance': 2.5, 'overdraft_limit': 0.0, 'history': []}", id="c40"),
    pytest.param((), [], ('bob', 100.0, 100.0, ), ('value', None), "{'owner': 'bob', 'balance': 100.0, 'overdraft_limit': 100.0, 'history': []}", id="c41"),
    pytest.param((), [], ('owner is required', -1.0, 100.0, ), ('value', None), "{'owner': 'owner is required', 'balance': -1.0, 'overdraft_limit': 100.0, 'history': []}", id="c42"),
    pytest.param((), [], ('alice', -1.0, 2.5, ), ('value', None), "{'owner': 'alice', 'balance': -1.0, 'overdraft_limit': 2.5, 'history': []}", id="c43"),
    pytest.param((), [], ('owner is required', 2.5, 1.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 2.5, 'overdraft_limit': 1.0, 'history': []}", id="c44"),
    pytest.param((), [], ('owner is required', 1.0, 1.0, ), ('value', None), "{'owner': 'owner is required', 'balance': 1.0, 'overdraft_limit': 1.0, 'history': []}", id="c45"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param((), [], ('', 0.0, 2.5, ), ValueError, 'owner is required', id="c0"),
    pytest.param((), [], ('owner is required', 10.0, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c1"),
    pytest.param((), [], ('bob', 1.0, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c2"),
    pytest.param((), [], ('alice', 2.5, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c3"),
    pytest.param((), [], ('', -1.0, 2.5, ), ValueError, 'owner is required', id="c4"),
    pytest.param((), [], ('', 1.0, 1.0, ), ValueError, 'owner is required', id="c5"),
    pytest.param((), [], ('', -1.0, 1.0, ), ValueError, 'owner is required', id="c6"),
    pytest.param((), [], ('', 10.0, 100.0, ), ValueError, 'owner is required', id="c7"),
    pytest.param((), [], ('alice', 0.0, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c8"),
    pytest.param((), [], ('', 10.0, 0.0, ), ValueError, 'owner is required', id="c9"),
    pytest.param((), [], ('', 100.0, -1.0, ), ValueError, 'owner is required', id="c10"),
    pytest.param((), [], ('alice', -1.0, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c11"),
    pytest.param((), [], ('', -1.0, 10.0, ), ValueError, 'owner is required', id="c12"),
    pytest.param((), [], ('', 10.0, 2.5, ), ValueError, 'owner is required', id="c13"),
    pytest.param((), [], ('bob', 100.0, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c14"),
    pytest.param((), [], ('', 0.0, 1.0, ), ValueError, 'owner is required', id="c15"),
    pytest.param((), [], ('', 2.5, 1.0, ), ValueError, 'owner is required', id="c16"),
    pytest.param((), [], ('', 0.0, 0.0, ), ValueError, 'owner is required', id="c17"),
    pytest.param((), [], ('alice', 100.0, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c18"),
    pytest.param((), [], ('', 100.0, 100.0, ), ValueError, 'owner is required', id="c19"),
    pytest.param((), [], ('owner is required', 2.5, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c20"),
    pytest.param((), [], ('', -1.0, 0.0, ), ValueError, 'owner is required', id="c21"),
    pytest.param((), [], ('', 0.0, 100.0, ), ValueError, 'owner is required', id="c22"),
    pytest.param((), [], ('bob', -1.0, -1.0, ), ValueError, 'overdraft_limit must be >= 0', id="c23"),
])
def test_BankAccount_init_raises(ctor, setup, args, exc, message):
    with pytest.raises(exc, match=re.escape(message)):
        BankAccount(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param(('alice', 0.0, 0.0, ), [], (1.0, ), ('value', 1.0), "{'owner': 'alice', 'balance': 1.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1.0)]}", id="c0"),
    pytest.param(('alice', 100.0, 0.0, ), [], (1.0, ), ('value', 101.0), "{'owner': 'alice', 'balance': 101.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1.0)]}", id="c1"),
    pytest.param(('deposit', 2.5, 100.0, ), [], (10.0, ), ('value', 12.5), "{'owner': 'deposit', 'balance': 12.5, 'overdraft_limit': 100.0, 'history': [('deposit', 10.0)]}", id="c2"),
    pytest.param(('deposit', 2.5, 10.0, ), [], (100.0, ), ('value', 102.5), "{'owner': 'deposit', 'balance': 102.5, 'overdraft_limit': 10.0, 'history': [('deposit', 100.0)]}", id="c3"),
    pytest.param(('bob', 10.0, 10.0, ), [], (50.0, ), ('value', 60.0), "{'owner': 'bob', 'balance': 60.0, 'overdraft_limit': 10.0, 'history': [('deposit', 50.0)]}", id="c4"),
    pytest.param(('alice', 0.0, 1.0, ), [], (50.0, ), ('value', 50.0), "{'owner': 'alice', 'balance': 50.0, 'overdraft_limit': 1.0, 'history': [('deposit', 50.0)]}", id="c5"),
    pytest.param(('deposit', 1.0, 100.0, ), [('transfer', (BankAccount('alice', 0.0, 0.0), 100.0, ))], (1.0, ), ('value', -98.0), "{'owner': 'deposit', 'balance': -98.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 100.0), ('deposit', 1.0)]}", id="c6"),
    pytest.param(('deposit', 10.0, 10.0, ), [], (1.0, ), ('value', 11.0), "{'owner': 'deposit', 'balance': 11.0, 'overdraft_limit': 10.0, 'history': [('deposit', 1.0)]}", id="c7"),
    pytest.param(('alice', 10.0, 10.0, ), [], (10.0, ), ('value', 20.0), "{'owner': 'alice', 'balance': 20.0, 'overdraft_limit': 10.0, 'history': [('deposit', 10.0)]}", id="c8"),
    pytest.param(('alice', -1.0, 2.5, ), [('statement', (5, )), ('statement', (6, )), ('statement', (5, ))], (10.0, ), ('value', 9.0), "{'owner': 'alice', 'balance': 9.0, 'overdraft_limit': 2.5, 'history': [('deposit', 10.0)]}", id="c9"),
    pytest.param(('deposit', -1.0, 2.5, ), [('statement', (10, ))], (2.5, ), ('value', 1.5), "{'owner': 'deposit', 'balance': 1.5, 'overdraft_limit': 2.5, 'history': [('deposit', 2.5)]}", id="c10"),
    pytest.param(('bob', 0.0, 100.0, ), [], (1.0, ), ('value', 1.0), "{'owner': 'bob', 'balance': 1.0, 'overdraft_limit': 100.0, 'history': [('deposit', 1.0)]}", id="c11"),
    pytest.param(('bob', -1.0, 1.0, ), [], (1.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': 0.0, 'overdraft_limit': 1.0, 'history': [('deposit', 1.0)]}", id="c12"),
    pytest.param(('bob', 1.0, 2.5, ), [], (1.0, ), ('value', 2.0), "{'owner': 'bob', 'balance': 2.0, 'overdraft_limit': 2.5, 'history': [('deposit', 1.0)]}", id="c13"),
    pytest.param(('deposit', 0.0, 0.0, ), [], (2.5, ), ('value', 2.5), "{'owner': 'deposit', 'balance': 2.5, 'overdraft_limit': 0.0, 'history': [('deposit', 2.5)]}", id="c14"),
    pytest.param(('bob', -1.0, 100.0, ), [], (2.5, ), ('value', 1.5), "{'owner': 'bob', 'balance': 1.5, 'overdraft_limit': 100.0, 'history': [('deposit', 2.5)]}", id="c15"),
    pytest.param(('alice', 100.0, 0.0, ), [('withdraw', (50.0, ))], (100.0, ), ('value', 150.0), "{'owner': 'alice', 'balance': 150.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 50.0), ('deposit', 100.0)]}", id="c16"),
    pytest.param(('bob', 100.0, 0.0, ), [('transfer', (BankAccount('bob', 2.5, 2.5), 100.0, )), ('statement', (5, )), ('statement', (4, ))], (100.0, ), ('value', 100.0), "{'owner': 'bob', 'balance': 100.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 100.0), ('deposit', 100.0)]}", id="c17"),
    pytest.param(('deposit', -1.0, 2.5, ), [], (2.5, ), ('value', 1.5), "{'owner': 'deposit', 'balance': 1.5, 'overdraft_limit': 2.5, 'history': [('deposit', 2.5)]}", id="c18"),
    pytest.param(('alice', 1.0, 2.5, ), [], (50.0, ), ('value', 51.0), "{'owner': 'alice', 'balance': 51.0, 'overdraft_limit': 2.5, 'history': [('deposit', 50.0)]}", id="c19"),
    pytest.param(('alice', 1.0, 100.0, ), [('apply_interest', (0.0, ))], (2.5, ), ('value', 3.5), "{'owner': 'alice', 'balance': 3.5, 'overdraft_limit': 100.0, 'history': [('interest', 0.0), ('deposit', 2.5)]}", id="c20"),
    pytest.param(('deposit', 2.5, 0.0, ), [], (2.5, ), ('value', 5.0), "{'owner': 'deposit', 'balance': 5.0, 'overdraft_limit': 0.0, 'history': [('deposit', 2.5)]}", id="c21"),
    pytest.param(('deposit', 100.0, 2.5, ), [], (100.0, ), ('value', 200.0), "{'owner': 'deposit', 'balance': 200.0, 'overdraft_limit': 2.5, 'history': [('deposit', 100.0)]}", id="c22"),
    pytest.param(('bob', 0.0, 10.0, ), [], (2.5, ), ('value', 2.5), "{'owner': 'bob', 'balance': 2.5, 'overdraft_limit': 10.0, 'history': [('deposit', 2.5)]}", id="c23"),
    pytest.param(('bob', 1.0, 100.0, ), [], (1000.0, ), ('value', 1001.0), "{'owner': 'bob', 'balance': 1001.0, 'overdraft_limit': 100.0, 'history': [('deposit', 1000.0)]}", id="c24"),
    pytest.param(('deposit', 2.5, 2.5, ), [], (50.0, ), ('value', 52.5), "{'owner': 'deposit', 'balance': 52.5, 'overdraft_limit': 2.5, 'history': [('deposit', 50.0)]}", id="c25"),
    pytest.param(('bob', 100.0, 0.0, ), [], (1.0, ), ('value', 101.0), "{'owner': 'bob', 'balance': 101.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1.0)]}", id="c26"),
    pytest.param(('bob', 100.0, 1.0, ), [('statement', (4, )), ('transfer', (BankAccount('bob', 2.5, 2.5), 1.0, ))], (100.0, ), ('value', 199.0), "{'owner': 'bob', 'balance': 199.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 1.0), ('deposit', 100.0)]}", id="c27"),
    pytest.param(('deposit', 2.5, 1.0, ), [], (1.0, ), ('value', 3.5), "{'owner': 'deposit', 'balance': 3.5, 'overdraft_limit': 1.0, 'history': [('deposit', 1.0)]}", id="c28"),
    pytest.param(('alice', 10.0, 2.5, ), [('apply_interest', (0.5, ))], (50.0, ), ('value', 65.0), "{'owner': 'alice', 'balance': 65.0, 'overdraft_limit': 2.5, 'history': [('interest', 5.0), ('deposit', 50.0)]}", id="c29"),
    pytest.param(('bob', -1.0, 100.0, ), [], (10.0, ), ('value', 9.0), "{'owner': 'bob', 'balance': 9.0, 'overdraft_limit': 100.0, 'history': [('deposit', 10.0)]}", id="c30"),
    pytest.param(('bob', 100.0, 1.0, ), [], (100.0, ), ('value', 200.0), "{'owner': 'bob', 'balance': 200.0, 'overdraft_limit': 1.0, 'history': [('deposit', 100.0)]}", id="c31"),
    pytest.param(('deposit', 0.0, 2.5, ), [('statement', (1, ))], (100.0, ), ('value', 100.0), "{'owner': 'deposit', 'balance': 100.0, 'overdraft_limit': 2.5, 'history': [('deposit', 100.0)]}", id="c32"),
    pytest.param(('bob', -1.0, 100.0, ), [('statement', (5, ))], (1.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': 0.0, 'overdraft_limit': 100.0, 'history': [('deposit', 1.0)]}", id="c33"),
    pytest.param(('deposit', 100.0, 100.0, ), [('statement', (100, ))], (2.5, ), ('value', 102.5), "{'owner': 'deposit', 'balance': 102.5, 'overdraft_limit': 100.0, 'history': [('deposit', 2.5)]}", id="c34"),
    pytest.param(('alice', 0.0, 100.0, ), [('withdraw', (50.0, ))], (2.5, ), ('value', -47.5), "{'owner': 'alice', 'balance': -47.5, 'overdraft_limit': 100.0, 'history': [('withdraw', 50.0), ('deposit', 2.5)]}", id="c35"),
    pytest.param(('bob', 10.0, 1.0, ), [], (1.0, ), ('value', 11.0), "{'owner': 'bob', 'balance': 11.0, 'overdraft_limit': 1.0, 'history': [('deposit', 1.0)]}", id="c36"),
    pytest.param(('bob', 0.0, 0.0, ), [], (1000.0, ), ('value', 1000.0), "{'owner': 'bob', 'balance': 1000.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1000.0)]}", id="c37"),
    pytest.param(('deposit', 100.0, 100.0, ), [], (2.5, ), ('value', 102.5), "{'owner': 'deposit', 'balance': 102.5, 'overdraft_limit': 100.0, 'history': [('deposit', 2.5)]}", id="c38"),
    pytest.param(('bob', 100.0, 0.0, ), [], (1000.0, ), ('value', 1100.0), "{'owner': 'bob', 'balance': 1100.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1000.0)]}", id="c39"),
    pytest.param(('bob', 2.5, 2.5, ), [], (10.0, ), ('value', 12.5), "{'owner': 'bob', 'balance': 12.5, 'overdraft_limit': 2.5, 'history': [('deposit', 10.0)]}", id="c40"),
    pytest.param(('bob', 2.5, 10.0, ), [('statement', (100, ))], (1.0, ), ('value', 3.5), "{'owner': 'bob', 'balance': 3.5, 'overdraft_limit': 10.0, 'history': [('deposit', 1.0)]}", id="c41"),
    pytest.param(('alice', -1.0, 100.0, ), [], (100.0, ), ('value', 99.0), "{'owner': 'alice', 'balance': 99.0, 'overdraft_limit': 100.0, 'history': [('deposit', 100.0)]}", id="c42"),
    pytest.param(('deposit', 0.0, 100.0, ), [('statement', (5, ))], (10.0, ), ('value', 10.0), "{'owner': 'deposit', 'balance': 10.0, 'overdraft_limit': 100.0, 'history': [('deposit', 10.0)]}", id="c43"),
    pytest.param(('bob', -1.0, 0.0, ), [], (2.5, ), ('value', 1.5), "{'owner': 'bob', 'balance': 1.5, 'overdraft_limit': 0.0, 'history': [('deposit', 2.5)]}", id="c44"),
    pytest.param(('deposit', -1.0, 100.0, ), [], (2.5, ), ('value', 1.5), "{'owner': 'deposit', 'balance': 1.5, 'overdraft_limit': 100.0, 'history': [('deposit', 2.5)]}", id="c45"),
    pytest.param(('alice', 0.0, 2.5, ), [], (1000.0, ), ('value', 1000.0), "{'owner': 'alice', 'balance': 1000.0, 'overdraft_limit': 2.5, 'history': [('deposit', 1000.0)]}", id="c46"),
    pytest.param(('alice', 10.0, 100.0, ), [], (1.0, ), ('value', 11.0), "{'owner': 'alice', 'balance': 11.0, 'overdraft_limit': 100.0, 'history': [('deposit', 1.0)]}", id="c47"),
    pytest.param(('alice', -1.0, 10.0, ), [], (10.0, ), ('value', 9.0), "{'owner': 'alice', 'balance': 9.0, 'overdraft_limit': 10.0, 'history': [('deposit', 10.0)]}", id="c48"),
    pytest.param(('alice', 10.0, 100.0, ), [], (2.5, ), ('value', 12.5), "{'owner': 'alice', 'balance': 12.5, 'overdraft_limit': 100.0, 'history': [('deposit', 2.5)]}", id="c49"),
    pytest.param(('deposit', 2.5, 0.0, ), [], (10.0, ), ('value', 12.5), "{'owner': 'deposit', 'balance': 12.5, 'overdraft_limit': 0.0, 'history': [('deposit', 10.0)]}", id="c50"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param(('deposit', 10.0, 10.0, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c0"),
    pytest.param(('bob', 10.0, 1.0, ), [], (0.0, ), ValueError, 'amount must be positive', id="c1"),
    pytest.param(('alice', 1.0, 0.0, ), [], (0.0, ), ValueError, 'amount must be positive', id="c2"),
    pytest.param(('alice', 2.5, 1.0, ), [], (0.0, ), ValueError, 'amount must be positive', id="c3"),
    pytest.param(('bob', 2.5, 0.0, ), [], (0.0, ), ValueError, 'amount must be positive', id="c4"),
    pytest.param(('bob', -1.0, 10.0, ), [], (0.0, ), ValueError, 'amount must be positive', id="c5"),
    pytest.param(('deposit', 100.0, 100.0, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c6"),
    pytest.param(('deposit', 2.5, 100.0, ), [('statement', (100, ))], (-1.0, ), ValueError, 'amount must be positive', id="c7"),
    pytest.param(('bob', 10.0, 100.0, ), [('apply_interest', (0.5, )), ('statement', (100, ))], (0.0, ), ValueError, 'amount must be positive', id="c8"),
    pytest.param(('bob', 1.0, 10.0, ), [('statement', (100, ))], (-1.0, ), ValueError, 'amount must be positive', id="c9"),
    pytest.param(('deposit', -1.0, 2.5, ), [], (0.0, ), ValueError, 'amount must be positive', id="c10"),
    pytest.param(('deposit', 100.0, 0.0, ), [('statement', (100, ))], (-5.0, ), ValueError, 'amount must be positive', id="c11"),
    pytest.param(('alice', -1.0, 100.0, ), [], (0.0, ), ValueError, 'amount must be positive', id="c12"),
    pytest.param(('alice', -1.0, 10.0, ), [('statement', (10, )), ('statement', (1, ))], (0.0, ), ValueError, 'amount must be positive', id="c13"),
    pytest.param(('deposit', 100.0, 2.5, ), [('transfer', (BankAccount('bob', 2.5, 2.5), 10.0, )), ('statement', (6, )), ('transfer', (BankAccount('alice', 0.0, 0.0), 10.0, ))], (-5.0, ), ValueError, 'amount must be positive', id="c14"),
    pytest.param(('bob', 100.0, 100.0, ), [], (0.0, ), ValueError, 'amount must be positive', id="c15"),
    pytest.param(('bob', 1.0, 2.5, ), [], (-5.0, ), ValueError, 'amount must be positive', id="c16"),
    pytest.param(('deposit', 1.0, 1.0, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c17"),
    pytest.param(('alice', -1.0, 10.0, ), [], (0.0, ), ValueError, 'amount must be positive', id="c18"),
])
def test_BankAccount_deposit_raises(ctor, setup, args, exc, message):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    with pytest.raises(exc, match=re.escape(message)):
        obj.deposit(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param(('insufficient funds', 2.5, 100.0, ), [('transfer', (BankAccount('alice', 0.0, 0.0), 1.0, ))], (100.0, ), ('value', -98.5), "{'owner': 'insufficient funds', 'balance': -98.5, 'overdraft_limit': 100.0, 'history': [('withdraw', 1.0), ('withdraw', 100.0)]}", id="c0"),
    pytest.param(('insufficient funds', 1.0, 1.0, ), [('apply_interest', (0.5, )), ('deposit', (50.0, ))], (50.0, ), ('value', 1.5), "{'owner': 'insufficient funds', 'balance': 1.5, 'overdraft_limit': 1.0, 'history': [('interest', 0.5), ('deposit', 50.0), ('withdraw', 50.0)]}", id="c1"),
    pytest.param(('alice', 10.0, 100.0, ), [('deposit', (10.0, )), ('deposit', (1.0, )), ('statement', (6, ))], (50.0, ), ('value', -29.0), "{'owner': 'alice', 'balance': -29.0, 'overdraft_limit': 100.0, 'history': [('deposit', 10.0), ('deposit', 1.0), ('withdraw', 50.0)]}", id="c2"),
    pytest.param(('bob', -1.0, 2.5, ), [('statement', (10, ))], (1.0, ), ('value', -2.0), "{'owner': 'bob', 'balance': -2.0, 'overdraft_limit': 2.5, 'history': [('withdraw', 1.0)]}", id="c3"),
    pytest.param(('withdraw', 10.0, 2.5, ), [('deposit', (1000.0, ))], (100.0, ), ('value', 910.0), "{'owner': 'withdraw', 'balance': 910.0, 'overdraft_limit': 2.5, 'history': [('deposit', 1000.0), ('withdraw', 100.0)]}", id="c4"),
    pytest.param(('withdraw', 1.0, 2.5, ), [], (1.0, ), ('value', 0.0), "{'owner': 'withdraw', 'balance': 0.0, 'overdraft_limit': 2.5, 'history': [('withdraw', 1.0)]}", id="c5"),
    pytest.param(('bob', 10.0, 2.5, ), [], (2.5, ), ('value', 7.5), "{'owner': 'bob', 'balance': 7.5, 'overdraft_limit': 2.5, 'history': [('withdraw', 2.5)]}", id="c6"),
    pytest.param(('insufficient funds', 100.0, 1.0, ), [('statement', (1, ))], (50.0, ), ('value', 50.0), "{'owner': 'insufficient funds', 'balance': 50.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 50.0)]}", id="c7"),
    pytest.param(('insufficient funds', 10.0, 0.0, ), [], (10.0, ), ('value', 0.0), "{'owner': 'insufficient funds', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 10.0)]}", id="c8"),
    pytest.param(('bob', 1.0, 10.0, ), [], (1.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': 0.0, 'overdraft_limit': 10.0, 'history': [('withdraw', 1.0)]}", id="c9"),
    pytest.param(('alice', 100.0, 1.0, ), [], (2.5, ), ('value', 97.5), "{'owner': 'alice', 'balance': 97.5, 'overdraft_limit': 1.0, 'history': [('withdraw', 2.5)]}", id="c10"),
    pytest.param(('insufficient funds', 2.5, 100.0, ), [], (1.0, ), ('value', 1.5), "{'owner': 'insufficient funds', 'balance': 1.5, 'overdraft_limit': 100.0, 'history': [('withdraw', 1.0)]}", id="c11"),
    pytest.param(('withdraw', 2.5, 100.0, ), [('deposit', (1000.0, )), ('apply_interest', (0.5, ))], (50.0, ), ('value', 1453.75), "{'owner': 'withdraw', 'balance': 1453.75, 'overdraft_limit': 100.0, 'history': [('deposit', 1000.0), ('interest', 501.25), ('withdraw', 50.0)]}", id="c12"),
    pytest.param(('alice', 0.0, 100.0, ), [], (10.0, ), ('value', -10.0), "{'owner': 'alice', 'balance': -10.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 10.0)]}", id="c13"),
    pytest.param(('withdraw', 10.0, 100.0, ), [('apply_interest', (1.0, ))], (100.0, ), ('value', -80.0), "{'owner': 'withdraw', 'balance': -80.0, 'overdraft_limit': 100.0, 'history': [('interest', 10.0), ('withdraw', 100.0)]}", id="c14"),
    pytest.param(('alice', 0.0, 10.0, ), [], (10.0, ), ('value', -10.0), "{'owner': 'alice', 'balance': -10.0, 'overdraft_limit': 10.0, 'history': [('withdraw', 10.0)]}", id="c15"),
    pytest.param(('withdraw', 100.0, 2.5, ), [], (1.0, ), ('value', 99.0), "{'owner': 'withdraw', 'balance': 99.0, 'overdraft_limit': 2.5, 'history': [('withdraw', 1.0)]}", id="c16"),
    pytest.param(('alice', -1.0, 2.5, ), [], (1.0, ), ('value', -2.0), "{'owner': 'alice', 'balance': -2.0, 'overdraft_limit': 2.5, 'history': [('withdraw', 1.0)]}", id="c17"),
    pytest.param(('insufficient funds', 100.0, 10.0, ), [('deposit', (50.0, )), ('transfer', (BankAccount('alice', 0.0, 0.0), 100.0, ))], (2.5, ), ('value', 47.5), "{'owner': 'insufficient funds', 'balance': 47.5, 'overdraft_limit': 10.0, 'history': [('deposit', 50.0), ('withdraw', 100.0), ('withdraw', 2.5)]}", id="c18"),
    pytest.param(('bob', 100.0, 0.0, ), [('apply_interest', (1.0, )), ('statement', (4, ))], (100.0, ), ('value', 100.0), "{'owner': 'bob', 'balance': 100.0, 'overdraft_limit': 0.0, 'history': [('interest', 100.0), ('withdraw', 100.0)]}", id="c19"),
    pytest.param(('withdraw', -1.0, 2.5, ), [], (1.0, ), ('value', -2.0), "{'owner': 'withdraw', 'balance': -2.0, 'overdraft_limit': 2.5, 'history': [('withdraw', 1.0)]}", id="c20"),
    pytest.param(('bob', 2.5, 10.0, ), [('transfer', (BankAccount('alice', 0.0, 0.0), 10.0, ))], (1.0, ), ('value', -8.5), "{'owner': 'bob', 'balance': -8.5, 'overdraft_limit': 10.0, 'history': [('withdraw', 10.0), ('withdraw', 1.0)]}", id="c21"),
    pytest.param(('bob', 100.0, 0.0, ), [], (50.0, ), ('value', 50.0), "{'owner': 'bob', 'balance': 50.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 50.0)]}", id="c22"),
    pytest.param(('bob', 0.0, 100.0, ), [], (100.0, ), ('value', -100.0), "{'owner': 'bob', 'balance': -100.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 100.0)]}", id="c23"),
    pytest.param(('withdraw', 10.0, 1.0, ), [], (10.0, ), ('value', 0.0), "{'owner': 'withdraw', 'balance': 0.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 10.0)]}", id="c24"),
    pytest.param(('bob', 10.0, 10.0, ), [('statement', (6, )), ('statement', (6, ))], (1.0, ), ('value', 9.0), "{'owner': 'bob', 'balance': 9.0, 'overdraft_limit': 10.0, 'history': [('withdraw', 1.0)]}", id="c25"),
    pytest.param(('insufficient funds', 10.0, 10.0, ), [('apply_interest', (1.0, )), ('statement', (100, ))], (1.0, ), ('value', 19.0), "{'owner': 'insufficient funds', 'balance': 19.0, 'overdraft_limit': 10.0, 'history': [('interest', 10.0), ('withdraw', 1.0)]}", id="c26"),
    pytest.param(('withdraw', 10.0, 0.0, ), [], (10.0, ), ('value', 0.0), "{'owner': 'withdraw', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 10.0)]}", id="c27"),
    pytest.param(('alice', 100.0, 10.0, ), [('deposit', (10.0, )), ('statement', (2, ))], (10.0, ), ('value', 100.0), "{'owner': 'alice', 'balance': 100.0, 'overdraft_limit': 10.0, 'history': [('deposit', 10.0), ('withdraw', 10.0)]}", id="c28"),
    pytest.param(('bob', 100.0, 0.0, ), [], (1.0, ), ('value', 99.0), "{'owner': 'bob', 'balance': 99.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 1.0)]}", id="c29"),
    pytest.param(('insufficient funds', 2.5, 10.0, ), [], (2.5, ), ('value', 0.0), "{'owner': 'insufficient funds', 'balance': 0.0, 'overdraft_limit': 10.0, 'history': [('withdraw', 2.5)]}", id="c30"),
    pytest.param(('bob', 0.0, 100.0, ), [], (1.0, ), ('value', -1.0), "{'owner': 'bob', 'balance': -1.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 1.0)]}", id="c31"),
    pytest.param(('withdraw', 10.0, 2.5, ), [('statement', (6, )), ('deposit', (1000.0, )), ('deposit', (1.0, ))], (50.0, ), ('value', 961.0), "{'owner': 'withdraw', 'balance': 961.0, 'overdraft_limit': 2.5, 'history': [('deposit', 1000.0), ('deposit', 1.0), ('withdraw', 50.0)]}", id="c32"),
    pytest.param(('insufficient funds', 10.0, 100.0, ), [], (50.0, ), ('value', -40.0), "{'owner': 'insufficient funds', 'balance': -40.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 50.0)]}", id="c33"),
    pytest.param(('insufficient funds', 1.0, 0.0, ), [('deposit', (1.0, )), ('statement', (4, ))], (1.0, ), ('value', 1.0), "{'owner': 'insufficient funds', 'balance': 1.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1.0), ('withdraw', 1.0)]}", id="c34"),
    pytest.param(('alice', 100.0, 0.0, ), [('statement', (100, ))], (2.5, ), ('value', 97.5), "{'owner': 'alice', 'balance': 97.5, 'overdraft_limit': 0.0, 'history': [('withdraw', 2.5)]}", id="c35"),
    pytest.param(('withdraw', 0.0, 10.0, ), [], (2.5, ), ('value', -2.5), "{'owner': 'withdraw', 'balance': -2.5, 'overdraft_limit': 10.0, 'history': [('withdraw', 2.5)]}", id="c36"),
    pytest.param(('withdraw', 2.5, 1.0, ), [], (2.5, ), ('value', 0.0), "{'owner': 'withdraw', 'balance': 0.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 2.5)]}", id="c37"),
    pytest.param(('withdraw', 10.0, 100.0, ), [], (50.0, ), ('value', -40.0), "{'owner': 'withdraw', 'balance': -40.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 50.0)]}", id="c38"),
    pytest.param(('withdraw', 100.0, 100.0, ), [('deposit', (10.0, ))], (100.0, ), ('value', 10.0), "{'owner': 'withdraw', 'balance': 10.0, 'overdraft_limit': 100.0, 'history': [('deposit', 10.0), ('withdraw', 100.0)]}", id="c39"),
    pytest.param(('withdraw', 100.0, 10.0, ), [('apply_interest', (0.0, )), ('deposit', (10.0, ))], (50.0, ), ('value', 60.0), "{'owner': 'withdraw', 'balance': 60.0, 'overdraft_limit': 10.0, 'history': [('interest', 0.0), ('deposit', 10.0), ('withdraw', 50.0)]}", id="c40"),
    pytest.param(('insufficient funds', 1.0, 0.0, ), [], (1.0, ), ('value', 0.0), "{'owner': 'insufficient funds', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 1.0)]}", id="c41"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param(('alice', 0.0, 0.0, ), [], (1.0, ), InsufficientFundsError, 'insufficient funds', id="c0"),
    pytest.param(('insufficient funds', 2.5, 100.0, ), [('statement', (1, ))], (0.0, ), ValueError, 'amount must be positive', id="c1"),
    pytest.param(('insufficient funds', 0.0, 0.0, ), [('deposit', (50.0, ))], (100.0, ), InsufficientFundsError, 'insufficient funds', id="c2"),
    pytest.param(('insufficient funds', 10.0, 1.0, ), [], (50.0, ), InsufficientFundsError, 'insufficient funds', id="c3"),
    pytest.param(('insufficient funds', 2.5, 10.0, ), [], (1000.0, ), InsufficientFundsError, 'insufficient funds', id="c4"),
    pytest.param(('alice', 100.0, 1.0, ), [('apply_interest', (0.5, )), ('apply_interest', (0.5, )), ('transfer', (BankAccount('bob', 2.5, 2.5), 100.0, ))], (-1.0, ), ValueError, 'amount must be positive', id="c5"),
    pytest.param(('insufficient funds', 0.0, 2.5, ), [('transfer', (BankAccount('bob', 2.5, 2.5), 2.5, ))], (-5.0, ), ValueError, 'amount must be positive', id="c6"),
    pytest.param(('insufficient funds', 2.5, 1.0, ), [], (1000.0, ), InsufficientFundsError, 'insufficient funds', id="c7"),
    pytest.param(('insufficient funds', 100.0, 1.0, ), [], (1000.0, ), InsufficientFundsError, 'insufficient funds', id="c8"),
    pytest.param(('withdraw', 10.0, 10.0, ), [], (1000.0, ), InsufficientFundsError, 'insufficient funds', id="c9"),
    pytest.param(('insufficient funds', -1.0, 100.0, ), [], (1000.0, ), InsufficientFundsError, 'insufficient funds', id="c10"),
    pytest.param(('withdraw', 100.0, 0.0, ), [], (1000.0, ), InsufficientFundsError, 'insufficient funds', id="c11"),
    pytest.param(('withdraw', 2.5, 2.5, ), [('deposit', (100.0, )), ('statement', (4, )), ('apply_interest', (0.0, ))], (1000.0, ), InsufficientFundsError, 'insufficient funds', id="c12"),
    pytest.param(('bob', 0.0, 1.0, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c13"),
    pytest.param(('alice', 10.0, 10.0, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c14"),
    pytest.param(('withdraw', 0.0, 0.0, ), [], (10.0, ), InsufficientFundsError, 'insufficient funds', id="c15"),
    pytest.param(('bob', 2.5, 2.5, ), [('transfer', (BankAccount('alice', 0.0, 0.0), 1.0, ))], (50.0, ), InsufficientFundsError, 'insufficient funds', id="c16"),
    pytest.param(('alice', 10.0, 2.5, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c17"),
    pytest.param(('bob', 2.5, 100.0, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c18"),
    pytest.param(('insufficient funds', 10.0, 10.0, ), [], (100.0, ), InsufficientFundsError, 'insufficient funds', id="c19"),
    pytest.param(('insufficient funds', 2.5, 2.5, ), [], (50.0, ), InsufficientFundsError, 'insufficient funds', id="c20"),
    pytest.param(('alice', 2.5, 2.5, ), [], (-5.0, ), ValueError, 'amount must be positive', id="c21"),
    pytest.param(('withdraw', 1.0, 2.5, ), [('apply_interest', (0.05, )), ('deposit', (2.5, ))], (-5.0, ), ValueError, 'amount must be positive', id="c22"),
    pytest.param(('insufficient funds', 0.0, 1.0, ), [], (2.5, ), InsufficientFundsError, 'insufficient funds', id="c23"),
    pytest.param(('withdraw', 10.0, 0.0, ), [('statement', (4, ))], (-5.0, ), ValueError, 'amount must be positive', id="c24"),
    pytest.param(('insufficient funds', -1.0, 10.0, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c25"),
    pytest.param(('alice', 1.0, 100.0, ), [], (-1.0, ), ValueError, 'amount must be positive', id="c26"),
    pytest.param(('insufficient funds', 10.0, 2.5, ), [], (50.0, ), InsufficientFundsError, 'insufficient funds', id="c27"),
])
def test_BankAccount_withdraw_raises(ctor, setup, args, exc, message):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    with pytest.raises(exc, match=re.escape(message)):
        obj.withdraw(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param(('alice', 0.0, 100.0, ), [('apply_interest', (0.5, ))], (BankAccount('alice', 0.0, 0.0), 50.0, ), ('value', None), "{'owner': 'alice', 'balance': -50.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 50.0)]}", id="c0"),
    pytest.param(('bob', 1.0, 100.0, ), [('withdraw', (1.0, )), ('statement', (100, ))], (BankAccount('alice', 0.0, 0.0), 10.0, ), ('value', None), "{'owner': 'bob', 'balance': -10.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 1.0), ('withdraw', 10.0)]}", id="c1"),
    pytest.param(('alice', 1.0, 100.0, ), [], (BankAccount('alice', 0.0, 0.0), 10.0, ), ('value', None), "{'owner': 'alice', 'balance': -9.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 10.0)]}", id="c2"),
    pytest.param(('alice', 10.0, 2.5, ), [], (BankAccount('bob', 2.5, 2.5), 2.5, ), ('value', None), "{'owner': 'alice', 'balance': 7.5, 'overdraft_limit': 2.5, 'history': [('withdraw', 2.5)]}", id="c3"),
    pytest.param(('bob', 100.0, 1.0, ), [], (BankAccount('bob', 2.5, 2.5), 2.5, ), ('value', None), "{'owner': 'bob', 'balance': 97.5, 'overdraft_limit': 1.0, 'history': [('withdraw', 2.5)]}", id="c4"),
    pytest.param(('BankAccount', 0.0, 100.0, ), [('deposit', (1000.0, ))], (BankAccount('bob', 2.5, 2.5), 10.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': 990.0, 'overdraft_limit': 100.0, 'history': [('deposit', 1000.0), ('withdraw', 10.0)]}", id="c5"),
    pytest.param(('BankAccount', 0.0, 1.0, ), [('deposit', (2.5, ))], (BankAccount('bob', 2.5, 2.5), 2.5, ), ('value', None), "{'owner': 'BankAccount', 'balance': 0.0, 'overdraft_limit': 1.0, 'history': [('deposit', 2.5), ('withdraw', 2.5)]}", id="c6"),
    pytest.param(('bob', 0.0, 100.0, ), [], (BankAccount('bob', 2.5, 2.5), 10.0, ), ('value', None), "{'owner': 'bob', 'balance': -10.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 10.0)]}", id="c7"),
    pytest.param(('BankAccount', 100.0, 1.0, ), [], (BankAccount('alice', 0.0, 0.0), 100.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': 0.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 100.0)]}", id="c8"),
    pytest.param(('alice', -1.0, 100.0, ), [], (BankAccount('bob', 2.5, 2.5), 1.0, ), ('value', None), "{'owner': 'alice', 'balance': -2.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 1.0)]}", id="c9"),
    pytest.param(('BankAccount', 100.0, 0.0, ), [('apply_interest', (0.0, ))], (BankAccount('alice', 0.0, 0.0), 100.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': [('interest', 0.0), ('withdraw', 100.0)]}", id="c10"),
    pytest.param(('bob', 0.0, 100.0, ), [], (BankAccount('alice', 0.0, 0.0), 2.5, ), ('value', None), "{'owner': 'bob', 'balance': -2.5, 'overdraft_limit': 100.0, 'history': [('withdraw', 2.5)]}", id="c11"),
    pytest.param(('bob', 1.0, 100.0, ), [('deposit', (10.0, )), ('apply_interest', (1.0, ))], (BankAccount('bob', 2.5, 2.5), 2.5, ), ('value', None), "{'owner': 'bob', 'balance': 19.5, 'overdraft_limit': 100.0, 'history': [('deposit', 10.0), ('interest', 11.0), ('withdraw', 2.5)]}", id="c12"),
    pytest.param(('bob', -1.0, 10.0, ), [('withdraw', (2.5, ))], (BankAccount('alice', 0.0, 0.0), 1.0, ), ('value', None), "{'owner': 'bob', 'balance': -4.5, 'overdraft_limit': 10.0, 'history': [('withdraw', 2.5), ('withdraw', 1.0)]}", id="c13"),
    pytest.param(('alice', 1.0, 1.0, ), [], (BankAccount('alice', 0.0, 0.0), 1.0, ), ('value', None), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 1.0)]}", id="c14"),
    pytest.param(('bob', 100.0, 10.0, ), [('withdraw', (1.0, )), ('deposit', (100.0, )), ('withdraw', (50.0, ))], (BankAccount('alice', 0.0, 0.0), 50.0, ), ('value', None), "{'owner': 'bob', 'balance': 99.0, 'overdraft_limit': 10.0, 'history': [('withdraw', 1.0), ('deposit', 100.0), ('withdraw', 50.0), ('withdraw', 50.0)]}", id="c15"),
    pytest.param(('bob', 1.0, 2.5, ), [], (BankAccount('alice', 0.0, 0.0), 2.5, ), ('value', None), "{'owner': 'bob', 'balance': -1.5, 'overdraft_limit': 2.5, 'history': [('withdraw', 2.5)]}", id="c16"),
    pytest.param(('bob', 100.0, 100.0, ), [], (BankAccount('alice', 0.0, 0.0), 100.0, ), ('value', None), "{'owner': 'bob', 'balance': 0.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 100.0)]}", id="c17"),
    pytest.param(('alice', 0.0, 2.5, ), [], (BankAccount('alice', 0.0, 0.0), 2.5, ), ('value', None), "{'owner': 'alice', 'balance': -2.5, 'overdraft_limit': 2.5, 'history': [('withdraw', 2.5)]}", id="c18"),
    pytest.param(('BankAccount', 10.0, 10.0, ), [], (BankAccount('alice', 0.0, 0.0), 10.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': 0.0, 'overdraft_limit': 10.0, 'history': [('withdraw', 10.0)]}", id="c19"),
    pytest.param(('alice', -1.0, 10.0, ), [], (BankAccount('bob', 2.5, 2.5), 2.5, ), ('value', None), "{'owner': 'alice', 'balance': -3.5, 'overdraft_limit': 10.0, 'history': [('withdraw', 2.5)]}", id="c20"),
    pytest.param(('BankAccount', -1.0, 100.0, ), [], (BankAccount('bob', 2.5, 2.5), 1.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': -2.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 1.0)]}", id="c21"),
    pytest.param(('BankAccount', -1.0, 10.0, ), [], (BankAccount('alice', 0.0, 0.0), 1.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': -2.0, 'overdraft_limit': 10.0, 'history': [('withdraw', 1.0)]}", id="c22"),
    pytest.param(('alice', 10.0, 0.0, ), [], (BankAccount('bob', 2.5, 2.5), 10.0, ), ('value', None), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 10.0)]}", id="c23"),
    pytest.param(('bob', 100.0, 1.0, ), [('statement', (4, )), ('withdraw', (1.0, ))], (BankAccount('bob', 2.5, 2.5), 10.0, ), ('value', None), "{'owner': 'bob', 'balance': 89.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 1.0), ('withdraw', 10.0)]}", id="c24"),
    pytest.param(('alice', 2.5, 0.0, ), [('deposit', (1000.0, ))], (BankAccount('bob', 2.5, 2.5), 1.0, ), ('value', None), "{'owner': 'alice', 'balance': 1001.5, 'overdraft_limit': 0.0, 'history': [('deposit', 1000.0), ('withdraw', 1.0)]}", id="c25"),
    pytest.param(('alice', 100.0, 1.0, ), [('statement', (4, )), ('deposit', (1000.0, ))], (BankAccount('alice', 0.0, 0.0), 10.0, ), ('value', None), "{'owner': 'alice', 'balance': 1090.0, 'overdraft_limit': 1.0, 'history': [('deposit', 1000.0), ('withdraw', 10.0)]}", id="c26"),
    pytest.param(('alice', 100.0, 100.0, ), [('statement', (1, )), ('deposit', (2.5, ))], (BankAccount('bob', 2.5, 2.5), 2.5, ), ('value', None), "{'owner': 'alice', 'balance': 100.0, 'overdraft_limit': 100.0, 'history': [('deposit', 2.5), ('withdraw', 2.5)]}", id="c27"),
    pytest.param(('bob', 1.0, 1.0, ), [('deposit', (100.0, ))], (BankAccount('alice', 0.0, 0.0), 10.0, ), ('value', None), "{'owner': 'bob', 'balance': 91.0, 'overdraft_limit': 1.0, 'history': [('deposit', 100.0), ('withdraw', 10.0)]}", id="c28"),
    pytest.param(('alice', 100.0, 0.0, ), [], (BankAccount('bob', 2.5, 2.5), 10.0, ), ('value', None), "{'owner': 'alice', 'balance': 90.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 10.0)]}", id="c29"),
    pytest.param(('alice', 2.5, 10.0, ), [('deposit', (10.0, ))], (BankAccount('bob', 2.5, 2.5), 10.0, ), ('value', None), "{'owner': 'alice', 'balance': 2.5, 'overdraft_limit': 10.0, 'history': [('deposit', 10.0), ('withdraw', 10.0)]}", id="c30"),
    pytest.param(('BankAccount', 0.0, 2.5, ), [('deposit', (1000.0, )), ('withdraw', (50.0, )), ('statement', (2, ))], (BankAccount('alice', 0.0, 0.0), 2.5, ), ('value', None), "{'owner': 'BankAccount', 'balance': 947.5, 'overdraft_limit': 2.5, 'history': [('deposit', 1000.0), ('withdraw', 50.0), ('withdraw', 2.5)]}", id="c31"),
    pytest.param(('alice', 1.0, 100.0, ), [('deposit', (1000.0, )), ('statement', (2, )), ('deposit', (1.0, ))], (BankAccount('bob', 2.5, 2.5), 10.0, ), ('value', None), "{'owner': 'alice', 'balance': 992.0, 'overdraft_limit': 100.0, 'history': [('deposit', 1000.0), ('deposit', 1.0), ('withdraw', 10.0)]}", id="c32"),
    pytest.param(('bob', 10.0, 2.5, ), [('deposit', (1.0, )), ('deposit', (1000.0, ))], (BankAccount('bob', 2.5, 2.5), 100.0, ), ('value', None), "{'owner': 'bob', 'balance': 911.0, 'overdraft_limit': 2.5, 'history': [('deposit', 1.0), ('deposit', 1000.0), ('withdraw', 100.0)]}", id="c33"),
    pytest.param(('BankAccount', 10.0, 0.0, ), [], (BankAccount('alice', 0.0, 0.0), 1.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': 9.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 1.0)]}", id="c34"),
    pytest.param(('alice', 100.0, 10.0, ), [('apply_interest', (0.0, ))], (BankAccount('alice', 0.0, 0.0), 100.0, ), ('value', None), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 10.0, 'history': [('interest', 0.0), ('withdraw', 100.0)]}", id="c35"),
    pytest.param(('bob', 10.0, 0.0, ), [('statement', (4, ))], (BankAccount('bob', 2.5, 2.5), 1.0, ), ('value', None), "{'owner': 'bob', 'balance': 9.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 1.0)]}", id="c36"),
    pytest.param(('bob', 0.0, 1.0, ), [], (BankAccount('alice', 0.0, 0.0), 1.0, ), ('value', None), "{'owner': 'bob', 'balance': -1.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 1.0)]}", id="c37"),
    pytest.param(('BankAccount', 0.0, 100.0, ), [('deposit', (50.0, )), ('statement', (2, ))], (BankAccount('bob', 2.5, 2.5), 1.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': 49.0, 'overdraft_limit': 100.0, 'history': [('deposit', 50.0), ('withdraw', 1.0)]}", id="c38"),
    pytest.param(('BankAccount', 10.0, 2.5, ), [], (BankAccount('alice', 0.0, 0.0), 2.5, ), ('value', None), "{'owner': 'BankAccount', 'balance': 7.5, 'overdraft_limit': 2.5, 'history': [('withdraw', 2.5)]}", id="c39"),
    pytest.param(('alice', 1.0, 0.0, ), [], (BankAccount('alice', 0.0, 0.0), 1.0, ), ('value', None), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': [('withdraw', 1.0)]}", id="c40"),
    pytest.param(('BankAccount', 100.0, 1.0, ), [('statement', (5, )), ('deposit', (100.0, ))], (BankAccount('alice', 0.0, 0.0), 100.0, ), ('value', None), "{'owner': 'BankAccount', 'balance': 100.0, 'overdraft_limit': 1.0, 'history': [('deposit', 100.0), ('withdraw', 100.0)]}", id="c41"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param(('alice', 0.0, 0.0, ), [], (BankAccount('alice', 0.0, 0.0), 1.0, ), InsufficientFundsError, 'insufficient funds', id="c0"),
    pytest.param(('BankAccount', 2.5, 2.5, ), [], (BankAccount('bob', 2.5, 2.5), 10.0, ), InsufficientFundsError, 'insufficient funds', id="c1"),
    pytest.param(('alice', 0.0, 1.0, ), [], (BankAccount('bob', 2.5, 2.5), 10.0, ), InsufficientFundsError, 'insufficient funds', id="c2"),
    pytest.param(('alice', 2.5, 100.0, ), [], (BankAccount('alice', 0.0, 0.0), -1.0, ), ValueError, 'amount must be positive', id="c3"),
    pytest.param(('BankAccount', 10.0, 100.0, ), [], (BankAccount('bob', 2.5, 2.5), 1000.0, ), InsufficientFundsError, 'insufficient funds', id="c4"),
    pytest.param(('bob', 10.0, 1.0, ), [], (BankAccount('bob', 2.5, 2.5), 1000.0, ), InsufficientFundsError, 'insufficient funds', id="c5"),
    pytest.param(('bob', 1.0, 10.0, ), [('apply_interest', (1.0, ))], (BankAccount('bob', 2.5, 2.5), -5.0, ), ValueError, 'amount must be positive', id="c6"),
    pytest.param(('alice', 1.0, 100.0, ), [], (BankAccount('bob', 2.5, 2.5), 1000.0, ), InsufficientFundsError, 'insufficient funds', id="c7"),
    pytest.param(('alice', 10.0, 1.0, ), [], (BankAccount('bob', 2.5, 2.5), -5.0, ), ValueError, 'amount must be positive', id="c8"),
    pytest.param(('alice', 1.0, 1.0, ), [], (BankAccount('bob', 2.5, 2.5), 100.0, ), InsufficientFundsError, 'insufficient funds', id="c9"),
    pytest.param(('alice', 10.0, 0.0, ), [], (BankAccount('bob', 2.5, 2.5), 50.0, ), InsufficientFundsError, 'insufficient funds', id="c10"),
    pytest.param(('alice', 100.0, 0.0, ), [], (BankAccount('alice', 0.0, 0.0), -1.0, ), ValueError, 'amount must be positive', id="c11"),
    pytest.param(('bob', 0.0, 1.0, ), [], (BankAccount('bob', 2.5, 2.5), 100.0, ), InsufficientFundsError, 'insufficient funds', id="c12"),
    pytest.param(('BankAccount', 100.0, 0.0, ), [('statement', (2, ))], (BankAccount('bob', 2.5, 2.5), 0.0, ), ValueError, 'amount must be positive', id="c13"),
    pytest.param(('alice', 1.0, 1.0, ), [('deposit', (1.0, )), ('statement', (2, ))], (BankAccount('alice', 0.0, 0.0), 10.0, ), InsufficientFundsError, 'insufficient funds', id="c14"),
    pytest.param(('BankAccount', 10.0, 100.0, ), [], (BankAccount('alice', 0.0, 0.0), -5.0, ), ValueError, 'amount must be positive', id="c15"),
    pytest.param(('alice', 100.0, 1.0, ), [], (BankAccount('bob', 2.5, 2.5), -5.0, ), ValueError, 'amount must be positive', id="c16"),
    pytest.param(('alice', -1.0, 10.0, ), [], (BankAccount('alice', 0.0, 0.0), -5.0, ), ValueError, 'amount must be positive', id="c17"),
    pytest.param(('alice', 2.5, 1.0, ), [('deposit', (2.5, ))], (BankAccount('alice', 0.0, 0.0), 50.0, ), InsufficientFundsError, 'insufficient funds', id="c18"),
    pytest.param(('BankAccount', -1.0, 100.0, ), [], (BankAccount('alice', 0.0, 0.0), 100.0, ), InsufficientFundsError, 'insufficient funds', id="c19"),
    pytest.param(('alice', 1.0, 0.0, ), [('apply_interest', (1.0, ))], (BankAccount('bob', 2.5, 2.5), -1.0, ), ValueError, 'amount must be positive', id="c20"),
    pytest.param(('bob', 0.0, 1.0, ), [('deposit', (2.5, )), ('statement', (1, ))], (BankAccount('alice', 0.0, 0.0), 10.0, ), InsufficientFundsError, 'insufficient funds', id="c21"),
    pytest.param(('BankAccount', 100.0, 10.0, ), [('deposit', (2.5, ))], (BankAccount('alice', 0.0, 0.0), 0.0, ), ValueError, 'amount must be positive', id="c22"),
    pytest.param(('BankAccount', 0.0, 2.5, ), [], (BankAccount('bob', 2.5, 2.5), -5.0, ), ValueError, 'amount must be positive', id="c23"),
    pytest.param(('bob', 0.0, 2.5, ), [], (BankAccount('bob', 2.5, 2.5), -1.0, ), ValueError, 'amount must be positive', id="c24"),
    pytest.param(('BankAccount', 10.0, 1.0, ), [('statement', (4, )), ('apply_interest', (0.05, ))], (BankAccount('alice', 0.0, 0.0), -1.0, ), ValueError, 'amount must be positive', id="c25"),
    pytest.param(('BankAccount', 2.5, 10.0, ), [('deposit', (100.0, ))], (BankAccount('bob', 2.5, 2.5), -5.0, ), ValueError, 'amount must be positive', id="c26"),
    pytest.param(('bob', 1.0, 10.0, ), [('statement', (6, ))], (BankAccount('bob', 2.5, 2.5), -5.0, ), ValueError, 'amount must be positive', id="c27"),
])
def test_BankAccount_transfer_raises(ctor, setup, args, exc, message):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    with pytest.raises(exc, match=re.escape(message)):
        obj.transfer(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param(('alice', 0.0, 0.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': []}", id="c0"),
    pytest.param(('alice', 1.0, 2.0, ), [], (0.05, ), ('value', 0.05), "{'owner': 'alice', 'balance': 1.05, 'overdraft_limit': 2.0, 'history': [('interest', 0.05)]}", id="c1"),
    pytest.param(('bob', 0.0, 0.0, ), [('deposit', (1000.0, )), ('statement', (1, )), ('deposit', (50.0, ))], (0.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': 1050.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1000.0), ('deposit', 50.0), ('interest', 0.0)]}", id="c2"),
    pytest.param(('interest', 2.0, 100.0, ), [('deposit', (10.0, ))], (0.05, ), ('value', 0.6), "{'owner': 'interest', 'balance': 12.6, 'overdraft_limit': 100.0, 'history': [('deposit', 10.0), ('interest', 0.6)]}", id="c3"),
    pytest.param(('alice', 2.0, 10.0, ), [], (0.5, ), ('value', 1.0), "{'owner': 'alice', 'balance': 3.0, 'overdraft_limit': 10.0, 'history': [('interest', 1.0)]}", id="c4"),
    pytest.param(('interest', 100.0, 3.0, ), [('deposit', (10.0, ))], (0.5, ), ('value', 55.0), "{'owner': 'interest', 'balance': 165.0, 'overdraft_limit': 3.0, 'history': [('deposit', 10.0), ('interest', 55.0)]}", id="c5"),
    pytest.param(('alice', 3.0, 2.0, ), [('withdraw', (1.0, )), ('deposit', (1000.0, ))], (0.5, ), ('value', 501.0), "{'owner': 'alice', 'balance': 1503.0, 'overdraft_limit': 2.0, 'history': [('withdraw', 1.0), ('deposit', 1000.0), ('interest', 501.0)]}", id="c6"),
    pytest.param(('bob', 100.0, 1.0, ), [('withdraw', (50.0, ))], (1.0, ), ('value', 50.0), "{'owner': 'bob', 'balance': 100.0, 'overdraft_limit': 1.0, 'history': [('withdraw', 50.0), ('interest', 50.0)]}", id="c7"),
    pytest.param(('bob', 2.0, 0.0, ), [('deposit', (1000.0, )), ('statement', (2, ))], (0.5, ), ('value', 501.0), "{'owner': 'bob', 'balance': 1503.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1000.0), ('interest', 501.0)]}", id="c8"),
    pytest.param(('bob', 100.0, 3.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': 100.0, 'overdraft_limit': 3.0, 'history': [('interest', 0.0)]}", id="c9"),
    pytest.param(('alice', 0.0, 2.5, ), [], (0.05, ), ('value', 0.0), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 2.5, 'history': []}", id="c10"),
    pytest.param(('interest', 100.0, 3.0, ), [('withdraw', (100.0, ))], (0.5, ), ('value', 0.0), "{'owner': 'interest', 'balance': 0.0, 'overdraft_limit': 3.0, 'history': [('withdraw', 100.0)]}", id="c11"),
    pytest.param(('interest', 1.0, 0.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'interest', 'balance': 1.0, 'overdraft_limit': 0.0, 'history': [('interest', 0.0)]}", id="c12"),
    pytest.param(('bob', 1.0, 2.0, ), [], (1.0, ), ('value', 1.0), "{'owner': 'bob', 'balance': 2.0, 'overdraft_limit': 2.0, 'history': [('interest', 1.0)]}", id="c13"),
    pytest.param(('alice', -1.0, 10.0, ), [('withdraw', (2.5, )), ('deposit', (50.0, )), ('statement', (4, ))], (1.0, ), ('value', 46.5), "{'owner': 'alice', 'balance': 93.0, 'overdraft_limit': 10.0, 'history': [('withdraw', 2.5), ('deposit', 50.0), ('interest', 46.5)]}", id="c14"),
    pytest.param(('bob', 1.0, 100.0, ), [('deposit', (1000.0, ))], (1.0, ), ('value', 1001.0), "{'owner': 'bob', 'balance': 2002.0, 'overdraft_limit': 100.0, 'history': [('deposit', 1000.0), ('interest', 1001.0)]}", id="c15"),
    pytest.param(('alice', 2.5, 0.0, ), [], (0.05, ), ('value', 0.12), "{'owner': 'alice', 'balance': 2.62, 'overdraft_limit': 0.0, 'history': [('interest', 0.12)]}", id="c16"),
    pytest.param(('interest', 1.0, 2.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'interest', 'balance': 1.0, 'overdraft_limit': 2.0, 'history': [('interest', 0.0)]}", id="c17"),
    pytest.param(('bob', 0.0, 0.0, ), [('deposit', (100.0, ))], (0.05, ), ('value', 5.0), "{'owner': 'bob', 'balance': 105.0, 'overdraft_limit': 0.0, 'history': [('deposit', 100.0), ('interest', 5.0)]}", id="c18"),
    pytest.param(('interest', 100.0, 2.0, ), [('transfer', (BankAccount('alice', 0.0, 0.0), 100.0, )), ('transfer', (BankAccount('alice', 0.0, 0.0), 1.0, )), ('statement', (5, ))], (1.0, ), ('value', 0.0), "{'owner': 'interest', 'balance': -1.0, 'overdraft_limit': 2.0, 'history': [('withdraw', 100.0), ('withdraw', 1.0)]}", id="c19"),
    pytest.param(('alice', 0.0, 10.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 10.0, 'history': []}", id="c20"),
    pytest.param(('interest', 0.0, 0.0, ), [], (0.5, ), ('value', 0.0), "{'owner': 'interest', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': []}", id="c21"),
    pytest.param(('interest', 1.0, 1.0, ), [], (0.5, ), ('value', 0.5), "{'owner': 'interest', 'balance': 1.5, 'overdraft_limit': 1.0, 'history': [('interest', 0.5)]}", id="c22"),
    pytest.param(('interest', 2.5, 3.0, ), [('statement', (100, ))], (0.0, ), ('value', 0.0), "{'owner': 'interest', 'balance': 2.5, 'overdraft_limit': 3.0, 'history': [('interest', 0.0)]}", id="c23"),
    pytest.param(('alice', 10.0, 10.0, ), [], (0.5, ), ('value', 5.0), "{'owner': 'alice', 'balance': 15.0, 'overdraft_limit': 10.0, 'history': [('interest', 5.0)]}", id="c24"),
    pytest.param(('alice', 2.5, 2.0, ), [], (1.0, ), ('value', 2.5), "{'owner': 'alice', 'balance': 5.0, 'overdraft_limit': 2.0, 'history': [('interest', 2.5)]}", id="c25"),
    pytest.param(('alice', 2.0, 1.0, ), [('statement', (2, )), ('deposit', (10.0, ))], (1.0, ), ('value', 12.0), "{'owner': 'alice', 'balance': 24.0, 'overdraft_limit': 1.0, 'history': [('deposit', 10.0), ('interest', 12.0)]}", id="c26"),
    pytest.param(('bob', 2.0, 100.0, ), [('withdraw', (50.0, ))], (1.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': -48.0, 'overdraft_limit': 100.0, 'history': [('withdraw', 50.0)]}", id="c27"),
    pytest.param(('alice', 100.0, 1.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'alice', 'balance': 100.0, 'overdraft_limit': 1.0, 'history': [('interest', 0.0)]}", id="c28"),
    pytest.param(('interest', 0.0, 3.0, ), [('deposit', (10.0, ))], (0.05, ), ('value', 0.5), "{'owner': 'interest', 'balance': 10.5, 'overdraft_limit': 3.0, 'history': [('deposit', 10.0), ('interest', 0.5)]}", id="c29"),
    pytest.param(('bob', 3.0, 100.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': 3.0, 'overdraft_limit': 100.0, 'history': [('interest', 0.0)]}", id="c30"),
    pytest.param(('alice', 2.0, 1.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'alice', 'balance': 2.0, 'overdraft_limit': 1.0, 'history': [('interest', 0.0)]}", id="c31"),
    pytest.param(('bob', 100.0, 10.0, ), [('deposit', (100.0, ))], (0.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': 200.0, 'overdraft_limit': 10.0, 'history': [('deposit', 100.0), ('interest', 0.0)]}", id="c32"),
    pytest.param(('bob', 100.0, 2.5, ), [], (0.05, ), ('value', 5.0), "{'owner': 'bob', 'balance': 105.0, 'overdraft_limit': 2.5, 'history': [('interest', 5.0)]}", id="c33"),
    pytest.param(('alice', 3.0, 2.0, ), [], (0.05, ), ('value', 0.15), "{'owner': 'alice', 'balance': 3.15, 'overdraft_limit': 2.0, 'history': [('interest', 0.15)]}", id="c34"),
    pytest.param(('interest', 2.5, 3.0, ), [], (0.05, ), ('value', 0.12), "{'owner': 'interest', 'balance': 2.62, 'overdraft_limit': 3.0, 'history': [('interest', 0.12)]}", id="c35"),
    pytest.param(('interest', 2.5, 0.0, ), [], (1.0, ), ('value', 2.5), "{'owner': 'interest', 'balance': 5.0, 'overdraft_limit': 0.0, 'history': [('interest', 2.5)]}", id="c36"),
    pytest.param(('bob', -1.0, 2.5, ), [], (0.05, ), ('value', 0.0), "{'owner': 'bob', 'balance': -1.0, 'overdraft_limit': 2.5, 'history': []}", id="c37"),
    pytest.param(('alice', 1.0, 1.0, ), [('deposit', (100.0, ))], (0.0, ), ('value', 0.0), "{'owner': 'alice', 'balance': 101.0, 'overdraft_limit': 1.0, 'history': [('deposit', 100.0), ('interest', 0.0)]}", id="c38"),
    pytest.param(('bob', 2.0, 2.0, ), [], (0.0, ), ('value', 0.0), "{'owner': 'bob', 'balance': 2.0, 'overdraft_limit': 2.0, 'history': [('interest', 0.0)]}", id="c39"),
    pytest.param(('interest', -1.0, 10.0, ), [], (0.5, ), ('value', 0.0), "{'owner': 'interest', 'balance': -1.0, 'overdraft_limit': 10.0, 'history': []}", id="c40"),
    pytest.param(('interest', 10.0, 2.5, ), [], (0.0, ), ('value', 0.0), "{'owner': 'interest', 'balance': 10.0, 'overdraft_limit': 2.5, 'history': [('interest', 0.0)]}", id="c41"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param(('interest', 10.0, 2.0, ), [], (2.0, ), ValueError, 'rate must be between 0 and 1', id="c0"),
    pytest.param(('bob', 100.0, 2.0, ), [], (2.5, ), ValueError, 'rate must be between 0 and 1', id="c1"),
    pytest.param(('bob', 0.0, 2.0, ), [], (-1.0, ), ValueError, 'rate must be between 0 and 1', id="c2"),
    pytest.param(('bob', 10.0, 3.0, ), [], (2.5, ), ValueError, 'rate must be between 0 and 1', id="c3"),
    pytest.param(('interest', 10.0, 10.0, ), [('transfer', (BankAccount('bob', 2.5, 2.5), 10.0, )), ('withdraw', (10.0, ))], (100.0, ), ValueError, 'rate must be between 0 and 1', id="c4"),
    pytest.param(('bob', 2.5, 10.0, ), [], (1.1, ), ValueError, 'rate must be between 0 and 1', id="c5"),
    pytest.param(('bob', 0.0, 3.0, ), [], (1.1, ), ValueError, 'rate must be between 0 and 1', id="c6"),
    pytest.param(('alice', 0.0, 0.0, ), [('statement', (6, ))], (-1.0, ), ValueError, 'rate must be between 0 and 1', id="c7"),
    pytest.param(('alice', 0.0, 2.0, ), [('statement', (10, ))], (100.0, ), ValueError, 'rate must be between 0 and 1', id="c8"),
    pytest.param(('bob', 0.0, 0.0, ), [], (2.0, ), ValueError, 'rate must be between 0 and 1', id="c9"),
    pytest.param(('alice', 10.0, 3.0, ), [('withdraw', (2.5, ))], (-1.0, ), ValueError, 'rate must be between 0 and 1', id="c10"),
    pytest.param(('interest', 2.5, 2.5, ), [('deposit', (100.0, )), ('deposit', (10.0, ))], (3.0, ), ValueError, 'rate must be between 0 and 1', id="c11"),
    pytest.param(('bob', 10.0, 2.5, ), [], (2.0, ), ValueError, 'rate must be between 0 and 1', id="c12"),
    pytest.param(('interest', 3.0, 2.5, ), [('deposit', (1.0, )), ('withdraw', (2.5, ))], (2.5, ), ValueError, 'rate must be between 0 and 1', id="c13"),
    pytest.param(('alice', 3.0, 2.5, ), [], (-0.1, ), ValueError, 'rate must be between 0 and 1', id="c14"),
    pytest.param(('bob', 1.0, 1.0, ), [], (1.1, ), ValueError, 'rate must be between 0 and 1', id="c15"),
    pytest.param(('bob', -1.0, 100.0, ), [('deposit', (1.0, )), ('statement', (10, )), ('statement', (4, ))], (10.0, ), ValueError, 'rate must be between 0 and 1', id="c16"),
    pytest.param(('alice', 10.0, 1.0, ), [], (3.0, ), ValueError, 'rate must be between 0 and 1', id="c17"),
    pytest.param(('interest', 2.0, 1.0, ), [], (2.5, ), ValueError, 'rate must be between 0 and 1', id="c18"),
    pytest.param(('interest', 3.0, 2.0, ), [], (2.5, ), ValueError, 'rate must be between 0 and 1', id="c19"),
    pytest.param(('alice', 100.0, 2.5, ), [('statement', (10, )), ('statement', (4, )), ('withdraw', (1.0, ))], (2.5, ), ValueError, 'rate must be between 0 and 1', id="c20"),
    pytest.param(('alice', 1.0, 10.0, ), [], (3.0, ), ValueError, 'rate must be between 0 and 1', id="c21"),
    pytest.param(('bob', 2.0, 1.0, ), [], (-0.1, ), ValueError, 'rate must be between 0 and 1', id="c22"),
    pytest.param(('alice', 2.0, 2.5, ), [('statement', (2, ))], (10.0, ), ValueError, 'rate must be between 0 and 1', id="c23"),
    pytest.param(('bob', -1.0, 3.0, ), [('deposit', (1.0, )), ('deposit', (10.0, )), ('withdraw', (1.0, ))], (2.5, ), ValueError, 'rate must be between 0 and 1', id="c24"),
    pytest.param(('alice', 2.0, 10.0, ), [], (-1.0, ), ValueError, 'rate must be between 0 and 1', id="c25"),
    pytest.param(('interest', 2.0, 3.0, ), [], (10.0, ), ValueError, 'rate must be between 0 and 1', id="c26"),
    pytest.param(('interest', 10.0, 100.0, ), [], (3.0, ), ValueError, 'rate must be between 0 and 1', id="c27"),
])
def test_BankAccount_apply_interest_raises(ctor, setup, args, exc, message):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    with pytest.raises(exc, match=re.escape(message)):
        obj.apply_interest(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param(('alice', 0.0, 0.0, ), [], (5, ), ('value', []), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': []}", id="c0"),
    pytest.param(('bob', 10.0, 0.0, ), [], (1, ), ('value', []), "{'owner': 'bob', 'balance': 10.0, 'overdraft_limit': 0.0, 'history': []}", id="c1"),
    pytest.param(('last must be >= 1', 0.0, 1.0, ), [], (6, ), ('value', []), "{'owner': 'last must be >= 1', 'balance': 0.0, 'overdraft_limit': 1.0, 'history': []}", id="c2"),
    pytest.param(('bob', 2.0, 6.0, ), [('deposit', (10.0, ))], (1, ), ('value', ['deposit: 10.00']), "{'owner': 'bob', 'balance': 12.0, 'overdraft_limit': 6.0, 'history': [('deposit', 10.0)]}", id="c3"),
    pytest.param((': ', 100.0, 0.0, ), [], (2, ), ('value', []), "{'owner': ': ', 'balance': 100.0, 'overdraft_limit': 0.0, 'history': []}", id="c4"),
    pytest.param((': ', 4.0, 1.0, ), [], (6, ), ('value', []), "{'owner': ': ', 'balance': 4.0, 'overdraft_limit': 1.0, 'history': []}", id="c5"),
    pytest.param(('bob', 2.0, 2.5, ), [], (4, ), ('value', []), "{'owner': 'bob', 'balance': 2.0, 'overdraft_limit': 2.5, 'history': []}", id="c6"),
    pytest.param(('alice', 2.0, 2.0, ), [('withdraw', (2.5, ))], (4, ), ('value', ['withdraw: 2.50']), "{'owner': 'alice', 'balance': -0.5, 'overdraft_limit': 2.0, 'history': [('withdraw', 2.5)]}", id="c7"),
    pytest.param((': ', 2.5, 100.0, ), [('apply_interest', (0.0, )), ('transfer', (BankAccount('alice', 0.0, 0.0), 50.0, ))], (5, ), ('value', ['interest: 0.00', 'withdraw: 50.00']), "{'owner': ': ', 'balance': -47.5, 'overdraft_limit': 100.0, 'history': [('interest', 0.0), ('withdraw', 50.0)]}", id="c8"),
    pytest.param((': ', 100.0, 5.0, ), [], (6, ), ('value', []), "{'owner': ': ', 'balance': 100.0, 'overdraft_limit': 5.0, 'history': []}", id="c9"),
    pytest.param(('alice', 10.0, 0.0, ), [], (100, ), ('value', []), "{'owner': 'alice', 'balance': 10.0, 'overdraft_limit': 0.0, 'history': []}", id="c10"),
    pytest.param(('alice', 100.0, 4.0, ), [], (10, ), ('value', []), "{'owner': 'alice', 'balance': 100.0, 'overdraft_limit': 4.0, 'history': []}", id="c11"),
    pytest.param(('bob', 1.0, 6.0, ), [], (6, ), ('value', []), "{'owner': 'bob', 'balance': 1.0, 'overdraft_limit': 6.0, 'history': []}", id="c12"),
    pytest.param(('last must be >= 1', 10.0, 5.0, ), [('apply_interest', (1.0, ))], (6, ), ('value', ['interest: 10.00']), "{'owner': 'last must be >= 1', 'balance': 20.0, 'overdraft_limit': 5.0, 'history': [('interest', 10.0)]}", id="c13"),
    pytest.param(('last must be >= 1', 4.0, 1.0, ), [], (100, ), ('value', []), "{'owner': 'last must be >= 1', 'balance': 4.0, 'overdraft_limit': 1.0, 'history': []}", id="c14"),
    pytest.param(('last must be >= 1', -1.0, 0.0, ), [], (2, ), ('value', []), "{'owner': 'last must be >= 1', 'balance': -1.0, 'overdraft_limit': 0.0, 'history': []}", id="c15"),
    pytest.param((': ', 2.5, 5.0, ), [], (100, ), ('value', []), "{'owner': ': ', 'balance': 2.5, 'overdraft_limit': 5.0, 'history': []}", id="c16"),
    pytest.param(('last must be >= 1', 10.0, 100.0, ), [], (10, ), ('value', []), "{'owner': 'last must be >= 1', 'balance': 10.0, 'overdraft_limit': 100.0, 'history': []}", id="c17"),
    pytest.param((': ', 6.0, 2.5, ), [], (100, ), ('value', []), "{'owner': ': ', 'balance': 6.0, 'overdraft_limit': 2.5, 'history': []}", id="c18"),
    pytest.param((': ', 10.0, 2.0, ), [], (2, ), ('value', []), "{'owner': ': ', 'balance': 10.0, 'overdraft_limit': 2.0, 'history': []}", id="c19"),
    pytest.param(('.2f', 1.0, 6.0, ), [], (1, ), ('value', []), "{'owner': '.2f', 'balance': 1.0, 'overdraft_limit': 6.0, 'history': []}", id="c20"),
    pytest.param((': ', 6.0, 2.0, ), [], (6, ), ('value', []), "{'owner': ': ', 'balance': 6.0, 'overdraft_limit': 2.0, 'history': []}", id="c21"),
    pytest.param((': ', 4.0, 5.0, ), [('deposit', (100.0, ))], (100, ), ('value', ['deposit: 100.00']), "{'owner': ': ', 'balance': 104.0, 'overdraft_limit': 5.0, 'history': [('deposit', 100.0)]}", id="c22"),
    pytest.param(('.2f', 5.0, 6.0, ), [('deposit', (100.0, ))], (4, ), ('value', ['deposit: 100.00']), "{'owner': '.2f', 'balance': 105.0, 'overdraft_limit': 6.0, 'history': [('deposit', 100.0)]}", id="c23"),
    pytest.param(('alice', 100.0, 100.0, ), [('withdraw', (2.5, )), ('transfer', (BankAccount('bob', 2.5, 2.5), 100.0, )), ('withdraw', (1.0, ))], (4, ), ('value', ['withdraw: 2.50', 'withdraw: 100.00', 'withdraw: 1.00']), "{'owner': 'alice', 'balance': -3.5, 'overdraft_limit': 100.0, 'history': [('withdraw', 2.5), ('withdraw', 100.0), ('withdraw', 1.0)]}", id="c24"),
    pytest.param(('alice', 100.0, 0.0, ), [('deposit', (1000.0, ))], (2, ), ('value', ['deposit: 1000.00']), "{'owner': 'alice', 'balance': 1100.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1000.0)]}", id="c25"),
    pytest.param(('bob', 100.0, 6.0, ), [], (1, ), ('value', []), "{'owner': 'bob', 'balance': 100.0, 'overdraft_limit': 6.0, 'history': []}", id="c26"),
    pytest.param(('alice', 4.0, 5.0, ), [], (5, ), ('value', []), "{'owner': 'alice', 'balance': 4.0, 'overdraft_limit': 5.0, 'history': []}", id="c27"),
    pytest.param(('alice', 100.0, 2.0, ), [('withdraw', (2.5, ))], (5, ), ('value', ['withdraw: 2.50']), "{'owner': 'alice', 'balance': 97.5, 'overdraft_limit': 2.0, 'history': [('withdraw', 2.5)]}", id="c28"),
    pytest.param(('.2f', 1.0, 1.0, ), [], (2, ), ('value', []), "{'owner': '.2f', 'balance': 1.0, 'overdraft_limit': 1.0, 'history': []}", id="c29"),
    pytest.param(('.2f', 2.0, 5.0, ), [], (100, ), ('value', []), "{'owner': '.2f', 'balance': 2.0, 'overdraft_limit': 5.0, 'history': []}", id="c30"),
    pytest.param(('.2f', 5.0, 0.0, ), [('deposit', (10.0, ))], (1, ), ('value', ['deposit: 10.00']), "{'owner': '.2f', 'balance': 15.0, 'overdraft_limit': 0.0, 'history': [('deposit', 10.0)]}", id="c31"),
    pytest.param((': ', 100.0, 0.0, ), [], (1, ), ('value', []), "{'owner': ': ', 'balance': 100.0, 'overdraft_limit': 0.0, 'history': []}", id="c32"),
    pytest.param(('alice', -1.0, 0.0, ), [('deposit', (1000.0, ))], (6, ), ('value', ['deposit: 1000.00']), "{'owner': 'alice', 'balance': 999.0, 'overdraft_limit': 0.0, 'history': [('deposit', 1000.0)]}", id="c33"),
    pytest.param((': ', 0.0, 0.0, ), [], (4, ), ('value', []), "{'owner': ': ', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': []}", id="c34"),
    pytest.param(('bob', 5.0, 1.0, ), [], (4, ), ('value', []), "{'owner': 'bob', 'balance': 5.0, 'overdraft_limit': 1.0, 'history': []}", id="c35"),
    pytest.param(('alice', 0.0, 2.5, ), [], (100, ), ('value', []), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 2.5, 'history': []}", id="c36"),
    pytest.param(('bob', 100.0, 4.0, ), [('deposit', (1.0, )), ('transfer', (BankAccount('alice', 0.0, 0.0), 10.0, ))], (100, ), ('value', ['deposit: 1.00', 'withdraw: 10.00']), "{'owner': 'bob', 'balance': 91.0, 'overdraft_limit': 4.0, 'history': [('deposit', 1.0), ('withdraw', 10.0)]}", id="c37"),
    pytest.param(('last must be >= 1', 4.0, 10.0, ), [], (2, ), ('value', []), "{'owner': 'last must be >= 1', 'balance': 4.0, 'overdraft_limit': 10.0, 'history': []}", id="c38"),
    pytest.param((': ', 4.0, 100.0, ), [], (6, ), ('value', []), "{'owner': ': ', 'balance': 4.0, 'overdraft_limit': 100.0, 'history': []}", id="c39"),
    pytest.param(('alice', 0.0, 1.0, ), [], (100, ), ('value', []), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 1.0, 'history': []}", id="c40"),
    pytest.param(('last must be >= 1', 0.0, 0.0, ), [], (5, ), ('value', []), "{'owner': 'last must be >= 1', 'balance': 0.0, 'overdraft_limit': 0.0, 'history': []}", id="c41"),
    pytest.param(('alice', 6.0, 100.0, ), [('apply_interest', (0.05, ))], (4, ), ('value', ['interest: 0.30']), "{'owner': 'alice', 'balance': 6.3, 'overdraft_limit': 100.0, 'history': [('interest', 0.3)]}", id="c42"),
    pytest.param((': ', -1.0, 4.0, ), [('deposit', (2.5, ))], (4, ), ('value', ['deposit: 2.50']), "{'owner': ': ', 'balance': 1.5, 'overdraft_limit': 4.0, 'history': [('deposit', 2.5)]}", id="c43"),
    pytest.param(('.2f', 6.0, 2.5, ), [], (4, ), ('value', []), "{'owner': '.2f', 'balance': 6.0, 'overdraft_limit': 2.5, 'history': []}", id="c44"),
    pytest.param(('bob', 2.0, 6.0, ), [], (6, ), ('value', []), "{'owner': 'bob', 'balance': 2.0, 'overdraft_limit': 6.0, 'history': []}", id="c45"),
    pytest.param(('alice', 10.0, 0.0, ), [('transfer', (BankAccount('alice', 0.0, 0.0), 2.5, ))], (5, ), ('value', ['withdraw: 2.50']), "{'owner': 'alice', 'balance': 7.5, 'overdraft_limit': 0.0, 'history': [('withdraw', 2.5)]}", id="c46"),
    pytest.param(('bob', 5.0, 10.0, ), [], (6, ), ('value', []), "{'owner': 'bob', 'balance': 5.0, 'overdraft_limit': 10.0, 'history': []}", id="c47"),
    pytest.param((': ', 5.0, 1.0, ), [('deposit', (1000.0, )), ('apply_interest', (1.0, ))], (10, ), ('value', ['deposit: 1000.00', 'interest: 1005.00']), "{'owner': ': ', 'balance': 2010.0, 'overdraft_limit': 1.0, 'history': [('deposit', 1000.0), ('interest', 1005.0)]}", id="c48"),
    pytest.param((': ', 5.0, 1.0, ), [], (10, ), ('value', []), "{'owner': ': ', 'balance': 5.0, 'overdraft_limit': 1.0, 'history': []}", id="c49"),
    pytest.param(('last must be >= 1', 4.0, 1.0, ), [], (2, ), ('value', []), "{'owner': 'last must be >= 1', 'balance': 4.0, 'overdraft_limit': 1.0, 'history': []}", id="c50"),
    pytest.param(('alice', 0.0, 5.0, ), [], (2, ), ('value', []), "{'owner': 'alice', 'balance': 0.0, 'overdraft_limit': 5.0, 'history': []}", id="c51"),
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

@pytest.mark.parametrize("ctor, setup, args, exc, message", [
    pytest.param(('alice', 1.0, 0.0, ), [], (-1, ), ValueError, 'last must be >= 1', id="c0"),
    pytest.param(('last must be >= 1', 4.0, 2.0, ), [], (-1, ), ValueError, 'last must be >= 1', id="c1"),
    pytest.param(('.2f', 6.0, 4.0, ), [], (0, ), ValueError, 'last must be >= 1', id="c2"),
    pytest.param(('bob', 2.5, 4.0, ), [], (0, ), ValueError, 'last must be >= 1', id="c3"),
    pytest.param(('.2f', 10.0, 0.0, ), [], (0, ), ValueError, 'last must be >= 1', id="c4"),
    pytest.param((': ', 10.0, 2.5, ), [('apply_interest', (0.05, )), ('apply_interest', (0.5, )), ('withdraw', (10.0, ))], (0, ), ValueError, 'last must be >= 1', id="c5"),
    pytest.param((': ', 100.0, 5.0, ), [('withdraw', (100.0, )), ('deposit', (1000.0, ))], (-1, ), ValueError, 'last must be >= 1', id="c6"),
    pytest.param(('last must be >= 1', 1.0, 0.0, ), [('apply_interest', (0.5, ))], (-1, ), ValueError, 'last must be >= 1', id="c7"),
    pytest.param(('alice', 1.0, 2.5, ), [], (0, ), ValueError, 'last must be >= 1', id="c8"),
    pytest.param((': ', 100.0, 100.0, ), [('deposit', (50.0, )), ('withdraw', (10.0, ))], (0, ), ValueError, 'last must be >= 1', id="c9"),
    pytest.param(('alice', 2.5, 6.0, ), [], (0, ), ValueError, 'last must be >= 1', id="c10"),
    pytest.param((': ', 5.0, 10.0, ), [('deposit', (1.0, ))], (0, ), ValueError, 'last must be >= 1', id="c11"),
    pytest.param(('.2f', -1.0, 6.0, ), [], (0, ), ValueError, 'last must be >= 1', id="c12"),
    pytest.param(('last must be >= 1', 6.0, 1.0, ), [], (-1, ), ValueError, 'last must be >= 1', id="c13"),
    pytest.param(('last must be >= 1', 6.0, 10.0, ), [], (-1, ), ValueError, 'last must be >= 1', id="c14"),
    pytest.param(('bob', 100.0, 6.0, ), [], (-1, ), ValueError, 'last must be >= 1', id="c15"),
    pytest.param(('alice', 0.0, 100.0, ), [('withdraw', (10.0, ))], (0, ), ValueError, 'last must be >= 1', id="c16"),
    pytest.param(('bob', 10.0, 4.0, ), [], (-1, ), ValueError, 'last must be >= 1', id="c17"),
])
def test_BankAccount_statement_raises(ctor, setup, args, exc, message):
    obj = BankAccount(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    with pytest.raises(exc, match=re.escape(message)):
        obj.statement(*args)
