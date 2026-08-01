"""LAB 04 — Make a brick. Nothing is reserved for the framework author.

Run it:      uv run python labs/lab04_build_your_own.py
Check it:    uv run pyright labs/lab04_build_your_own.py

Lab 00 request 5 was: "Fatima wrote a discount step, use it here." In lab 00
that meant one of you editing the other's loop. Here it means she sends you a
class and you snap it on.

The test of an extensible design is not whether extension is *possible*. It is
what extension COSTS the person doing it. Count the ceremony below: there is
none. No registration, no manifest, no base-class boilerplate, no entry in a
central list, and — this is the part that matters — no edit to any file that
someone else owns.
"""

from bausatz import (
    AsTable,
    Brick,
    DropCancelled,
    LoadOrders,
    Order,
    TopCustomers,
    TotalPerCustomer,
    print_catalog,
)

# --------------------------------------------------------------------------
# A BRICK IS THREE THINGS. THERE IS NO FOURTH THING.
# --------------------------------------------------------------------------


class BigOrdersOnly(Brick[list[Order], list[Order]]):  # 1. the studs
    """Keeps only orders above a threshold."""

    floor: float = 500.0  # 2. the knobs

    def apply(self, orders: list[Order], /) -> list[Order]:  # 3. the work
        return [o for o in orders if o.amount >= self.floor]


class Discount(Brick[list[Order], list[Order]]):
    """Takes a percentage off every order. (Say thank you to Fatima.)"""

    percent: float = 10.0

    def apply(self, orders: list[Order], /) -> list[Order]:
        factor = 1 - self.percent / 100
        return [o.model_copy(update={"amount": round(o.amount * factor, 2)}) for o in orders]


# --------------------------------------------------------------------------
# THAT IS ALL. EVERYTHING ELSE ALREADY WORKS.
# --------------------------------------------------------------------------

report = (
    LoadOrders(path="data/orders.csv")
    | DropCancelled()
    | BigOrdersOnly(floor=1000)
    | Discount(percent=15)
    | TotalPerCustomer()
    | TopCustomers(n=3)
    | AsTable()
)

print(report.run())
print()
print(report.blueprint())
print()

# It snaps (the type checker agrees).
# It serialises — your brick is in the booklet, by name:
print("in the booklet:", "lab04" in report.instructions().model_dump_json())

# It is in the catalogue, with its studs, its knobs and its docstring read
# straight off the class. You did not register it. Nothing was told about it.
print()
print_catalog(only_module=__name__)


# ==========================================================================
# EXERCISE 1 — write `RoundTo`.
#
# A brick that rounds every order's amount to a given number of decimals.
# Studs: list[Order] -> list[Order]. One knob: `places: int = 2`.
#
# Then snap it into `report` and run `uv run pyright labs/lab04_build_your_own.py`.
# ==========================================================================


# ==========================================================================
# EXERCISE 2 — write a brick that CHANGES SHAPE.
#
# `AsCsv`: takes list[CustomerTotal], gives str — a CSV instead of a table.
# Import `CustomerTotal` from bausatz.
#
# Snap it in where `AsTable()` is. Then try snapping it where `TotalPerCustomer()`
# is, and read what pyright says. The studs are doing your thinking for you.
# ==========================================================================


# ==========================================================================
# EXERCISE 3 — the test you did not write.
#
# Run:   uv run pytest tests/test_roundtrip.py -v
#
# Your two bricks are not in that file and never will be. Are they tested?
#
# (`tests/test_roundtrip.py` walks the catalogue. Bricks defined in a lab file
# are not imported by the test run, so they are not in it — import them there
# and watch them appear. This is what "the test grows with the code" means:
# the test names a *property*, not a list of cases someone has to maintain.)
# ==========================================================================


# ==========================================================================
# EXERCISE 4 — the one thing that does NOT work yet.
#
# Save this build's booklet, then in a FRESH file try to rebuild it:
#
#     from bausatz import rebuild
#     rebuild(json.load(open("mine.json")))
#
# It fails. Read the error — it is refusing to import `labs.lab04...`.
#
# Nothing is broken. That refusal is a security boundary, and lab 05 is about
# why it is there. The fix is one line, `bausatz.trust("labs")`, and you
# should not use it until you can say what you are agreeing to.
# ==========================================================================


# --------------------------------------------------------------------------
#   Next:  labs/lab05_the_provider_is_a_door.py
# --------------------------------------------------------------------------
