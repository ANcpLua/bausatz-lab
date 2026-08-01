"""bausatz — a construction kit for people who were told to just vibe it.

    from bausatz import LoadOrders, DropCancelled, ToEuro, AddVat
    from bausatz import TotalPerCustomer, TopCustomers, AsTable

    report = (
        LoadOrders(path="data/orders.csv")
        | DropCancelled()
        | ToEuro()
        | AddVat(percent=20)
        | TotalPerCustomer()
        | TopCustomers(n=3)
        | AsTable()
    )
    print(report.run())

Start at `labs/00_the_script_that_works.py`. Do them in order; each one breaks
something the previous one built, on purpose.
"""

from __future__ import annotations

import os

# --------------------------------------------------------------------------
# An instruction booklet names the code that runs it — the `provider` field is
# an import path. Loading a booklet therefore *imports and calls* whatever it
# names. The vendored loader refuses to import from namespaces nobody vouched
# for, so we vouch for ourselves here, once, in the open.
#
# This line is a security boundary. Lab 05 takes it apart. Do not widen it
# because an error message asked you to.
# --------------------------------------------------------------------------
_TRUSTED = ("bausatz",)
os.environ["AUTOGEN_ALLOWED_PROVIDER_NAMESPACES"] = ",".join(_TRUSTED)


def trust(namespace: str) -> None:
    """Allow instruction booklets to name code from `namespace`.

    You need this when your own bricks live outside the `bausatz` package —
    e.g. `trust("my_bricks")` before rebuilding a booklet that mentions them.

    Read that sentence again before you use it on anything you did not write.
    """
    current = os.environ.get("AUTOGEN_ALLOWED_PROVIDER_NAMESPACES", "").split(",")
    allowed = {n for n in current if n} | {namespace}
    os.environ["AUTOGEN_ALLOWED_PROVIDER_NAMESPACES"] = ",".join(sorted(allowed))


from .brick import Brick, Instructions, Passthrough, Stack, studs_of  # noqa: E402
from .bricks import (  # noqa: E402
    AddVat,
    AsMarkdown,
    AsTable,
    DropCancelled,
    LoadOrders,
    OnlyCountry,
    SaveAs,
    ToEuro,
    TopCustomers,
    TotalPerCustomer,
)
from .catalog import Part, catalog, print_catalog  # noqa: E402
from .orders import CustomerTotal, Order, Status  # noqa: E402

rebuild = Stack.rebuild
"""Turn an instruction booklet back into a working build."""

__all__ = [
    # the kit
    "Brick",
    "Stack",
    "Passthrough",
    "Instructions",
    "rebuild",
    "studs_of",
    "trust",
    # the catalogue
    "catalog",
    "print_catalog",
    "Part",
    # the business objects
    "Order",
    "CustomerTotal",
    "Status",
    # the starter set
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
