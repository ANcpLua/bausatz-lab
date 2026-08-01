"""LAB 05 — Every extension point is also a door. Who is allowed through?

Run it:      uv run python labs/lab05_the_provider_is_a_door.py

In lab 03 you changed which code ran by editing a string in a JSON file. That
was the feature. This lab is about the fact that it is also the risk, and that
those are not two properties — they are one property, seen from two sides.

Nothing here is theoretical. Deserialisation like this is a standard, boring,
extremely effective way to take over a program. It has its own CVE class. It is
how Log4Shell worked. If you build business systems, this is the lab that will
matter to you at work, possibly within the year.
"""

import json

from bausatz import AsTable, DropCancelled, LoadOrders, TotalPerCustomer, rebuild

# --------------------------------------------------------------------------
# 1. LOOK AT WHAT THE BOOKLET ACTUALLY CONTAINS
# --------------------------------------------------------------------------
build = LoadOrders(path="data/orders.csv") | DropCancelled() | TotalPerCustomer() | AsTable()
booklet = build.instructions().model_dump(exclude_none=True)

print("the first part's provider:")
print("   ", booklet["config"]["parts"][0]["provider"])
print()

# `bausatz.bricks.LoadOrders` is not a label. It is an instruction to the
# loader: import this module, fetch this name, call it. Read the vendored
# implementation — src/bausatz/_vendor/component_config.py, `load_component`:
#
#     module = importlib.import_module(module_path)
#     component_class = module.__getattribute__(class_name)
#
# So: rebuilding a booklet RUNS CODE THAT THE BOOKLET CHOOSES.
#
# That is not a bug. It is the only way `rebuild` could ever work — the whole
# point is that the data decides what gets built. But it means a booklet is
# not inert. A booklet is a program, and `rebuild` is its interpreter.


# --------------------------------------------------------------------------
# 2. NOW TRY A HOSTILE ONE
# --------------------------------------------------------------------------
# A colleague mails you a report definition. It looks like JSON. JSON is data,
# and data is safe — that is the assumption this lab exists to destroy.
hostile = {
    "provider": "os.system",  # <- not a brick
    "component_type": "brick",
    "config": {"command": "echo 'your laptop is mine' "},
}

try:
    rebuild(hostile)
    print("!!! it loaded. that would be very bad.")
except ValueError as error:
    print("refused:", error)
print()

# Read that message closely: it lists `autogen_core, autogen_agentchat, ...`
# and never mentions `bausatz`, which is the namespace we actually allow. The
# message is not lying — it was written inside the vendored file, which has no
# idea this lab exists, and it is describing ITS defaults rather than the
# running configuration.
#
# Worth keeping: an error message is a guess written in advance by someone who
# could not see your situation. Ground truth is the code. `_get_trusted_
# namespaces()` in the vendored file is nine lines; read it and you will know
# what is really allowed, which is more than the message can tell you.

# It was refused, and NOT because anyone recognised `os.system` as dangerous.
# There is no list of bad things. Blocklists lose; there is always one more
# gadget. It was refused because `os` is not on the short list of namespaces
# somebody explicitly vouched for.
#
# That list is one line, in the open, in src/bausatz/__init__.py:
#
#     os.environ["AUTOGEN_ALLOWED_PROVIDER_NAMESPACES"] = "bausatz"
#
# ALLOWLIST, NOT BLOCKLIST. Default deny. Name what may pass, and everything
# else is refused for free — including the attack invented next year.


# --------------------------------------------------------------------------
# 3. THE PART THAT WILL ACTUALLY HAPPEN TO YOU
# --------------------------------------------------------------------------
# In lab 04 exercise 4, your own brick was refused, and the error message
# helpfully explained how to allow it. That is the dangerous moment — not the
# attack, the *error message*. It is 17:40, the build is red, and the message
# tells you exactly which line makes the red go away.
#
# `trust()` is the line. Widening it is sometimes correct: your own bricks,
# your own package, your own repository.
#
# What it means: any booklet that reaches `rebuild()` may now run any code in
# that namespace. If booklets only ever come from you, that is fine. If a
# booklet can arrive from a customer, an upload form, a shared drive, an email,
# or a queue — you have just given that person a shell.
#
# The question is never "is this line safe". It is "where can a booklet come
# from, and who can put one there".

print("your turn:")
print(json.dumps(hostile, indent=2))


# ==========================================================================
# EXERCISE 1 — turn the guard off and watch it work.
#
# In src/bausatz/__init__.py, temporarily add "os" to `_TRUSTED`.
# Run this file again. Read the traceback carefully: how far did it get?
#
# PUT IT BACK. Then write one sentence, in your own words, about what you just
# proved. Not "it is insecure" — say precisely who could do what.
# ==========================================================================


# ==========================================================================
# EXERCISE 2 — three questions with real answers.
#
# For a report tool at a company you might actually work for:
#
#   a) Booklets are stored in your own git repo, edited by your own team.
#      Is `trust("our_company")` acceptable? Why?
#
#   b) Customers upload booklets through a web form to build custom reports.
#      What breaks? What would you do instead of `rebuild`?
#
#   c) Booklets arrive from a partner company over an API, and they are signed.
#      Does the signature solve it? What exactly does it prove, and what does
#      it not?
#
# There is a real answer to (b) and it is not "validate harder". It is that
# untrusted input must never choose the code path — it may only choose among
# options YOU wrote down in advance. A dict of allowed brick names, indexed by
# a plain string, is boring and correct.
# ==========================================================================


# --------------------------------------------------------------------------
# THE POINT
#
# Every mechanism in this kit that made you powerful in labs 01-04 is the same
# mechanism, seen from the other side:
#
#   "the data decides what gets built"   is the feature   (lab 03)
#   "the data decides what gets run"     is the risk      (lab 05)
#
# They are one sentence. You cannot keep the first and refuse the second; you
# can only decide who is allowed to write the data. Anyone who tells you a
# plugin system is safe has not found the door yet.
#
#   Next:  labs/lab06_the_real_thing.md
# --------------------------------------------------------------------------
