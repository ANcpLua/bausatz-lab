"""`uv run bausatz` — see the kit work before reading a line of it."""

from __future__ import annotations

import sys

from . import (
    AddVat,
    AsTable,
    DropCancelled,
    LoadOrders,
    ToEuro,
    TopCustomers,
    TotalPerCustomer,
    print_catalog,
    rebuild,
)


def main() -> int:
    if "--catalog" in sys.argv:
        print_catalog()
        return 0

    report = (
        LoadOrders(path="data/orders.csv")
        | DropCancelled()
        | ToEuro()
        | AddVat(percent=20)
        | TotalPerCustomer()
        | TopCustomers(n=3)
        | AsTable()
    )

    print("WHAT YOU BUILT\n")
    print(report.blueprint())

    print("\n\nWHAT IT PRODUCES\n")
    print(report.run())

    print("\n\nTHE SAME BUILD, WRITTEN DOWN AS DATA\n")
    booklet = report.instructions()
    print(booklet.model_dump_json(indent=2, exclude_none=True)[:700] + "\n  ...")

    print("\n\nREBUILT FROM THAT DATA ALONE\n")
    twin = rebuild(booklet)
    print("   identical output:", twin.run() == report.run())  # pyright: ignore[reportUnknownMemberType]

    print("\n\nnext:  labs/lab00_the_script_that_works.py")
    print("       uv run bausatz --catalog")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
