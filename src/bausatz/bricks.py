"""The starter set — the bricks that come in the box.

Read three of these and you can write your own. Every single one is the same
shape: declare the studs, declare the knobs, implement `apply`. There is no
fourth thing. That sameness is not laziness, it is the product.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from .brick import Brick
from .orders import CustomerTotal, Order

__all__ = [
    "LoadOrders",
    "DropCancelled",
    "OnlyCountry",
    "ToEuro",
    "AddVat",
    "TotalPerCustomer",
    "TopCustomers",
    "AsTable",
    "AsMarkdown",
    "SaveAs",
]


# ---------------------------------------------------------------- sources ---


class LoadOrders(Brick[None, list[Order]]):
    """Reads the webshop export off disk."""

    path: str

    def apply(self, value: None, /) -> list[Order]:
        with Path(self.path).open(newline="", encoding="utf-8") as handle:
            # `model_validate` is the important line: every row is checked here,
            # at the edge, where the outside world becomes your program. A bad
            # row fails now — naming the field, the value and the rule — instead
            # of six bricks later as "unsupported operand type for *".
            return [Order.model_validate(row) for row in csv.DictReader(handle)]


# ------------------------------------------------------------- filtering ---


class DropCancelled(Brick[list[Order], list[Order]]):
    """Throws away cancelled orders."""

    def apply(self, orders: list[Order], /) -> list[Order]:
        return [o for o in orders if o.status != "cancelled"]


class OnlyCountry(Brick[list[Order], list[Order]]):
    """Keeps orders from one country."""

    code: str

    def apply(self, orders: list[Order], /) -> list[Order]:
        return [o for o in orders if o.country == self.code]


# -------------------------------------------------------------- changing ---


class ToEuro(Brick[list[Order], list[Order]]):
    """Converts every order into euros."""

    rates: dict[str, float] = {"EUR": 1.0, "USD": 0.92, "CHF": 1.06}

    def apply(self, orders: list[Order], /) -> list[Order]:
        return [
            # `model_copy(update=...)` instead of `o.amount = ...` — orders are
            # frozen too. You get a new order; the old one is still valid.
            o.model_copy(update={"amount": round(o.amount * self.rates[o.currency], 2), "currency": "EUR"})
            for o in orders
        ]


class AddVat(Brick[list[Order], list[Order]]):
    """Adds VAT to every order."""

    percent: float = 20.0

    def apply(self, orders: list[Order], /) -> list[Order]:
        factor = 1 + self.percent / 100
        return [o.model_copy(update={"amount": round(o.amount * factor, 2)}) for o in orders]


# ------------------------------------------------------------ summarising ---


class TotalPerCustomer(Brick[list[Order], list[CustomerTotal]]):
    """Rolls orders up per customer.

    Note the studs change shape here: orders go in, customer totals come out.
    Everything after this brick works on totals, and the type checker will hold
    you to that.
    """

    def apply(self, orders: list[Order], /) -> list[CustomerTotal]:
        count: dict[str, int] = defaultdict(int)
        total: dict[str, float] = defaultdict(float)
        for o in orders:
            count[o.customer] += 1
            total[o.customer] += o.amount
        return [
            CustomerTotal(customer=name, orders=count[name], total_eur=round(total[name], 2))
            for name in sorted(total, key=lambda n: -total[n])
        ]


class TopCustomers(Brick[list[CustomerTotal], list[CustomerTotal]]):
    """Keeps only the biggest customers."""

    n: int = 5

    def apply(self, totals: list[CustomerTotal], /) -> list[CustomerTotal]:
        return sorted(totals, key=lambda t: -t.total_eur)[: self.n]


# -------------------------------------------------------------- rendering ---


class AsTable(Brick[list[CustomerTotal], str]):
    """Draws the totals as a plain text table."""

    def apply(self, totals: list[CustomerTotal], /) -> str:
        if not totals:
            return "(nothing to show)"
        width = max(len(t.customer) for t in totals)
        head = f"{'CUSTOMER'.ljust(width)}  ORDERS  TOTAL EUR"
        rule = f"{'-' * width}  ------  ---------"
        rows = [
            f"{t.customer.ljust(width)}  {str(t.orders).rjust(6)}  {t.total_eur:>9,.2f}"
            for t in totals
        ]
        return "\n".join([head, rule, *rows])


class AsMarkdown(Brick[list[CustomerTotal], str]):
    """Draws the totals as a Markdown table, for pasting into a report."""

    def apply(self, totals: list[CustomerTotal], /) -> str:
        rows = [f"| {t.customer} | {t.orders} | {t.total_eur:,.2f} |" for t in totals]
        return "\n".join(["| Customer | Orders | Total EUR |", "| --- | ---: | ---: |", *rows])


class SaveAs(Brick[str, str]):
    """Writes the text to a file and hands the same text onward."""

    path: str

    def apply(self, text: str, /) -> str:
        Path(self.path).write_text(text, encoding="utf-8")
        return text
