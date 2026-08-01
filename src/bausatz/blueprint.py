"""Draw a build, so you can see the shape you assembled.

A build is data (that is the whole point of the instruction booklet), and data
can be drawn. This module is 40 lines and reads nothing but the booklet — which
means it also works on a build that arrived as JSON from someone else's laptop.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .brick import Brick

__all__ = ["draw"]


def draw(brick: Brick[Any, Any]) -> str:
    """Render a build as a stud diagram."""
    from .brick import Stack, studs_of

    parts = list(brick.parts) if isinstance(brick, Stack) else [brick]

    rows: list[tuple[str, str, str]] = []
    for part in parts:
        takes, gives = studs_of(part)
        knobs = ", ".join(
            f"{k}={v!r}" for k, v in part.model_dump().items() if k != "parts"
        )
        label = f"{type(part).__name__}({knobs})" if knobs else type(part).__name__
        rows.append((label, takes, gives))

    w_label = max(len(r[0]) for r in rows)
    w_takes = max(len(r[1]) for r in rows)

    lines: list[str] = []
    for i, (label, takes, gives) in enumerate(rows):
        if len(rows) == 1:
            edge = "──"
        elif i == 0:
            edge = "┌─"
        elif i == len(rows) - 1:
            edge = "└─"
        else:
            edge = "├─"
        pad = "─" * (w_label - len(label) + 1)
        lines.append(f"{edge} {label} {pad} {takes.rjust(w_takes)} → {gives}")

    overall_in, overall_out = studs_of(brick)
    lines.append("")
    lines.append(f"   the whole build: {overall_in} → {overall_out}")
    return "\n".join(lines)
