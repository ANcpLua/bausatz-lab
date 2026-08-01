"""Laws — the tests that are true for inputs nobody has thought of yet.

A normal test checks an answer. A law checks a *relationship*, and holds for
every brick, forever. When a law breaks, the design broke, not the arithmetic.

If these three pass, snapping is a monoid. You do not need that word. You do
need the thing it names: an operation you can regroup freely, plus a do-nothing
value that never disturbs anything. That is exactly why LEGO works, and exactly
why you can hand someone a sub-assembly without explaining it.
"""

from __future__ import annotations

import bausatz as bz
from bausatz.orders import Order

ORDERS = [
    Order(order_id="1", customer="Gruber", country="AT", amount=100.0, currency="EUR", status="paid"),
    Order(order_id="2", customer="Nord", country="DE", amount=200.0, currency="EUR", status="cancelled"),
    Order(order_id="3", customer="Gruber", country="AT", amount=50.0, currency="USD", status="paid"),
]


def test_snapping_is_associative() -> None:
    """(a | b) | c behaves exactly like a | (b | c).

    This is why you can pre-assemble a sub-stack and hand it to someone else.
    Grouping is your convenience, never the machine's business.
    """
    a, b, c = bz.DropCancelled(), bz.ToEuro(), bz.AddVat(percent=20)

    left = (a | b) | c
    right = a | (b | c)

    assert left.apply(ORDERS) == right.apply(ORDERS)


def test_passthrough_changes_nothing() -> None:
    """a | Passthrough() behaves exactly like a. So does Passthrough() | a.

    A do-nothing brick is what lets you write code that snaps *some* bricks in
    without an `if` around every seam: when there is nothing to add, add
    nothing — as a value, not as a special case.
    """
    a = bz.DropCancelled()
    nothing = bz.Passthrough[list[Order]]()

    assert (a | nothing).apply(ORDERS) == a.apply(ORDERS)
    assert (nothing | a).apply(ORDERS) == a.apply(ORDERS)


def test_a_stack_is_flat() -> None:
    """Grouping does not survive into the booklet, because it never mattered.

    Snapping stacks together gives one flat row of bricks, not a tree of stacks
    remembering how you happened to type them.
    """
    a, b, c = bz.DropCancelled(), bz.ToEuro(), bz.AddVat()

    assert ((a | b) | c).instructions() == (a | (b | c)).instructions()


def test_bricks_are_frozen() -> None:
    """A brick cannot change after it is made, so its booklet cannot go stale."""
    import pytest
    from pydantic import ValidationError

    vat = bz.AddVat(percent=20)
    with pytest.raises(ValidationError):
        vat.percent = 99  # pyright: ignore[reportAttributeAccessIssue]
