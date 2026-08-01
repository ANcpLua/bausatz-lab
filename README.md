# bausatz

**A construction kit for people who can already get code written, and now need
to know whether it is right.**

A teaching lab for business-informatics students, built on the real
configuration system from Microsoft's AutoGen — copied in unmodified, hash
verified, and used for actual work rather than described in a slide.

```python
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
```

```
┌─ LoadOrders(path='data/orders.csv') ───────────────────             nothing → list[Order]
├─ DropCancelled ────────────────────────────────────────         list[Order] → list[Order]
├─ ToEuro(rates={'EUR': 1.0, 'USD': 0.92, 'CHF': 1.06}) ─         list[Order] → list[Order]
├─ AddVat(percent=20.0) ─────────────────────────────────         list[Order] → list[Order]
├─ TotalPerCustomer ─────────────────────────────────────         list[Order] → list[CustomerTotal]
├─ TopCustomers(n=3) ──────────────────────────────────── list[CustomerTotal] → list[CustomerTotal]
└─ AsTable ────────────────────────────────────────────── list[CustomerTotal] → str

   the whole build: nothing → str
```

## Start

```bash
uv sync
uv run bausatz                # see it work
uv run bausatz --catalog      # see the parts
uv run python labs/lab00_the_script_that_works.py
```

Then `labs/README.md`. Seven labs, ~3 hours.

## Who this is for

You can get working code out of an AI. That skill is real and it is not going
away. What it does not give you is the ability to tell, on a Tuesday, whether
the thing it wrote is *right* — and to keep knowing that after four people have
edited it.

This kit teaches the five habits that answer that, by making you need each one
before handing it to you:

- **Types are shapes, and a machine checks them before you run.** Python has an
  excellent type checker. It is off by default, which is why you have never met
  it. (`uv run pyright` — lab 01)
- **Parse at the edge.** Make bad input die where it enters, naming itself,
  instead of becoming a wrong number in a report that runs fine. (lab 02)
- **Configuration is data.** A build you can write to a file can be mailed,
  diffed, versioned, and reproduced exactly. (lab 03)
- **A property beats a hundred examples.** One 15-line test covers bricks that
  do not exist yet. (lab 03)
- **Every extension point is a door.** The mechanism that made you powerful is
  the mechanism an attacker uses. (lab 05)

Coming from Java? Read `docs/from-java.md` first — you know more of this than
you think, and two of your habits need adjusting.

## Why LEGO

Because the metaphor is load-bearing rather than decorative:

| LEGO | here |
| --- | --- |
| studs and holes | the input and output types |
| a brick not going on | a type error, before you run |
| the instruction booklet | `build.instructions()` — JSON |
| following the booklet | `rebuild(booklet)` |
| the parts catalogue | `print_catalog()` |
| a sub-assembly is still a thing you can hand over | snapping bricks gives you a brick |

That last row is the one that matters. `a.snap(b)` returns a `Brick`, not a
`Pipeline` — which is why five bricks snap onto three bricks with nobody having
written code for that case.

## What is real, and what is simplified

`src/bausatz/_vendor/component_config.py` is Microsoft's, byte for byte
(`PROVENANCE.md` has the commit and hash). `Component`, `ComponentBase`,
`ComponentModel` and `ComponentLoader` do all the actual work; `Brick` is a
wrapper about 120 lines long.

Two deliberate simplifications, both spelled out in lab 06: a brick is its own
config schema (real AutoGen components declare a separate one), and everything
is synchronous (AutoGen is `async`).

## Layout

```
src/bausatz/
  brick.py          Brick, Stack, Passthrough — the entire framework
  bricks.py         the starter set: load, filter, convert, total, render
  orders.py         the business objects
  catalog.py        parts register themselves by existing
  blueprint.py      draws a build
  _vendor/          Microsoft's code, unmodified, hash in PROVENANCE.md
labs/               00–06, do them in order
tests/              test_roundtrip.py is the one worth reading
docs/from-java.md
```

## For instructors

- **Zero setup friction.** One dependency (`pydantic`). Installs offline in
  seconds; no API keys, no accounts, no network at runtime.
- **Both gates are green on a fresh clone**, so a red result is always the
  student's doing. Deliberately broken code sits commented out with the
  expected error quoted next to it.
- **Every exercise is self-checking** via `pytest`, `pyright`, or running the
  file. No answer key to leak, and nothing to hand-mark.
- **`tests/test_roundtrip.py` grades new work automatically** — it walks the
  catalogue, so a student's own brick is covered by a test written before it
  existed. When a brick needs constructor arguments, the test fails with a
  message telling them exactly what to add.
- **Lab 05 is the one to teach live.** Insecure deserialisation is on the OWASP
  Top 10, it is how Log4Shell worked, and this is the shortest honest path to
  it: they build the feature in lab 03 and discover in lab 05 that it was the
  vulnerability all along.
- **Lab 00 is not optional.** It is the only lab with no new syntax, and it is
  what stops the rest reading as ceremony.

## Licence

Lab material: MIT. Vendored file: MIT, Microsoft Corporation — see
`src/bausatz/_vendor/LICENSE-AUTOGEN`.
