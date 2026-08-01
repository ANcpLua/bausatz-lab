"""LAB 02 — Settings are data, and data can be checked at the door.

Run it:      uv run python labs/lab02_settings_are_data.py

Lab 00 request 3 was: "send me exactly the report you ran last Tuesday."
It was unanswerable, because the settings lived inside the code. `0.92` and
`1.20` and `[:3]` were not values you could hold — they were characters in a
loop.

A brick's settings are its fields. Fields are data. Data can be printed,
diffed, stored, mailed, versioned, and — the part everyone skips — *checked*.
"""

from pydantic import ValidationError

from bausatz import AddVat, LoadOrders, ToEuro, TopCustomers, TotalPerCustomer

# --------------------------------------------------------------------------
# 1. THE SETTINGS ARE VISIBLE
# --------------------------------------------------------------------------
vat = AddVat(percent=20)
print("the brick :", vat)
print("its config:", vat.model_dump())
print()

# --------------------------------------------------------------------------
# 2. NONSENSE IS REJECTED WHERE IT ENTERS
# --------------------------------------------------------------------------
try:
    AddVat(percent="twenty percent")  # type: ignore[arg-type]
except ValidationError as error:
    print("rejected at the door:")
    print(error)
    print()

# Read that message. It names the field, the value, and the rule. Compare it
# with what lab 00 would have done: `float(row["amount"]) * "twenty percent"`,
# eleven frames deep, at 4pm, on a Friday.
#
# There is a name for this: PARSE, DON'T VALIDATE. Do the checking once, at
# the edge, and turn the outside world into objects that cannot be wrong.
# Everything inside then gets to be simple, because it is dealing with things
# that were already made correct.

# --------------------------------------------------------------------------
# 3. THE SAME PROTECTION ON REAL DATA
# --------------------------------------------------------------------------
orders = LoadOrders(path="data/orders.csv").run()
print("loaded:", len(orders), "orders, first one:", orders[0])
print()
# Every row went through `Order.model_validate`. A country code of the wrong
# length, a negative amount, a currency nobody supports, a misspelled status —
# all of them die here, naming themselves, instead of becoming a wrong number
# in a report that runs perfectly.

# --------------------------------------------------------------------------
# 4. SETTINGS YOU CAN HAND TO SOMEONE
# --------------------------------------------------------------------------
build = (
    ToEuro(rates={"EUR": 1.0, "USD": 0.88, "CHF": 1.02})
    | AddVat(percent=20)
    | TotalPerCustomer()  # <- without this, TopCustomers has nothing to stand on
    | TopCustomers(n=5)
)
print("the whole build, as data:")
print(build.instructions().model_dump_json(indent=2, exclude_none=True))
print()
# That JSON is the answer to "what did you run on Tuesday". Lab 03 turns it
# back into a working build.


# ==========================================================================
# EXERCISE 1 — break the data instead of the code.
#
# `data/orders.csv` is a plain file. Open it in Excel or a text editor and
# make ONE of these changes, then run this file again:
#
#   a) change a country from `AT` to `AUT`
#   b) change an amount to `-50`
#   c) change a status to `refunded`
#   d) delete the `currency` value from one row
#
# For each: does it fail? WHERE does it fail? Does the message tell you which
# row and which rule? Put the file back when you are done.
#
# Then ask yourself what lab 00's script would have done with each one.
# (Two of them: silently wrong answer. That is the expensive kind.)
# ==========================================================================


# ==========================================================================
# EXERCISE 2 — add a rule.
#
# Open src/bausatz/orders.py. The `amount` field says:
#
#     amount: float = Field(ge=0, ...)
#
# `ge=0` means "greater or equal to zero". Add a rule of your own — say, that
# `order_id` must match the pattern `A-\d{4}`:
#
#     order_id: str = Field(pattern=r"^A-\d{4}$")
#
# Run this file. Then run `uv run pytest`. Notice that you changed one line
# in one place and every brick in the kit is now protected by it, because
# every brick works on `Order` and nothing else can become one.
# ==========================================================================


# --------------------------------------------------------------------------
# THE POINT
#
# You now have three ways to be told you are wrong, and they cost nothing:
#
#   pyright   — before you run:   "that brick does not go there"
#   pydantic  — as data arrives:  "that is not a percentage"
#   Literal   — as data arrives:  "'refunded' is not one of the three statuses"
#
# None of these is Python being clever. All of them are you writing down what
# you already knew, in a place a machine can read.
#
#   Next:  labs/lab03_write_it_down.py
# --------------------------------------------------------------------------
