"""The round-trip property.

An *example* test says "this one build survives being written down".
A *property* test says "every build survives being written down" — including
the bricks you write next week, which is why this file never needs editing
when the catalogue grows.

This is the single most valuable test in the repository, and it is 15 lines.
"""

from __future__ import annotations

from typing import Any, cast

import pytest

import bausatz as bz
from bausatz.catalog import Part

# Bricks that cannot be built without being told something. Add yours here
# when the test below tells you to — that failure is the test doing its job.
SAMPLES: dict[str, dict[str, Any]] = {
    "LoadOrders": {"path": "data/orders.csv"},
    "OnlyCountry": {"code": "AT"},
    "SaveAs": {"path": "/tmp/bausatz-test-output.txt"},
}


def _build(part: Part) -> bz.Brick[Any, Any]:
    cls = cast("type[bz.Brick[Any, Any]]", getattr(bz, part.name, None) or _find(part.name))
    return cls(**SAMPLES.get(part.name, {}))


def _find(name: str) -> type[bz.Brick[Any, Any]]:
    subclasses = cast("list[type[bz.Brick[Any, Any]]]", bz.Brick.__subclasses__())
    for cls in subclasses:
        if cls.__name__ == name:
            return cls
    raise LookupError(name)


def _needs_arguments(part: Part) -> bool:
    return any("=" not in knob for knob in part.knobs.values())


@pytest.mark.parametrize("part", bz.catalog(), ids=lambda p: p.name)
def test_every_brick_survives_being_written_down(part: Part) -> None:
    """rebuild(x.instructions()) == x, for every brick in the catalogue."""
    if _needs_arguments(part) and part.name not in SAMPLES:
        pytest.fail(
            f"{part.name} needs arguments but has no entry in SAMPLES. "
            f"Add one: SAMPLES['{part.name}'] = {{...}}"
        )

    brick = _build(part)
    booklet = brick.instructions()
    rebuilt = bz.rebuild(booklet)

    assert rebuilt.instructions() == booklet
    assert type(rebuilt) is type(brick)


def test_a_whole_build_survives_being_written_down() -> None:
    """Not just one brick — a nested build, dumped and rebuilt from data."""
    original = (
        bz.LoadOrders(path="data/orders.csv")
        | bz.DropCancelled()
        | bz.ToEuro()
        | bz.AddVat(percent=20)
        | bz.TotalPerCustomer()
        | bz.TopCustomers(n=3)
        | bz.AsTable()
    )

    rebuilt = bz.rebuild(original.instructions())

    assert rebuilt.run() == original.run()  # pyright: ignore[reportUnknownMemberType]


def test_the_booklet_is_plain_data() -> None:
    """It must survive a trip through JSON — no Python objects smuggled along."""
    import json

    build = bz.DropCancelled() | bz.ToEuro() | bz.TotalPerCustomer()
    text = json.dumps(build.instructions().model_dump(exclude_none=True))

    revived = bz.rebuild(json.loads(text))

    assert revived.instructions() == build.instructions()
