"""LAB 03 — The instruction booklet, and the tests that never need updating.

Run it:      uv run python labs/lab03_write_it_down.py
Then:        uv run pytest tests/test_roundtrip.py tests/test_laws.py -v

Every LEGO set ships with a booklet. The booklet is not the set — it is paper.
But from the booklet plus a box of parts, anyone rebuilds the set exactly.

`build.instructions()` is the booklet. `rebuild(booklet)` is following it.
"""

import json

from bausatz import (
    AddVat,
    AsMarkdown,
    AsTable,
    DropCancelled,
    LoadOrders,
    Passthrough,
    ToEuro,
    TopCustomers,
    TotalPerCustomer,
    rebuild,
)
from bausatz.orders import Order

# --------------------------------------------------------------------------
# 1. WRITE A BUILD DOWN, SEND IT, REBUILD IT
# --------------------------------------------------------------------------
tuesday = (
    LoadOrders(path="data/orders.csv")
    | DropCancelled()
    | ToEuro()
    | AddVat(percent=20)
    | TotalPerCustomer()
    | TopCustomers(n=3)
    | AsTable()
)

booklet = json.dumps(tuesday.instructions().model_dump(exclude_none=True))
# ^ that string is plain text. Mail it, paste it in Teams, commit it, store it
#   next to the report it produced. It is the complete answer to
#   "what exactly did you run".

print("the booklet is", len(booklet), "characters of plain JSON")

rebuilt = rebuild(json.loads(booklet))
print("rebuilt gives the same report:", rebuilt.run() == tuesday.run())
print()

# Look inside once. Note that a stack's settings are other bricks' booklets —
# booklets nest, so one piece of JSON describes a build of any depth, and
# nothing in the kit has code for "depth".
print(tuesday.instructions().model_dump_json(indent=2, exclude_none=True)[:600], "...")
print()


# --------------------------------------------------------------------------
# 2. THE PROPERTY
# --------------------------------------------------------------------------
# `rebuild(x.instructions())` behaves like `x`.
#
# Read that again, because of the word missing from it: there is no "for the
# report build" and no "for AddVat". It is true for EVERY brick — including
# the ones you write in lab 04, which do not exist yet.
#
# A statement true of things that do not exist yet is worth more than a
# thousand examples. Open tests/test_roundtrip.py: it is fifteen lines, it
# tests the whole catalogue, and it will test your bricks without being edited.
for brick in (AddVat(percent=7), TopCustomers(n=99), AsMarkdown()):
    assert rebuild(brick.instructions()).instructions() == brick.instructions()
print("round-trip holds for every brick tried")


# --------------------------------------------------------------------------
# 3. THE LAWS
# --------------------------------------------------------------------------
a, b, c = DropCancelled(), ToEuro(), AddVat(percent=20)
orders = [
    Order(order_id="A-0001", customer="Gruber", country="AT", amount=100, currency="EUR", status="paid"),
    Order(order_id="A-0002", customer="Nord", country="DE", amount=200, currency="USD", status="cancelled"),
]

print("associative:", ((a | b) | c).apply(orders) == (a | (b | c)).apply(orders))
# You can pre-assemble any sub-stack and hand it over. Grouping is your
# convenience; the machine never cared.

nothing = Passthrough[list[Order]]()
print("identity   :", (a | nothing).apply(orders) == a.apply(orders))
# A brick that does nothing lets you snap in *no brick* as a value. That is
# how you avoid an `if` at every seam: when there is nothing to add, add
# `Passthrough()`.

# Congratulations, you have built a monoid: an operation you can regroup
# freely, plus a do-nothing value. You do not need the word. You do need to
# notice that this is the same structure as `+` with `0`, `*` with `1`, and
# joining strings with `""` — and that it is exactly why LEGO works.


# ==========================================================================
# EXERCISE 1 — the booklet is a document, so treat it like one.
#
#   1. Save `booklet` to `tuesday.json`.
#   2. Change `TopCustomers(n=3)` to `n=5` above, run again, save as
#      `wednesday.json`.
#   3. Run:   diff tuesday.json wednesday.json
#
# You just diffed a *report definition*. In lab 00 the only diff available
# was a diff of source code, and you could not tell a settings change from a
# logic change. Now you can.
# ==========================================================================


# ==========================================================================
# EXERCISE 2 — swap a brick without touching the build.
#
# Load `tuesday.json`, change ONLY the last part's `provider` from
# `bausatz.bricks.AsTable` to `bausatz.bricks.AsMarkdown`, and rebuild it.
# You have changed the output format by editing data, with the program not
# recompiled and not restarted.
#
# Then ask the uncomfortable question, and carry it into lab 05:
#   if editing that string changes which code runs...
#   what happens when the string comes from someone else?
# ==========================================================================


# --------------------------------------------------------------------------
#   Next:  labs/lab04_build_your_own.py
# --------------------------------------------------------------------------
