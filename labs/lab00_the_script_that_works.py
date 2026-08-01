"""LAB 00 — The script that works.

Run it:      uv run python labs/lab00_the_script_that_works.py

This is what an AI writes when you ask for "a report of my top customers in
euros with VAT". It is not a strawman. It works, it is short, and on Tuesday
afternoon it is the correct thing to have written.

Read it. It is genuinely fine. Then read the five requests at the bottom, which
are the five things your boss actually says next.

The point of this lab is NOT "look how bad this is". The point is to find out
*where* it stops being fine, so that every abstraction in the rest of this kit
arrives as an answer to a question you have already asked yourself.
"""

import csv
from collections import defaultdict

RATES = {"EUR": 1.0, "USD": 0.92, "CHF": 1.06}

totals = defaultdict(float)
counts = defaultdict(int)

with open("data/orders.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["status"] == "cancelled":
            continue
        amount = float(row["amount"]) * RATES[row["currency"]]
        amount = amount * 1.20  # VAT
        totals[row["customer"]] += amount
        counts[row["customer"]] += 1

top = sorted(totals.items(), key=lambda kv: -kv[1])[:3]

print(f"{'CUSTOMER':<18} ORDERS  TOTAL EUR")
print(f"{'-' * 18} ------  ---------")
for customer, total in top:
    print(f"{customer:<18} {counts[customer]:>6}  {total:>9,.2f}")


# ==========================================================================
# NOW THE REQUESTS. Try each one *in your head* against the code above.
# Write down which lines you would touch. Be honest.
#
#   1. "Same report, but only Austria."
#         -> where does the filter go? how many other filters will follow it?
#
#   2. "Marketing wants it as Markdown. Finance still wants the table."
#         -> the printing is welded to the calculating. Split it how?
#
#   3. "Send me exactly the report you ran last Tuesday."
#         -> the settings (0.92, 1.20, top 3, the filter) live *in the code*.
#            The only way to describe a run is to send the whole file. And if
#            you edited it since Tuesday, you cannot reproduce Tuesday at all.
#
#   4. "The CSV now has a 'refunded' status."
#         -> nothing warns you. `status == "cancelled"` silently keeps refunds.
#            The report is wrong and it is still 'working'.
#
#   5. "Fatima wrote a discount step. Use it here."
#         -> where would it even go? she has to read your whole loop, and you
#            have to read all of hers, and then one of you edits the other's file.
#
# ONE MORE THING, before you go on. Run this:
#
#     uv run pyright --outputjson labs/lab00_the_script_that_works.py
#
# Seven complaints, about forty lines of working code. Do not try to fix them
# — you cannot, not really, because the problem is not in any one line. The
# script is built out of `dict` and `str` and `float`, so there is nothing for
# a checker to hold on to. It knows `totals` is a dictionary of *something*.
#
# (This file is excluded from the project's `uv run pyright` for exactly that
# reason. Every other file in the repository is clean, and stays clean.)
#
# Every one of these is the same problem wearing a different hat:
# THE STEPS ARE NOT THINGS. They are lines in a loop. You cannot name a line,
# pass a line to a colleague, write a line down in a file, or test a line
# on its own.
#
# The rest of the labs turn the steps into things. Nothing else.
# Nothing here is about Python being fancy.
#
#   Next:  labs/lab01_studs.py
# ==========================================================================
