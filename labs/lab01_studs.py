"""LAB 01 — Studs: why the wrong brick will not go on.

Run it:      uv run python labs/lab01_studs.py
Check it:    uv run pyright labs/lab01_studs.py

A LEGO brick tells you what it fits by its shape. You do not consult a manual;
you feel it not going on. That feedback is instant, free, and impossible to
ignore, and it is the only reason a six-year-old can build a castle.

Code has the same thing. It is called the type checker. Python does not run it
for you, which is why most people never meet it and conclude Python does not
have one. Python has an excellent one. It is off by default. Turn it on:

    uv run pyright

Java people: you already know all of this. `Brick<List<Order>, String>` is
`Brick[list[Order], str]`. Your compiler ran this check every time you hit
build. Python's is a separate program, and that is the *only* difference.
"""

from bausatz import (
    AddVat,
    AsTable,
    DropCancelled,
    LoadOrders,
    ToEuro,
    TopCustomers,
    TotalPerCustomer,
)

# --------------------------------------------------------------------------
# 1. THE SAME REPORT AS LAB 00, ASSEMBLED FROM BRICKS
# --------------------------------------------------------------------------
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
print()

# --------------------------------------------------------------------------
# 2. SEE THE SHAPE YOU BUILT
# --------------------------------------------------------------------------
print(report.blueprint())
print()

# `|` is not new syntax. Python saw `a | b`, looked for a method called
# `__or__`, and found the one in src/bausatz/brick.py. Operators are methods
# with strange names. That is the whole of the magic; there is no more of it.
same_thing = (
    LoadOrders(path="data/orders.csv").snap(DropCancelled()).snap(TotalPerCustomer()).snap(AsTable())
)
print("snap() and | are the same method:", same_thing.run()[:40], "...")
print()


# ==========================================================================
# EXERCISE 1 — feel a brick not going on.
#
# Uncomment the line below, then run:   uv run pyright labs/lab01_studs.py
# Read the error. Then translate it into a sentence about bricks.
# --------------------------------------------------------------------------
# broken = LoadOrders(path="data/orders.csv") | TopCustomers(n=3)
#
# Expected: Operator "|" not supported for types "LoadOrders" and "TopCustomers"
#
# In brick language: LoadOrders gives you `list[Order]`. TopCustomers only
# takes `list[CustomerTotal]`. You skipped the brick that turns one into the
# other. The studs do not line up, so it does not go on.
#
# Now notice WHEN you found out. Not at runtime. Not from a customer. Before
# the program ran even once.
# ==========================================================================


# ==========================================================================
# EXERCISE 2 — a build with no beginning.
#
# Uncomment both lines and run pyright again.
# --------------------------------------------------------------------------
# half_built = DropCancelled() | TotalPerCustomer()
# half_built.run()
#
# Expected: Cannot access attribute "run" for class "Brick[list[Order], ...]"
#
# `.run()` exists only on builds that need nothing handed to them — builds
# that start with a source. This one starts in mid-air. Look at how that was
# achieved, in src/bausatz/brick.py:
#
#     def run[T](self: Brick[None, T]) -> T:
#
# The method annotates its own `self`. It is saying: I only exist on bricks
# shaped like this. A method that refuses to appear on the wrong object is
# better than a method that appears and then raises.
# ==========================================================================


# ==========================================================================
# EXERCISE 3 — ask what the type checker knows.
#
# Uncomment, run pyright, and read what it prints.
# --------------------------------------------------------------------------
# reveal_type(report)
#
# Expected: Type of "report" is "Brick[None, str]"
#
# Nobody wrote that down. It was computed, brick by brick, from the seven
# pieces you snapped together. That is *inference*: you get the guarantees
# without doing the paperwork.
#
# `reveal_type` is a question you can ask anywhere, any time, for free.
# It is the single most useful debugging tool you are not using yet.
# ==========================================================================


# ==========================================================================
# EXERCISE 4 — now make one yourself.
#
# Below is a real change request: "only Austrian orders".
# The brick already exists — `OnlyCountry(code=...)`. Snap it into `report`
# in the right place, and run the file.
#
# Then try snapping it in the WRONG place (after TotalPerCustomer) and run
# pyright. You should not be able to get it wrong quietly.
# ==========================================================================


# --------------------------------------------------------------------------
# THE POINT
#
# In lab 00, request 4 was: "the CSV now has a 'refunded' status", and nothing
# warned you. Look at src/bausatz/orders.py:
#
#     Status = Literal["paid", "open", "cancelled"]
#
# A new status in the file is now a loud, specific, immediate failure naming
# the row and the value — instead of a silently wrong report that still runs.
#
# The checker did not make you slower. It made a whole category of Tuesday
# afternoon impossible.
#
#   Next:  labs/lab02_settings_are_data.py
# --------------------------------------------------------------------------
