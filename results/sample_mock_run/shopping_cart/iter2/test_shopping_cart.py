"""Tests générés par le moteur heuristique « mock » (pas un LLM)."""
import re

import pytest

from shopping_cart import (
    Item,
    ShoppingCart,
)


@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('apple', 0.0, 1, ), ('value', None), "{'name': 'apple', 'unit_price': 0.0, 'quantity': 1}", id="c0"),
    pytest.param((), [], ('apple', 100.0, 5, ), ('value', None), "{'name': 'apple', 'unit_price': 100.0, 'quantity': 5}", id="c1"),
    pytest.param((), [], ('apple', 1.0, 2, ), ('value', None), "{'name': 'apple', 'unit_price': 1.0, 'quantity': 2}", id="c2"),
    pytest.param((), [], ('pear', 2.5, 0, ), ('value', None), "{'name': 'pear', 'unit_price': 2.5, 'quantity': 0}", id="c3"),
    pytest.param((), [], ('apple', -1.0, -1, ), ('value', None), "{'name': 'apple', 'unit_price': -1.0, 'quantity': -1}", id="c4"),
    pytest.param((), [], ('kiwi', 0.0, 1, ), ('value', None), "{'name': 'kiwi', 'unit_price': 0.0, 'quantity': 1}", id="c5"),
    pytest.param((), [], ('pear', -1.0, -1, ), ('value', None), "{'name': 'pear', 'unit_price': -1.0, 'quantity': -1}", id="c6"),
    pytest.param((), [], ('apple', 0.0, 0, ), ('value', None), "{'name': 'apple', 'unit_price': 0.0, 'quantity': 0}", id="c7"),
    pytest.param((), [], ('kiwi', 2.5, 5, ), ('value', None), "{'name': 'kiwi', 'unit_price': 2.5, 'quantity': 5}", id="c8"),
    pytest.param((), [], ('kiwi', 1.0, 0, ), ('value', None), "{'name': 'kiwi', 'unit_price': 1.0, 'quantity': 0}", id="c9"),
    pytest.param((), [], ('pear', 0.0, 2, ), ('value', None), "{'name': 'pear', 'unit_price': 0.0, 'quantity': 2}", id="c10"),
    pytest.param((), [], ('kiwi', 1.0, 3, ), ('value', None), "{'name': 'kiwi', 'unit_price': 1.0, 'quantity': 3}", id="c11"),
    pytest.param((), [], ('pear', 1.0, 100, ), ('value', None), "{'name': 'pear', 'unit_price': 1.0, 'quantity': 100}", id="c12"),
    pytest.param((), [], ('kiwi', 0.0, -1, ), ('value', None), "{'name': 'kiwi', 'unit_price': 0.0, 'quantity': -1}", id="c13"),
    pytest.param((), [], ('apple', 1.0, 5, ), ('value', None), "{'name': 'apple', 'unit_price': 1.0, 'quantity': 5}", id="c14"),
    pytest.param((), [], ('kiwi', 10.0, 100, ), ('value', None), "{'name': 'kiwi', 'unit_price': 10.0, 'quantity': 100}", id="c15"),
    pytest.param((), [], ('pear', 1.0, 2, ), ('value', None), "{'name': 'pear', 'unit_price': 1.0, 'quantity': 2}", id="c16"),
    pytest.param((), [], ('apple', -1.0, 2, ), ('value', None), "{'name': 'apple', 'unit_price': -1.0, 'quantity': 2}", id="c17"),
    pytest.param((), [], ('kiwi', 0.0, 10, ), ('value', None), "{'name': 'kiwi', 'unit_price': 0.0, 'quantity': 10}", id="c18"),
    pytest.param((), [], ('kiwi', 0.0, 3, ), ('value', None), "{'name': 'kiwi', 'unit_price': 0.0, 'quantity': 3}", id="c19"),
    pytest.param((), [], ('kiwi', 2.5, 3, ), ('value', None), "{'name': 'kiwi', 'unit_price': 2.5, 'quantity': 3}", id="c20"),
    pytest.param((), [], ('apple', -1.0, 5, ), ('value', None), "{'name': 'apple', 'unit_price': -1.0, 'quantity': 5}", id="c21"),
    pytest.param((), [], ('kiwi', 10.0, 1, ), ('value', None), "{'name': 'kiwi', 'unit_price': 10.0, 'quantity': 1}", id="c22"),
    pytest.param((), [], ('apple', 100.0, 2, ), ('value', None), "{'name': 'apple', 'unit_price': 100.0, 'quantity': 2}", id="c23"),
    pytest.param((), [], ('pear', 10.0, 2, ), ('value', None), "{'name': 'pear', 'unit_price': 10.0, 'quantity': 2}", id="c24"),
    pytest.param((), [], ('kiwi', 10.0, 2, ), ('value', None), "{'name': 'kiwi', 'unit_price': 10.0, 'quantity': 2}", id="c25"),
    pytest.param((), [], ('pear', -1.0, 1, ), ('value', None), "{'name': 'pear', 'unit_price': -1.0, 'quantity': 1}", id="c26"),
    pytest.param((), [], ('kiwi', 0.0, 5, ), ('value', None), "{'name': 'kiwi', 'unit_price': 0.0, 'quantity': 5}", id="c27"),
    pytest.param((), [], ('pear', -1.0, 2, ), ('value', None), "{'name': 'pear', 'unit_price': -1.0, 'quantity': 2}", id="c28"),
    pytest.param((), [], ('kiwi', 10.0, 3, ), ('value', None), "{'name': 'kiwi', 'unit_price': 10.0, 'quantity': 3}", id="c29"),
    pytest.param((), [], ('kiwi', 100.0, -1, ), ('value', None), "{'name': 'kiwi', 'unit_price': 100.0, 'quantity': -1}", id="c30"),
    pytest.param((), [], ('kiwi', 100.0, 100, ), ('value', None), "{'name': 'kiwi', 'unit_price': 100.0, 'quantity': 100}", id="c31"),
    pytest.param((), [], ('pear', 10.0, 1, ), ('value', None), "{'name': 'pear', 'unit_price': 10.0, 'quantity': 1}", id="c32"),
    pytest.param((), [], ('pear', 10.0, 10, ), ('value', None), "{'name': 'pear', 'unit_price': 10.0, 'quantity': 10}", id="c33"),
    pytest.param((), [], ('apple', 2.5, 5, ), ('value', None), "{'name': 'apple', 'unit_price': 2.5, 'quantity': 5}", id="c34"),
    pytest.param((), [], ('apple', -1.0, 3, ), ('value', None), "{'name': 'apple', 'unit_price': -1.0, 'quantity': 3}", id="c35"),
])
def test_Item_init_values(ctor, setup, args, expected, state):
    obj = Item(*args)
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
    pytest.param(('apple', 1.0, 1, ), [], (), ('value', 1.0), "{'name': 'apple', 'unit_price': 1.0, 'quantity': 1}", id="c0"),
    pytest.param(('kiwi', -1.0, 5, ), [], (), ('value', -5.0), "{'name': 'kiwi', 'unit_price': -1.0, 'quantity': 5}", id="c1"),
    pytest.param(('kiwi', -1.0, 3, ), [], (), ('value', -3.0), "{'name': 'kiwi', 'unit_price': -1.0, 'quantity': 3}", id="c2"),
    pytest.param(('apple', -1.0, 1, ), [], (), ('value', -1.0), "{'name': 'apple', 'unit_price': -1.0, 'quantity': 1}", id="c3"),
    pytest.param(('apple', 2.5, 0, ), [], (), ('value', 0.0), "{'name': 'apple', 'unit_price': 2.5, 'quantity': 0}", id="c4"),
    pytest.param(('pear', 3.0, 2, ), [], (), ('value', 6.0), "{'name': 'pear', 'unit_price': 3.0, 'quantity': 2}", id="c5"),
    pytest.param(('apple', 10.0, 3, ), [], (), ('value', 30.0), "{'name': 'apple', 'unit_price': 10.0, 'quantity': 3}", id="c6"),
    pytest.param(('kiwi', 1.0, 0, ), [], (), ('value', 0.0), "{'name': 'kiwi', 'unit_price': 1.0, 'quantity': 0}", id="c7"),
    pytest.param(('apple', 1.0, 2, ), [], (), ('value', 2.0), "{'name': 'apple', 'unit_price': 1.0, 'quantity': 2}", id="c8"),
    pytest.param(('pear', -1.0, 100, ), [], (), ('value', -100.0), "{'name': 'pear', 'unit_price': -1.0, 'quantity': 100}", id="c9"),
    pytest.param(('kiwi', 3.0, 2, ), [], (), ('value', 6.0), "{'name': 'kiwi', 'unit_price': 3.0, 'quantity': 2}", id="c10"),
    pytest.param(('pear', 3.0, 5, ), [], (), ('value', 15.0), "{'name': 'pear', 'unit_price': 3.0, 'quantity': 5}", id="c11"),
    pytest.param(('kiwi', 3.0, 5, ), [], (), ('value', 15.0), "{'name': 'kiwi', 'unit_price': 3.0, 'quantity': 5}", id="c12"),
    pytest.param(('apple', 3.0, 100, ), [], (), ('value', 300.0), "{'name': 'apple', 'unit_price': 3.0, 'quantity': 100}", id="c13"),
    pytest.param(('kiwi', 3.0, 100, ), [], (), ('value', 300.0), "{'name': 'kiwi', 'unit_price': 3.0, 'quantity': 100}", id="c14"),
    pytest.param(('pear', 10.0, 100, ), [], (), ('value', 1000.0), "{'name': 'pear', 'unit_price': 10.0, 'quantity': 100}", id="c15"),
    pytest.param(('pear', 2.5, 1, ), [], (), ('value', 2.5), "{'name': 'pear', 'unit_price': 2.5, 'quantity': 1}", id="c16"),
    pytest.param(('kiwi', 10.0, 100, ), [], (), ('value', 1000.0), "{'name': 'kiwi', 'unit_price': 10.0, 'quantity': 100}", id="c17"),
    pytest.param(('pear', 100.0, 5, ), [], (), ('value', 500.0), "{'name': 'pear', 'unit_price': 100.0, 'quantity': 5}", id="c18"),
    pytest.param(('pear', 3.0, 3, ), [], (), ('value', 9.0), "{'name': 'pear', 'unit_price': 3.0, 'quantity': 3}", id="c19"),
    pytest.param(('kiwi', 100.0, 5, ), [], (), ('value', 500.0), "{'name': 'kiwi', 'unit_price': 100.0, 'quantity': 5}", id="c20"),
    pytest.param(('kiwi', -1.0, -1, ), [], (), ('value', 1.0), "{'name': 'kiwi', 'unit_price': -1.0, 'quantity': -1}", id="c21"),
    pytest.param(('pear', 0.0, 2, ), [], (), ('value', 0.0), "{'name': 'pear', 'unit_price': 0.0, 'quantity': 2}", id="c22"),
    pytest.param(('apple', 0.0, 5, ), [], (), ('value', 0.0), "{'name': 'apple', 'unit_price': 0.0, 'quantity': 5}", id="c23"),
    pytest.param(('pear', 1.0, 3, ), [], (), ('value', 3.0), "{'name': 'pear', 'unit_price': 1.0, 'quantity': 3}", id="c24"),
    pytest.param(('kiwi', -1.0, 1, ), [], (), ('value', -1.0), "{'name': 'kiwi', 'unit_price': -1.0, 'quantity': 1}", id="c25"),
    pytest.param(('kiwi', 3.0, -1, ), [], (), ('value', -3.0), "{'name': 'kiwi', 'unit_price': 3.0, 'quantity': -1}", id="c26"),
    pytest.param(('pear', 100.0, 1, ), [], (), ('value', 100.0), "{'name': 'pear', 'unit_price': 100.0, 'quantity': 1}", id="c27"),
    pytest.param(('kiwi', 10.0, 10, ), [], (), ('value', 100.0), "{'name': 'kiwi', 'unit_price': 10.0, 'quantity': 10}", id="c28"),
    pytest.param(('pear', 1.0, 1, ), [], (), ('value', 1.0), "{'name': 'pear', 'unit_price': 1.0, 'quantity': 1}", id="c29"),
    pytest.param(('pear', 3.0, 1, ), [], (), ('value', 3.0), "{'name': 'pear', 'unit_price': 3.0, 'quantity': 1}", id="c30"),
    pytest.param(('kiwi', -1.0, 100, ), [], (), ('value', -100.0), "{'name': 'kiwi', 'unit_price': -1.0, 'quantity': 100}", id="c31"),
    pytest.param(('apple', 2.5, 1, ), [], (), ('value', 2.5), "{'name': 'apple', 'unit_price': 2.5, 'quantity': 1}", id="c32"),
    pytest.param(('pear', 10.0, -1, ), [], (), ('value', -10.0), "{'name': 'pear', 'unit_price': 10.0, 'quantity': -1}", id="c33"),
    pytest.param(('kiwi', -1.0, 2, ), [], (), ('value', -2.0), "{'name': 'kiwi', 'unit_price': -1.0, 'quantity': 2}", id="c34"),
    pytest.param(('kiwi', 10.0, 5, ), [], (), ('value', 50.0), "{'name': 'kiwi', 'unit_price': 10.0, 'quantity': 5}", id="c35"),
])
def test_Item_subtotal_values(ctor, setup, args, expected, state):
    obj = Item(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.subtotal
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
    pytest.param((), [], (), ('value', None), "{'items': {}, 'coupon': None}", id="c0"),
])
def test_ShoppingCart_init_values(ctor, setup, args, expected, state):
    obj = ShoppingCart(*args)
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
    pytest.param((), [], ('apple', 0.0, 1, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=0.0, quantity=1)}, 'coupon': None}", id="c0"),
    pytest.param((), [('discount', ()), ('shipping', ())], ('apple', 10.0, 2, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=10.0, quantity=2)}, 'coupon': None}", id="c1"),
    pytest.param((), [('apply_coupon', ('SAVE10', ))], ('pear', 10.0, 3, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=10.0, quantity=3)}, 'coupon': 'SAVE10'}", id="c2"),
    pytest.param((), [('total', ()), ('shipping', ()), ('discount', ())], ('kiwi', 0.0, 5, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=0.0, quantity=5)}, 'coupon': None}", id="c3"),
    pytest.param((), [], ('pear', 10.0, 5, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=10.0, quantity=5)}, 'coupon': None}", id="c4"),
    pytest.param((), [('discount', ())], ('kiwi', 2.0, 10, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.0, quantity=10)}, 'coupon': None}", id="c5"),
    pytest.param((), [], ('apple', 10.0, 100, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=10.0, quantity=100)}, 'coupon': None}", id="c6"),
    pytest.param((), [('subtotal', ()), ('total', ()), ('subtotal', ())], ('kiwi', 10.0, 5, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=10.0, quantity=5)}, 'coupon': None}", id="c7"),
    pytest.param((), [('discount', ()), ('subtotal', ()), ('apply_coupon', ('SAVE10', ))], ('kiwi', 100.0, 5, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=100.0, quantity=5)}, 'coupon': 'SAVE10'}", id="c8"),
    pytest.param((), [('discount', ()), ('total', ()), ('subtotal', ())], ('apple', 0.0, 100, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=0.0, quantity=100)}, 'coupon': None}", id="c9"),
    pytest.param((), [('subtotal', ())], ('apple', 10.0, 3, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=10.0, quantity=3)}, 'coupon': None}", id="c10"),
    pytest.param((), [], ('pear', 2.0, 2, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=2.0, quantity=2)}, 'coupon': None}", id="c11"),
    pytest.param((), [('subtotal', ()), ('shipping', ())], ('pear', 2.0, 3, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=2.0, quantity=3)}, 'coupon': None}", id="c12"),
    pytest.param((), [('shipping', ()), ('subtotal', ()), ('discount', ())], ('pear', 10.0, 3, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=10.0, quantity=3)}, 'coupon': None}", id="c13"),
    pytest.param((), [('subtotal', ())], ('kiwi', 1.0, 5, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=1.0, quantity=5)}, 'coupon': None}", id="c14"),
    pytest.param((), [], ('kiwi', 1.0, 5, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=1.0, quantity=5)}, 'coupon': None}", id="c15"),
    pytest.param((), [('total', ()), ('shipping', ()), ('discount', ())], ('pear', 2.0, 10, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=2.0, quantity=10)}, 'coupon': None}", id="c16"),
    pytest.param((), [], ('kiwi', 0.0, 10, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=0.0, quantity=10)}, 'coupon': None}", id="c17"),
    pytest.param((), [], ('pear', 2.5, 1, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=2.5, quantity=1)}, 'coupon': None}", id="c18"),
    pytest.param((), [('total', ()), ('apply_coupon', (' SAVE10 ', )), ('subtotal', ())], ('apple', 1.0, 3, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=1.0, quantity=3)}, 'coupon': 'SAVE10'}", id="c19"),
    pytest.param((), [], ('apple', 2.5, 10, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=2.5, quantity=10)}, 'coupon': None}", id="c20"),
    pytest.param((), [], ('pear', 1.0, 1, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=1.0, quantity=1)}, 'coupon': None}", id="c21"),
    pytest.param((), [('shipping', ())], ('apple', 2.0, 1, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=2.0, quantity=1)}, 'coupon': None}", id="c22"),
    pytest.param((), [('total', ()), ('total', ()), ('discount', ())], ('kiwi', 2.5, 1, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.5, quantity=1)}, 'coupon': None}", id="c23"),
    pytest.param((), [('discount', ()), ('shipping', ())], ('kiwi', 2.0, 2, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.0, quantity=2)}, 'coupon': None}", id="c24"),
    pytest.param((), [('subtotal', ()), ('total', ())], ('pear', 0.0, 100, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=0.0, quantity=100)}, 'coupon': None}", id="c25"),
    pytest.param((), [('subtotal', ()), ('shipping', ()), ('subtotal', ())], ('pear', 2.0, 2, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=2.0, quantity=2)}, 'coupon': None}", id="c26"),
])
def test_ShoppingCart_add_values(ctor, setup, args, expected, state):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.add(*args)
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
    pytest.param((), [], ('apple', 10.0, 0, ), ValueError, 'quantity must be >= 1', id="c0"),
    pytest.param((), [], ('apple', -1.0, 0, ), ValueError, 'unit_price must be >= 0', id="c1"),
    pytest.param((), [], ('apple', 2.0, -1, ), ValueError, 'quantity must be >= 1', id="c2"),
    pytest.param((), [], ('kiwi', 2.5, -1, ), ValueError, 'quantity must be >= 1', id="c3"),
    pytest.param((), [], ('apple', -1.0, 10, ), ValueError, 'unit_price must be >= 0', id="c4"),
    pytest.param((), [], ('kiwi', 1.0, -1, ), ValueError, 'quantity must be >= 1', id="c5"),
    pytest.param((), [], ('kiwi', -1.0, 2, ), ValueError, 'unit_price must be >= 0', id="c6"),
    pytest.param((), [('apply_coupon', (' SAVE10 ', )), ('apply_coupon', (' SAVE10 ', ))], ('pear', -1.0, 10, ), ValueError, 'unit_price must be >= 0', id="c7"),
    pytest.param((), [('apply_coupon', (' SAVE10 ', )), ('subtotal', ()), ('shipping', ())], ('apple', 2.0, -1, ), ValueError, 'quantity must be >= 1', id="c8"),
])
def test_ShoppingCart_add_raises(ctor, setup, args, exc, message):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    with pytest.raises(exc, match=re.escape(message)):
        obj.add(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [('shipping', ()), ('subtotal', ()), ('add', ('kiwi', 0.0, 5, ))], ('kiwi', None, ), ('value', None), "{'items': {}, 'coupon': None}", id="c0"),
    pytest.param((), [('add', ('kiwi', 2.5, 10, ))], ('kiwi', 5, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.5, quantity=5)}, 'coupon': None}", id="c1"),
    pytest.param((), [('shipping', ()), ('add', ('apple', 0.0, 5, )), ('discount', ())], ('apple', 5, ), ('value', None), "{'items': {}, 'coupon': None}", id="c2"),
    pytest.param((), [('discount', ()), ('add', ('kiwi', 2.0, 10, ))], ('kiwi', None, ), ('value', None), "{'items': {}, 'coupon': None}", id="c3"),
    pytest.param((), [('add', ('kiwi', 2.5, 100, )), ('total', ())], ('kiwi', 1, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.5, quantity=99)}, 'coupon': None}", id="c4"),
    pytest.param((), [('shipping', ()), ('add', ('kiwi', 2.5, 1, ))], ('kiwi', 1, ), ('value', None), "{'items': {}, 'coupon': None}", id="c5"),
    pytest.param((), [('add', ('apple', 2.5, 2, )), ('subtotal', ()), ('add', ('pear', 1.0, 3, ))], ('pear', 1, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=2.5, quantity=2), 'pear': Item(name='pear', unit_price=1.0, quantity=2)}, 'coupon': None}", id="c6"),
    pytest.param((), [('total', ()), ('add', ('apple', 2.0, 10, ))], ('apple', 3, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=2.0, quantity=7)}, 'coupon': None}", id="c7"),
    pytest.param((), [('discount', ()), ('add', ('apple', 0.0, 100, )), ('shipping', ())], ('apple', 10, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=0.0, quantity=90)}, 'coupon': None}", id="c8"),
    pytest.param((), [('add', ('pear', 0.0, 1, ))], ('pear', 100, ), ('value', None), "{'items': {}, 'coupon': None}", id="c9"),
    pytest.param((), [('add', ('apple', 0.0, 5, )), ('discount', ()), ('subtotal', ())], ('apple', 3, ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=0.0, quantity=2)}, 'coupon': None}", id="c10"),
    pytest.param((), [('apply_coupon', ('SAVE10', )), ('add', ('apple', 2.0, 100, ))], ('apple', None, ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c11"),
    pytest.param((), [('add', ('apple', 2.5, 3, )), ('shipping', ())], ('apple', 10, ), ('value', None), "{'items': {}, 'coupon': None}", id="c12"),
    pytest.param((), [('total', ()), ('add', ('kiwi', 100.0, 1, ))], ('kiwi', None, ), ('value', None), "{'items': {}, 'coupon': None}", id="c13"),
    pytest.param((), [('add', ('kiwi', 10.0, 2, ))], ('kiwi', 2, ), ('value', None), "{'items': {}, 'coupon': None}", id="c14"),
    pytest.param((), [('add', ('kiwi', 2.0, 5, ))], ('kiwi', None, ), ('value', None), "{'items': {}, 'coupon': None}", id="c15"),
    pytest.param((), [('total', ()), ('add', ('kiwi', 1.0, 5, )), ('subtotal', ())], ('kiwi', 3, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=1.0, quantity=2)}, 'coupon': None}", id="c16"),
    pytest.param((), [('add', ('kiwi', 2.5, 10, ))], ('kiwi', 3, ), ('value', None), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.5, quantity=7)}, 'coupon': None}", id="c17"),
    pytest.param((), [('add', ('pear', 0.0, 3, )), ('shipping', ())], ('pear', 2, ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=0.0, quantity=1)}, 'coupon': None}", id="c18"),
    pytest.param((), [('shipping', ()), ('add', ('kiwi', 100.0, 1, ))], ('kiwi', 100, ), ('value', None), "{'items': {}, 'coupon': None}", id="c19"),
    pytest.param((), [('shipping', ()), ('shipping', ()), ('add', ('apple', 2.5, 100, ))], ('apple', 100, ), ('value', None), "{'items': {}, 'coupon': None}", id="c20"),
    pytest.param((), [('add', ('pear', 0.0, 100, ))], ('pear', None, ), ('value', None), "{'items': {}, 'coupon': None}", id="c21"),
])
def test_ShoppingCart_remove_values(ctor, setup, args, expected, state):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.remove(*args)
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
    pytest.param((), [], ('apple', None, ), KeyError, "'apple'", id="c0"),
    pytest.param((), [('total', ())], ('kiwi', 5, ), KeyError, "'kiwi'", id="c1"),
    pytest.param((), [('subtotal', ())], ('apple', 2, ), KeyError, "'apple'", id="c2"),
    pytest.param((), [('subtotal', ()), ('discount', ())], ('pear', 0, ), KeyError, "'pear'", id="c3"),
    pytest.param((), [('shipping', ()), ('subtotal', ()), ('apply_coupon', ('SAVE10', ))], ('kiwi', 3, ), KeyError, "'kiwi'", id="c4"),
    pytest.param((), [('shipping', ())], ('pear', 5, ), KeyError, "'pear'", id="c5"),
    pytest.param((), [], ('apple', 5, ), KeyError, "'apple'", id="c6"),
    pytest.param((), [], ('pear', -1, ), KeyError, "'pear'", id="c7"),
    pytest.param((), [('shipping', ()), ('total', ())], ('apple', 0, ), KeyError, "'apple'", id="c8"),
    pytest.param((), [], ('kiwi', 1, ), KeyError, "'kiwi'", id="c9"),
    pytest.param((), [('total', ()), ('shipping', ()), ('add', ('pear', 1.0, 10, ))], ('kiwi', 5, ), KeyError, "'kiwi'", id="c10"),
    pytest.param((), [('subtotal', ()), ('total', ()), ('total', ())], ('pear', None, ), KeyError, "'pear'", id="c11"),
    pytest.param((), [('total', ()), ('discount', ()), ('apply_coupon', (' SAVE10 ', ))], ('pear', None, ), KeyError, "'pear'", id="c12"),
    pytest.param((), [('subtotal', ()), ('total', ()), ('subtotal', ())], ('apple', 100, ), KeyError, "'apple'", id="c13"),
])
def test_ShoppingCart_remove_raises(ctor, setup, args, exc, message):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    with pytest.raises(exc, match=re.escape(message)):
        obj.remove(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('SAVE10', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c0"),
    pytest.param((), [], ('save20', ), ('value', None), "{'items': {}, 'coupon': 'SAVE20'}", id="c1"),
    pytest.param((), [('shipping', ()), ('shipping', ()), ('discount', ())], (' SAVE10 ', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c2"),
    pytest.param((), [('subtotal', ()), ('total', ())], ('SAVE10', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c3"),
    pytest.param((), [('total', ()), ('subtotal', ()), ('add', ('pear', 1.0, 100, ))], ('SAVE10', ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=1.0, quantity=100)}, 'coupon': 'SAVE10'}", id="c4"),
    pytest.param((), [('add', ('pear', 2.0, 3, ))], (' SAVE10 ', ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=2.0, quantity=3)}, 'coupon': 'SAVE10'}", id="c5"),
    pytest.param((), [('discount', ()), ('total', ()), ('total', ())], ('SAVE10', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c6"),
    pytest.param((), [], (' SAVE10 ', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c7"),
    pytest.param((), [('shipping', ()), ('add', ('pear', 2.0, 5, ))], ('SAVE10', ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=2.0, quantity=5)}, 'coupon': 'SAVE10'}", id="c8"),
    pytest.param((), [('subtotal', ()), ('total', ())], ('save20', ), ('value', None), "{'items': {}, 'coupon': 'SAVE20'}", id="c9"),
    pytest.param((), [('shipping', ()), ('add', ('apple', 1.0, 100, ))], (' SAVE10 ', ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=1.0, quantity=100)}, 'coupon': 'SAVE10'}", id="c10"),
    pytest.param((), [('total', ()), ('discount', ()), ('subtotal', ())], (' SAVE10 ', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c11"),
    pytest.param((), [('shipping', ())], ('save20', ), ('value', None), "{'items': {}, 'coupon': 'SAVE20'}", id="c12"),
    pytest.param((), [('total', ()), ('total', ()), ('subtotal', ())], (' SAVE10 ', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c13"),
    pytest.param((), [('discount', ()), ('subtotal', ())], ('save20', ), ('value', None), "{'items': {}, 'coupon': 'SAVE20'}", id="c14"),
    pytest.param((), [('discount', ()), ('total', ()), ('shipping', ())], (' SAVE10 ', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c15"),
    pytest.param((), [('subtotal', ()), ('shipping', ())], ('SAVE10', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c16"),
    pytest.param((), [('discount', ())], (' SAVE10 ', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c17"),
    pytest.param((), [('total', ())], ('SAVE10', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c18"),
    pytest.param((), [('shipping', ()), ('subtotal', ()), ('total', ())], ('SAVE10', ), ('value', None), "{'items': {}, 'coupon': 'SAVE10'}", id="c19"),
    pytest.param((), [('add', ('pear', 10.0, 10, ))], ('save20', ), ('value', None), "{'items': {'pear': Item(name='pear', unit_price=10.0, quantity=10)}, 'coupon': 'SAVE20'}", id="c20"),
    pytest.param((), [('subtotal', ()), ('add', ('apple', 100.0, 1, ))], ('save20', ), ('value', None), "{'items': {'apple': Item(name='apple', unit_price=100.0, quantity=1)}, 'coupon': 'SAVE20'}", id="c21"),
])
def test_ShoppingCart_apply_coupon_values(ctor, setup, args, expected, state):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.apply_coupon(*args)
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
    pytest.param((), [], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c0"),
    pytest.param((), [('total', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c1"),
    pytest.param((), [('shipping', ()), ('discount', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c2"),
    pytest.param((), [('subtotal', ()), ('add', ('pear', 1.0, 100, )), ('subtotal', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c3"),
    pytest.param((), [('shipping', ()), ('shipping', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c4"),
    pytest.param((), [('shipping', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c5"),
    pytest.param((), [('discount', ())], ('unknown coupon: ', ), ValueError, 'unknown coupon: unknown coupon: ', id="c6"),
    pytest.param((), [], ('unknown coupon: ', ), ValueError, 'unknown coupon: unknown coupon: ', id="c7"),
    pytest.param((), [('total', ()), ('total', ())], ('unknown coupon: ', ), ValueError, 'unknown coupon: unknown coupon: ', id="c8"),
    pytest.param((), [('subtotal', ()), ('discount', ()), ('subtotal', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c9"),
    pytest.param((), [('discount', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c10"),
    pytest.param((), [('shipping', ())], ('unknown coupon: ', ), ValueError, 'unknown coupon: unknown coupon: ', id="c11"),
    pytest.param((), [('total', ()), ('total', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c12"),
    pytest.param((), [('shipping', ()), ('total', ())], ('NOPE', ), ValueError, 'unknown coupon: NOPE', id="c13"),
])
def test_ShoppingCart_apply_coupon_raises(ctor, setup, args, exc, message):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    with pytest.raises(exc, match=re.escape(message)):
        obj.apply_coupon(*args)

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c0"),
    pytest.param((), [('add', ('kiwi', 10.0, 100, )), ('shipping', ()), ('discount', ())], (), ('value', 1000.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=10.0, quantity=100)}, 'coupon': None}", id="c1"),
    pytest.param((), [('add', ('pear', 10.0, 10, )), ('shipping', ()), ('apply_coupon', ('SAVE10', ))], (), ('value', 100.0), "{'items': {'pear': Item(name='pear', unit_price=10.0, quantity=10)}, 'coupon': 'SAVE10'}", id="c2"),
    pytest.param((), [('apply_coupon', ('save20', ))], (), ('value', 0), "{'items': {}, 'coupon': 'SAVE20'}", id="c3"),
    pytest.param((), [('add', ('pear', 0.0, 1, ))], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=0.0, quantity=1)}, 'coupon': None}", id="c4"),
    pytest.param((), [('discount', ()), ('total', ()), ('total', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c5"),
    pytest.param((), [('discount', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c6"),
    pytest.param((), [('apply_coupon', (' SAVE10 ', )), ('shipping', ()), ('add', ('apple', 0.0, 3, ))], (), ('value', 0.0), "{'items': {'apple': Item(name='apple', unit_price=0.0, quantity=3)}, 'coupon': 'SAVE10'}", id="c7"),
    pytest.param((), [('apply_coupon', (' SAVE10 ', )), ('discount', ()), ('total', ())], (), ('value', 0), "{'items': {}, 'coupon': 'SAVE10'}", id="c8"),
    pytest.param((), [('total', ()), ('total', ()), ('shipping', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c9"),
    pytest.param((), [('total', ()), ('discount', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c10"),
    pytest.param((), [('total', ()), ('shipping', ()), ('total', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c11"),
    pytest.param((), [('shipping', ()), ('shipping', ()), ('shipping', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c12"),
    pytest.param((), [('discount', ()), ('total', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c13"),
    pytest.param((), [('total', ()), ('apply_coupon', (' SAVE10 ', ))], (), ('value', 0), "{'items': {}, 'coupon': 'SAVE10'}", id="c14"),
    pytest.param((), [('discount', ()), ('total', ()), ('add', ('apple', 2.0, 1, ))], (), ('value', 2.0), "{'items': {'apple': Item(name='apple', unit_price=2.0, quantity=1)}, 'coupon': None}", id="c15"),
    pytest.param((), [('add', ('pear', 1.0, 100, ))], (), ('value', 100.0), "{'items': {'pear': Item(name='pear', unit_price=1.0, quantity=100)}, 'coupon': None}", id="c16"),
    pytest.param((), [('total', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c17"),
    pytest.param((), [('shipping', ()), ('discount', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c18"),
    pytest.param((), [('shipping', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c19"),
    pytest.param((), [('add', ('kiwi', 0.0, 3, ))], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=0.0, quantity=3)}, 'coupon': None}", id="c20"),
    pytest.param((), [('add', ('apple', 100.0, 5, ))], (), ('value', 500.0), "{'items': {'apple': Item(name='apple', unit_price=100.0, quantity=5)}, 'coupon': None}", id="c21"),
    pytest.param((), [('total', ()), ('add', ('kiwi', 2.5, 5, )), ('apply_coupon', ('save20', ))], (), ('value', 12.5), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.5, quantity=5)}, 'coupon': 'SAVE20'}", id="c22"),
    pytest.param((), [('add', ('kiwi', 2.5, 10, )), ('apply_coupon', ('SAVE10', ))], (), ('value', 25.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.5, quantity=10)}, 'coupon': 'SAVE10'}", id="c23"),
    pytest.param((), [('apply_coupon', ('SAVE10', )), ('shipping', ())], (), ('value', 0), "{'items': {}, 'coupon': 'SAVE10'}", id="c24"),
    pytest.param((), [('shipping', ()), ('add', ('kiwi', 0.0, 5, )), ('shipping', ())], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=0.0, quantity=5)}, 'coupon': None}", id="c25"),
    pytest.param((), [('shipping', ()), ('shipping', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c26"),
    pytest.param((), [('total', ()), ('shipping', ()), ('shipping', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c27"),
    pytest.param((), [('shipping', ()), ('add', ('pear', 10.0, 2, ))], (), ('value', 20.0), "{'items': {'pear': Item(name='pear', unit_price=10.0, quantity=2)}, 'coupon': None}", id="c28"),
    pytest.param((), [('discount', ()), ('discount', ())], (), ('value', 0), "{'items': {}, 'coupon': None}", id="c29"),
    pytest.param((), [('add', ('apple', 1.0, 3, )), ('total', ())], (), ('value', 3.0), "{'items': {'apple': Item(name='apple', unit_price=1.0, quantity=3)}, 'coupon': None}", id="c30"),
    pytest.param((), [('add', ('pear', 0.0, 100, ))], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=0.0, quantity=100)}, 'coupon': None}", id="c31"),
    pytest.param((), [('shipping', ()), ('add', ('pear', 100.0, 1, )), ('discount', ())], (), ('value', 100.0), "{'items': {'pear': Item(name='pear', unit_price=100.0, quantity=1)}, 'coupon': None}", id="c32"),
    pytest.param((), [('apply_coupon', (' SAVE10 ', )), ('add', ('kiwi', 100.0, 3, ))], (), ('value', 300.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=100.0, quantity=3)}, 'coupon': 'SAVE10'}", id="c33"),
    pytest.param((), [('shipping', ()), ('apply_coupon', (' SAVE10 ', ))], (), ('value', 0), "{'items': {}, 'coupon': 'SAVE10'}", id="c34"),
    pytest.param((), [('add', ('kiwi', 2.0, 100, )), ('add', ('apple', 10.0, 1, ))], (), ('value', 210.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.0, quantity=100), 'apple': Item(name='apple', unit_price=10.0, quantity=1)}, 'coupon': None}", id="c35"),
])
def test_ShoppingCart_subtotal_values(ctor, setup, args, expected, state):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.subtotal(*args)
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
    pytest.param((), [], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c0"),
    pytest.param((), [('shipping', ()), ('apply_coupon', (' SAVE10 ', )), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c1"),
    pytest.param((), [('add', ('apple', 10.0, 10, )), ('total', ())], (), ('value', 5.0), "{'items': {'apple': Item(name='apple', unit_price=10.0, quantity=10)}, 'coupon': None}", id="c2"),
    pytest.param((), [('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c3"),
    pytest.param((), [('total', ()), ('apply_coupon', (' SAVE10 ', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c4"),
    pytest.param((), [('subtotal', ()), ('add', ('apple', 2.0, 10, ))], (), ('value', 0.0), "{'items': {'apple': Item(name='apple', unit_price=2.0, quantity=10)}, 'coupon': None}", id="c5"),
    pytest.param((), [('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c6"),
    pytest.param((), [('add', ('kiwi', 100.0, 5, )), ('subtotal', ())], (), ('value', 50.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=100.0, quantity=5)}, 'coupon': None}", id="c7"),
    pytest.param((), [('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c8"),
    pytest.param((), [('shipping', ()), ('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c9"),
    pytest.param((), [('total', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c10"),
    pytest.param((), [('add', ('apple', 10.0, 3, ))], (), ('value', 0.0), "{'items': {'apple': Item(name='apple', unit_price=10.0, quantity=3)}, 'coupon': None}", id="c11"),
    pytest.param((), [('shipping', ()), ('apply_coupon', (' SAVE10 ', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c12"),
    pytest.param((), [('add', ('pear', 100.0, 5, ))], (), ('value', 50.0), "{'items': {'pear': Item(name='pear', unit_price=100.0, quantity=5)}, 'coupon': None}", id="c13"),
    pytest.param((), [('shipping', ()), ('add', ('apple', 100.0, 1, ))], (), ('value', 5.0), "{'items': {'apple': Item(name='apple', unit_price=100.0, quantity=1)}, 'coupon': None}", id="c14"),
    pytest.param((), [('apply_coupon', ('SAVE10', )), ('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c15"),
    pytest.param((), [('total', ()), ('apply_coupon', ('SAVE10', )), ('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c16"),
    pytest.param((), [('apply_coupon', (' SAVE10 ', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c17"),
    pytest.param((), [('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c18"),
    pytest.param((), [('add', ('apple', 100.0, 3, ))], (), ('value', 30.0), "{'items': {'apple': Item(name='apple', unit_price=100.0, quantity=3)}, 'coupon': None}", id="c19"),
    pytest.param((), [('add', ('kiwi', 10.0, 1, )), ('subtotal', ())], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=10.0, quantity=1)}, 'coupon': None}", id="c20"),
    pytest.param((), [('shipping', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c21"),
    pytest.param((), [('subtotal', ()), ('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c22"),
    pytest.param((), [('total', ()), ('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c23"),
    pytest.param((), [('add', ('pear', 2.5, 3, )), ('subtotal', ())], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=2.5, quantity=3)}, 'coupon': None}", id="c24"),
    pytest.param((), [('add', ('kiwi', 1.0, 10, )), ('shipping', ()), ('add', ('apple', 10.0, 2, ))], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=1.0, quantity=10), 'apple': Item(name='apple', unit_price=10.0, quantity=2)}, 'coupon': None}", id="c25"),
    pytest.param((), [('add', ('apple', 2.5, 1, ))], (), ('value', 0.0), "{'items': {'apple': Item(name='apple', unit_price=2.5, quantity=1)}, 'coupon': None}", id="c26"),
    pytest.param((), [('shipping', ()), ('subtotal', ()), ('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c27"),
    pytest.param((), [('add', ('pear', 10.0, 100, ))], (), ('value', 100.0), "{'items': {'pear': Item(name='pear', unit_price=10.0, quantity=100)}, 'coupon': None}", id="c28"),
    pytest.param((), [('shipping', ()), ('shipping', ()), ('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c29"),
    pytest.param((), [('shipping', ()), ('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c30"),
    pytest.param((), [('subtotal', ()), ('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c31"),
    pytest.param((), [('add', ('apple', 1.0, 5, )), ('total', ()), ('total', ())], (), ('value', 0.0), "{'items': {'apple': Item(name='apple', unit_price=1.0, quantity=5)}, 'coupon': None}", id="c32"),
    pytest.param((), [('subtotal', ()), ('apply_coupon', ('save20', )), ('add', ('apple', 2.0, 2, ))], (), ('value', 0.8), "{'items': {'apple': Item(name='apple', unit_price=2.0, quantity=2)}, 'coupon': 'SAVE20'}", id="c33"),
    pytest.param((), [('apply_coupon', ('save20', )), ('apply_coupon', ('save20', )), ('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE20'}", id="c34"),
    pytest.param((), [('add', ('kiwi', 2.5, 10, )), ('subtotal', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.5, quantity=10)}, 'coupon': None}", id="c35"),
])
def test_ShoppingCart_discount_values(ctor, setup, args, expected, state):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.discount(*args)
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
    pytest.param((), [], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c0"),
    pytest.param((), [('add', ('apple', 2.0, 1, )), ('subtotal', ())], (), ('value', 5.99), "{'items': {'apple': Item(name='apple', unit_price=2.0, quantity=1)}, 'coupon': None}", id="c1"),
    pytest.param((), [('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c2"),
    pytest.param((), [('apply_coupon', (' SAVE10 ', )), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c3"),
    pytest.param((), [('add', ('pear', 10.0, 1, ))], (), ('value', 5.99), "{'items': {'pear': Item(name='pear', unit_price=10.0, quantity=1)}, 'coupon': None}", id="c4"),
    pytest.param((), [('total', ()), ('add', ('apple', 100.0, 1, ))], (), ('value', 0.0), "{'items': {'apple': Item(name='apple', unit_price=100.0, quantity=1)}, 'coupon': None}", id="c5"),
    pytest.param((), [('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c6"),
    pytest.param((), [('add', ('pear', 2.0, 1, ))], (), ('value', 5.99), "{'items': {'pear': Item(name='pear', unit_price=2.0, quantity=1)}, 'coupon': None}", id="c7"),
    pytest.param((), [('add', ('pear', 1.0, 100, ))], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=1.0, quantity=100)}, 'coupon': None}", id="c8"),
    pytest.param((), [('total', ()), ('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c9"),
    pytest.param((), [('add', ('kiwi', 0.0, 1, )), ('apply_coupon', (' SAVE10 ', )), ('total', ())], (), ('value', 5.99), "{'items': {'kiwi': Item(name='kiwi', unit_price=0.0, quantity=1)}, 'coupon': 'SAVE10'}", id="c10"),
    pytest.param((), [('discount', ()), ('add', ('kiwi', 100.0, 100, ))], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=100.0, quantity=100)}, 'coupon': None}", id="c11"),
    pytest.param((), [('add', ('pear', 1.0, 2, )), ('subtotal', ()), ('subtotal', ())], (), ('value', 5.99), "{'items': {'pear': Item(name='pear', unit_price=1.0, quantity=2)}, 'coupon': None}", id="c12"),
    pytest.param((), [('apply_coupon', ('save20', )), ('discount', ()), ('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c13"),
    pytest.param((), [('subtotal', ()), ('apply_coupon', ('save20', )), ('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE20'}", id="c14"),
    pytest.param((), [('add', ('kiwi', 100.0, 2, ))], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=100.0, quantity=2)}, 'coupon': None}", id="c15"),
    pytest.param((), [('discount', ()), ('total', ()), ('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c16"),
    pytest.param((), [('discount', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c17"),
    pytest.param((), [('total', ()), ('apply_coupon', ('SAVE10', )), ('apply_coupon', ('save20', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE20'}", id="c18"),
    pytest.param((), [('add', ('pear', 100.0, 2, )), ('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=100.0, quantity=2)}, 'coupon': 'SAVE10'}", id="c19"),
    pytest.param((), [('add', ('pear', 100.0, 1, )), ('add', ('apple', 10.0, 100, ))], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=100.0, quantity=1), 'apple': Item(name='apple', unit_price=10.0, quantity=100)}, 'coupon': None}", id="c20"),
    pytest.param((), [('total', ()), ('apply_coupon', ('SAVE10', )), ('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c21"),
    pytest.param((), [('add', ('pear', 100.0, 100, )), ('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=100.0, quantity=100)}, 'coupon': 'SAVE10'}", id="c22"),
    pytest.param((), [('add', ('apple', 0.0, 100, )), ('discount', ()), ('discount', ())], (), ('value', 5.99), "{'items': {'apple': Item(name='apple', unit_price=0.0, quantity=100)}, 'coupon': None}", id="c23"),
    pytest.param((), [('subtotal', ()), ('total', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c24"),
    pytest.param((), [('add', ('apple', 100.0, 2, ))], (), ('value', 0.0), "{'items': {'apple': Item(name='apple', unit_price=100.0, quantity=2)}, 'coupon': None}", id="c25"),
    pytest.param((), [('discount', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c26"),
    pytest.param((), [('subtotal', ()), ('discount', ()), ('discount', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c27"),
    pytest.param((), [('subtotal', ()), ('subtotal', ()), ('add', ('pear', 100.0, 5, ))], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=100.0, quantity=5)}, 'coupon': None}", id="c28"),
    pytest.param((), [('subtotal', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c29"),
    pytest.param((), [('total', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c30"),
    pytest.param((), [('add', ('pear', 2.0, 100, )), ('subtotal', ())], (), ('value', 0.0), "{'items': {'pear': Item(name='pear', unit_price=2.0, quantity=100)}, 'coupon': None}", id="c31"),
    pytest.param((), [('subtotal', ()), ('discount', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c32"),
    pytest.param((), [('discount', ()), ('add', ('kiwi', 2.0, 100, )), ('apply_coupon', ('save20', ))], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.0, quantity=100)}, 'coupon': 'SAVE20'}", id="c33"),
    pytest.param((), [('add', ('kiwi', 10.0, 10, ))], (), ('value', 0.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=10.0, quantity=10)}, 'coupon': None}", id="c34"),
    pytest.param((), [('subtotal', ()), ('total', ()), ('discount', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c35"),
])
def test_ShoppingCart_shipping_values(ctor, setup, args, expected, state):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.shipping(*args)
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
    pytest.param((), [], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c0"),
    pytest.param((), [('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c1"),
    pytest.param((), [('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c2"),
    pytest.param((), [('add', ('kiwi', 0.0, 2, )), ('subtotal', ()), ('discount', ())], (), ('value', 5.99), "{'items': {'kiwi': Item(name='kiwi', unit_price=0.0, quantity=2)}, 'coupon': None}", id="c3"),
    pytest.param((), [('add', ('apple', 0.0, 10, )), ('discount', ()), ('discount', ())], (), ('value', 5.99), "{'items': {'apple': Item(name='apple', unit_price=0.0, quantity=10)}, 'coupon': None}", id="c4"),
    pytest.param((), [('discount', ()), ('add', ('kiwi', 2.0, 3, ))], (), ('value', 11.99), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.0, quantity=3)}, 'coupon': None}", id="c5"),
    pytest.param((), [('shipping', ()), ('add', ('pear', 1.0, 1, )), ('add', ('apple', 1.0, 10, ))], (), ('value', 16.99), "{'items': {'pear': Item(name='pear', unit_price=1.0, quantity=1), 'apple': Item(name='apple', unit_price=1.0, quantity=10)}, 'coupon': None}", id="c6"),
    pytest.param((), [('discount', ()), ('apply_coupon', ('save20', )), ('add', ('kiwi', 1.0, 100, ))], (), ('value', 76.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=1.0, quantity=100)}, 'coupon': 'SAVE20'}", id="c7"),
    pytest.param((), [('shipping', ()), ('apply_coupon', ('SAVE10', )), ('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c8"),
    pytest.param((), [('add', ('pear', 2.5, 5, ))], (), ('value', 18.49), "{'items': {'pear': Item(name='pear', unit_price=2.5, quantity=5)}, 'coupon': None}", id="c9"),
    pytest.param((), [('add', ('pear', 100.0, 2, )), ('add', ('apple', 2.5, 3, )), ('remove', ('pear', 10, ))], (), ('value', 13.49), "{'items': {'apple': Item(name='apple', unit_price=2.5, quantity=3)}, 'coupon': None}", id="c10"),
    pytest.param((), [('apply_coupon', ('save20', )), ('shipping', ()), ('discount', ())], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE20'}", id="c11"),
    pytest.param((), [('apply_coupon', (' SAVE10 ', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c12"),
    pytest.param((), [('discount', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c13"),
    pytest.param((), [('add', ('apple', 1.0, 5, )), ('add', ('kiwi', 0.0, 2, ))], (), ('value', 10.99), "{'items': {'apple': Item(name='apple', unit_price=1.0, quantity=5), 'kiwi': Item(name='kiwi', unit_price=0.0, quantity=2)}, 'coupon': None}", id="c14"),
    pytest.param((), [('apply_coupon', ('save20', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE20'}", id="c15"),
    pytest.param((), [('discount', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c16"),
    pytest.param((), [('subtotal', ()), ('add', ('kiwi', 100.0, 100, )), ('discount', ())], (), ('value', 9000.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=100.0, quantity=100)}, 'coupon': None}", id="c17"),
    pytest.param((), [('discount', ()), ('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c18"),
    pytest.param((), [('shipping', ()), ('apply_coupon', ('save20', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE20'}", id="c19"),
    pytest.param((), [('discount', ()), ('add', ('kiwi', 2.0, 100, ))], (), ('value', 180.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=2.0, quantity=100)}, 'coupon': None}", id="c20"),
    pytest.param((), [('apply_coupon', ('save20', )), ('add', ('kiwi', 100.0, 100, ))], (), ('value', 7200.0), "{'items': {'kiwi': Item(name='kiwi', unit_price=100.0, quantity=100)}, 'coupon': 'SAVE20'}", id="c21"),
    pytest.param((), [('add', ('pear', 1.0, 2, )), ('apply_coupon', ('save20', ))], (), ('value', 7.59), "{'items': {'pear': Item(name='pear', unit_price=1.0, quantity=2)}, 'coupon': 'SAVE20'}", id="c22"),
    pytest.param((), [('subtotal', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c23"),
    pytest.param((), [('apply_coupon', ('save20', )), ('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), "{'items': {}, 'coupon': 'SAVE10'}", id="c24"),
    pytest.param((), [('add', ('pear', 0.0, 3, ))], (), ('value', 5.99), "{'items': {'pear': Item(name='pear', unit_price=0.0, quantity=3)}, 'coupon': None}", id="c25"),
    pytest.param((), [('apply_coupon', ('save20', )), ('shipping', ()), ('add', ('apple', 2.0, 100, ))], (), ('value', 144.0), "{'items': {'apple': Item(name='apple', unit_price=2.0, quantity=100)}, 'coupon': 'SAVE20'}", id="c26"),
    pytest.param((), [('shipping', ()), ('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c27"),
    pytest.param((), [('shipping', ()), ('shipping', ()), ('discount', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c28"),
    pytest.param((), [('subtotal', ()), ('discount', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c29"),
    pytest.param((), [('add', ('apple', 2.0, 100, )), ('shipping', ())], (), ('value', 180.0), "{'items': {'apple': Item(name='apple', unit_price=2.0, quantity=100)}, 'coupon': None}", id="c30"),
    pytest.param((), [('add', ('apple', 1.0, 1, ))], (), ('value', 6.99), "{'items': {'apple': Item(name='apple', unit_price=1.0, quantity=1)}, 'coupon': None}", id="c31"),
    pytest.param((), [('shipping', ()), ('discount', ()), ('subtotal', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c32"),
    pytest.param((), [('discount', ()), ('add', ('apple', 100.0, 100, ))], (), ('value', 9000.0), "{'items': {'apple': Item(name='apple', unit_price=100.0, quantity=100)}, 'coupon': None}", id="c33"),
    pytest.param((), [('add', ('apple', 1.0, 10, ))], (), ('value', 15.99), "{'items': {'apple': Item(name='apple', unit_price=1.0, quantity=10)}, 'coupon': None}", id="c34"),
    pytest.param((), [('subtotal', ()), ('shipping', ())], (), ('value', 0.0), "{'items': {}, 'coupon': None}", id="c35"),
])
def test_ShoppingCart_total_values(ctor, setup, args, expected, state):
    obj = ShoppingCart(*ctor)
    for name, a in setup:
        getattr(obj, name)(*a)
    result = obj.total(*args)
    kind, want = expected
    if kind == 'value':
        assert result == want
    elif kind == 'repr':
        assert repr(result) == want
    elif kind == 'type':
        assert type(result).__name__ == want
    if state is not None:
        assert repr(vars(obj)) == state
