"""The catalogue registers bricks that did not exist when it was written."""

from __future__ import annotations

import bausatz as bz


def test_the_starter_set_is_listed() -> None:
    names = {p.name for p in bz.catalog()}
    assert {"LoadOrders", "DropCancelled", "AddVat", "AsTable"} <= names


def test_plumbing_is_not_listed() -> None:
    """`Stack` is how bricks hold together, not a brick you build with."""
    assert "Stack" not in {p.name for p in bz.catalog()}


def test_defining_a_brick_adds_it_to_the_catalogue() -> None:
    """No registration call, no manifest, no edit to a central list."""
    before = {p.name for p in bz.catalog()}

    class ShoutTheNames(bz.Brick[list[bz.Order], list[bz.Order]]):
        """Uppercases every customer name."""

        def apply(self, orders: list[bz.Order], /) -> list[bz.Order]:
            return [o.model_copy(update={"customer": o.customer.upper()}) for o in orders]

    after = {p.name for p in bz.catalog()}
    assert after - before == {"ShoutTheNames"}
    assert ShoutTheNames().apply([]) == []

    [entry] = [p for p in bz.catalog() if p.name == "ShoutTheNames"]
    assert entry.takes == "list[Order]"
    assert entry.gives == "list[Order]"
    assert entry.about == "Uppercases every customer name."


def test_studs_are_read_off_the_class() -> None:
    assert bz.studs_of(bz.LoadOrders) == ("nothing", "list[Order]")
    assert bz.studs_of(bz.AsTable) == ("list[CustomerTotal]", "str")


def test_a_stack_reports_its_outer_studs() -> None:
    """A row of bricks has the first brick's input and the last one's output."""
    build = bz.LoadOrders(path="data/orders.csv") | bz.TotalPerCustomer() | bz.AsTable()
    assert bz.studs_of(build) == ("nothing", "str")


def test_the_blueprint_draws_every_brick() -> None:
    build = bz.DropCancelled() | bz.ToEuro() | bz.TotalPerCustomer()
    drawing = build.blueprint()
    assert "DropCancelled" in drawing
    assert "ToEuro" in drawing
    assert "TotalPerCustomer" in drawing
