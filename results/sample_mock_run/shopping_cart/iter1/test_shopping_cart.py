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
