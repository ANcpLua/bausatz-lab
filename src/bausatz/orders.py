"""The business objects. Deliberately boring, deliberately small.

Notice these are `BaseModel`, not bare dictionaries. A dictionary lets you
write `order["ammount"]` and find out in production. These classes make that a
typo the checker catches and a key the parser rejects.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

__all__ = ["Order", "CustomerTotal", "Status"]

Status = Literal["paid", "open", "cancelled"]
"""Three states, spelled out.

`str` would allow "Paid", "PAID", "payed", "shipped?" and "". `Literal` allows
three things and rejects the rest at the door. This is the cheapest correctness
win in the whole language and almost nobody uses it.
"""


class Order(BaseModel):
    """One line in the webshop export."""

    model_config = {"frozen": True}

    order_id: str
    customer: str
    country: str = Field(min_length=2, max_length=2, description="ISO-3166 alpha-2")
    amount: float = Field(ge=0, description="net, in `currency`")
    currency: Literal["EUR", "USD", "CHF"]
    status: Status


class CustomerTotal(BaseModel):
    """What one customer is worth, after everything has been applied."""

    model_config = {"frozen": True}

    customer: str
    orders: int
    total_eur: float
