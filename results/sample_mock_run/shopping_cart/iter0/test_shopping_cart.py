"""Tests générés par le moteur heuristique « mock » (pas un LLM)."""
import re

import pytest

from shopping_cart import (
    Item,
    ShoppingCart,
)


@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('apple', 0.0, 1, ), ('value', None), None, id="c0"),
    pytest.param((), [], ('apple', 100.0, 5, ), ('value', None), None, id="c1"),
    pytest.param((), [], ('apple', 1.0, 2, ), ('value', None), None, id="c2"),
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
    pytest.param(('apple', 1.0, 1, ), [], (), ('value', 1.0), None, id="c0"),
    pytest.param(('kiwi', -1.0, 5, ), [], (), ('value', -5.0), None, id="c1"),
    pytest.param(('kiwi', -1.0, 3, ), [], (), ('value', -3.0), None, id="c2"),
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
    pytest.param((), [], (), ('value', None), None, id="c0"),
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
    pytest.param((), [], ('apple', 0.0, 1, ), ('value', None), None, id="c0"),
    pytest.param((), [('discount', ()), ('shipping', ())], ('apple', 10.0, 2, ), ('value', None), None, id="c1"),
    pytest.param((), [('apply_coupon', ('SAVE10', ))], ('pear', 10.0, 3, ), ('value', None), None, id="c2"),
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

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], ('SAVE10', ), ('value', None), None, id="c0"),
    pytest.param((), [], ('save20', ), ('value', None), None, id="c1"),
    pytest.param((), [('shipping', ()), ('shipping', ()), ('discount', ())], (' SAVE10 ', ), ('value', None), None, id="c2"),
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

@pytest.mark.parametrize("ctor, setup, args, expected, state", [
    pytest.param((), [], (), ('value', 0), None, id="c0"),
    pytest.param((), [('add', ('kiwi', 10.0, 100, )), ('shipping', ()), ('discount', ())], (), ('value', 1000.0), None, id="c1"),
    pytest.param((), [('add', ('pear', 10.0, 10, )), ('shipping', ()), ('apply_coupon', ('SAVE10', ))], (), ('value', 100.0), None, id="c2"),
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
    pytest.param((), [], (), ('value', 0.0), None, id="c0"),
    pytest.param((), [('shipping', ()), ('apply_coupon', (' SAVE10 ', )), ('subtotal', ())], (), ('value', 0.0), None, id="c1"),
    pytest.param((), [('add', ('apple', 10.0, 10, )), ('total', ())], (), ('value', 5.0), None, id="c2"),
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
    pytest.param((), [], (), ('value', 0.0), None, id="c0"),
    pytest.param((), [('add', ('apple', 2.0, 1, )), ('subtotal', ())], (), ('value', 5.99), None, id="c1"),
    pytest.param((), [('subtotal', ())], (), ('value', 0.0), None, id="c2"),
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
    pytest.param((), [], (), ('value', 0.0), None, id="c0"),
    pytest.param((), [('subtotal', ())], (), ('value', 0.0), None, id="c1"),
    pytest.param((), [('apply_coupon', ('SAVE10', ))], (), ('value', 0.0), None, id="c2"),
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
