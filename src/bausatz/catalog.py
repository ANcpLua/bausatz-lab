"""The parts catalogue.

Every brick that has ever been defined registers itself here, automatically,
by the act of existing. You do not add your brick to a list. There is no
`bricks.json`, no plugin manifest, no `register()` call to forget.

That is what "extensible" means when it is real: the extension point costs the
extender *nothing*. If adding a part means editing a central file, then the
central file is a queue, and you are in it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

__all__ = ["catalog", "print_catalog", "add_part", "Part"]

_SEEN: list[type[Any]] = []
_HIDDEN = {"Stack"}  # plumbing, not a part you build with


@dataclass(frozen=True, slots=True)
class Part:
    """One entry in the catalogue."""

    name: str
    module: str
    takes: str
    gives: str
    knobs: dict[str, str]
    about: str

    @property
    def signature(self) -> str:
        return f"{self.takes} -> {self.gives}"


def add_part(cls: type[Any]) -> None:
    """Called from `Brick.__init_subclass__`. Never call this yourself.

    We only record the class here; deciding whether it is a *part* happens in
    `catalog()`. At this moment the class is still half-built — pydantic has
    not attached its generic metadata yet, so asking now gets the answer that
    belongs to its parent. Ask a question too early and you get a confident
    wrong answer; that is true of objects and of people.
    """
    _SEEN.append(cls)


def _is_part(cls: type[Any]) -> bool:
    """A part is a brick you can build with, not scaffolding."""
    if cls.__name__ in _HIDDEN:
        return False
    # pydantic manufactures a real class for every `Brick[int, str]` written
    # anywhere; those are parametrisations of the base, not new parts.
    meta = getattr(cls, "__pydantic_generic_metadata__", {})
    return meta.get("origin") is None


def catalog() -> list[Part]:
    """Every brick currently loaded, sorted by name."""
    from .brick import studs_of

    unique = {cls.__name__: cls for cls in _SEEN if _is_part(cls)}

    parts: list[Part] = []
    for name, cls in sorted(unique.items()):
        takes, gives = studs_of(cls)
        knobs = {
            field: _describe(info)
            for field, info in getattr(cls, "model_fields", {}).items()
        }
        doc = (cls.__doc__ or "").strip().split("\n")[0]
        parts.append(
            Part(
                name=name,
                module=cls.__module__,
                takes=takes,
                gives=gives,
                knobs=knobs,
                about=doc,
            )
        )
    return parts


def _describe(info: Any) -> str:
    kind = getattr(info.annotation, "__name__", str(info.annotation))
    if info.is_required():
        return kind
    return f"{kind} = {info.default!r}"


def print_catalog(*, only_module: str | None = None) -> None:
    """Print the parts catalogue as a table.

    Define a new brick anywhere, import it, call this again: it is in the list.
    Nothing else in the codebase changed.
    """
    parts = [p for p in catalog() if only_module is None or p.module == only_module]
    if not parts:
        print("(no bricks loaded)")
        return

    w_name = max(len(p.name) for p in parts)
    w_sig = max(len(p.signature) for p in parts)
    print(f"{'BRICK'.ljust(w_name)}  {'STUDS'.ljust(w_sig)}  WHAT IT DOES")
    print(f"{'-' * w_name}  {'-' * w_sig}  {'-' * 40}")
    for p in parts:
        print(f"{p.name.ljust(w_name)}  {p.signature.ljust(w_sig)}  {p.about}")
        for knob, kind in p.knobs.items():
            print(f"{' ' * w_name}  {' ' * w_sig}    · {knob}: {kind}")
