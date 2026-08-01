"""Ordinary tests for ordinary behaviour. Every kit needs some.

Note what is *not* tested here: no test asserts on wording, on the order of
keys in a dict, or on how a table happens to be spaced. Those are decisions,
not requirements, and a test that pins a decision turns every future
improvement into a chore.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

import bausatz as bz
from bausatz.orders import Order

PAID = Order(order_id="1", customer="Gruber", country="AT", amount=100.0, currency="EUR", status="paid")
CANCELLED = Order(order_id="2", customer="Nord", country="DE", amount=200.0, currency="EUR", status="cancelled")
DOLLARS = Order(order_id="3", customer="West", country="US", amount=100.0, currency="USD", status="paid")


def test_drop_cancelled_keeps_the_rest() -> None:
    assert bz.DropCancelled().apply([PAID, CANCELLED]) == [PAID]


def test_only_country_filters() -> None:
    assert bz.OnlyCountry(code="AT").apply([PAID, CANCELLED]) == [PAID]


def test_to_euro_converts_and_relabels() -> None:
    [converted] = bz.ToEuro(rates={"USD": 0.5}).apply([DOLLARS])
    assert converted.amount == 50.0
    assert converted.currency == "EUR"


def test_add_vat_raises_the_amount() -> None:
    [with_vat] = bz.AddVat(percent=20).apply([PAID])
    assert with_vat.amount == 120.0


def test_the_source_order_is_untouched() -> None:
    """Bricks return new orders; they never edit the ones handed to them."""
    bz.AddVat(percent=20).apply([PAID])
    assert PAID.amount == 100.0


def test_totals_group_by_customer() -> None:
    same_customer = PAID.model_copy(update={"order_id": "9"})
    [total] = bz.TotalPerCustomer().apply([PAID, same_customer])
    assert total.orders == 2
    assert total.total_eur == 200.0


def test_top_customers_keeps_the_biggest() -> None:
    totals = bz.TotalPerCustomer().apply([PAID, DOLLARS])
    assert len(bz.TopCustomers(n=1).apply(totals)) == 1


def test_a_bad_row_is_rejected_at_the_edge() -> None:
    """The parser is the only place that has to be suspicious."""
    with pytest.raises(ValidationError):
        Order(order_id="4", customer="X", country="AUT", amount=1, currency="EUR", status="paid")  # pyright: ignore[reportArgumentType]

    with pytest.raises(ValidationError):
        Order(order_id="5", customer="X", country="AT", amount=-1, currency="EUR", status="paid")

    with pytest.raises(ValidationError):
        Order(order_id="6", customer="X", country="AT", amount=1, currency="EUR", status="payed")  # pyright: ignore[reportArgumentType]


def test_loading_the_shipped_data() -> None:
    orders = bz.LoadOrders(path="data/orders.csv").run()
    assert len(orders) == 20
    assert {o.currency for o in orders} == {"EUR", "USD", "CHF"}


def test_the_whole_build_runs() -> None:
    report = (
        bz.LoadOrders(path="data/orders.csv")
        | bz.DropCancelled()
        | bz.ToEuro()
        | bz.TotalPerCustomer()
        | bz.AsTable()
    )
    assert "Westcoast Supply" in report.run()
