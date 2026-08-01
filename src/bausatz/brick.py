"""The brick: one idea, one shape, snaps onto other bricks.

This is the whole framework. It is about 120 lines of real code, and every
line of it exists to buy you one of four things:

1. a *shape* the type checker can verify before you run anything
2. *validation* at the edge, so bad input dies where it enters
3. an *instruction booklet* — your build, written down as plain data
4. a *seam* anyone can extend without editing this file

Read `labs/` in order. Read this file when a lab tells you to.
"""

from __future__ import annotations

from typing import Any, ClassVar, cast, get_args, get_origin

from pydantic import BaseModel, SkipValidation
from typing_extensions import Self

from ._vendor.component_config import Component, ComponentBase, ComponentModel

__all__ = ["Brick", "Stack", "Passthrough", "Instructions", "studs_of"]

Instructions = ComponentModel
"""The instruction booklet: a build written down as data, not code.

This is Microsoft's `ComponentModel`, renamed for the lab. Same class,
byte-identical source, sitting in `bausatz/_vendor/component_config.py`.
"""


class Brick[TIn, TOut](BaseModel, ComponentBase[BaseModel], Component[BaseModel]):
    """A brick takes one `TIn` and returns one `TOut`.

    `TIn` and `TOut` are the **studs**. They are the reason a brick either snaps
    onto the next one or does not. In LEGO the studs are physical, so a wrong
    fit is obvious in your hands. Here the studs are types, so a wrong fit is
    obvious to `pyright` — but only if you actually run it.

    To build your own brick you write three things and nothing else:

        class ShoutTheName(Brick[list[Order], list[Order]]):   # 1. the studs
            '''Uppercases every customer name.'''
            suffix: str = "!"                                  # 2. the knobs

            def apply(self, orders):                           # 3. the work
                return [o.model_copy(update={"customer": o.customer.upper() + self.suffix})
                        for o in orders]

    You do not register it. You do not write a config class. You do not write
    serialisation code. Subclassing wires all of that up — see
    `__init_subclass__` below, and lab 04.
    """

    model_config = {"frozen": True}
    """Frozen: a brick cannot be changed after it is made.

    This is not fussiness. A brick you can mutate is a brick whose instruction
    booklet can go stale — the paper would say one thing and the object another.
    Freezing makes that impossible instead of merely discouraged.
    """

    # --- the Component contract, filled in automatically for every subclass ---
    component_type: ClassVar[str] = "brick"
    # `ClassVar` because pydantic would otherwise take this for a data field
    # and demand a value every time you build a brick.
    component_config_schema: ClassVar[type[BaseModel]] = BaseModel
    component_provider_override: ClassVar[str | None] = None

    def __init_subclass__(cls, **kw: Any) -> None:
        """Auto-wire every new brick into the Component machinery.

        A brick is its own config: the fields you declare *are* the settings,
        so the class doubles as its own schema. Most component systems make you
        write a separate config class and two conversion methods. We collapse
        that to zero by pointing the schema at the class itself.

        Anything the class body declares explicitly wins — see `Stack`, which
        needs a real config class because its parts are themselves bricks.
        """
        # Must run BEFORE super(), which is where the vendored code checks that
        # these class variables exist and warns if they don't.
        if "component_config_schema" not in cls.__dict__:
            # The suppression names the exact rule it silences, on the exact
            # line that trips it. That is the difference between a decision and
            # a mess: a bare `# pyright: ignore` here would also hide the next
            # four bugs someone writes in this method.
            cls.component_config_schema = cls  # pyright: ignore[reportIncompatibleVariableOverride]
        if "component_provider_override" not in cls.__dict__:
            cls.component_provider_override = f"{cls.__module__}.{cls.__qualname__}"
        super().__init_subclass__(**kw)

        from .catalog import add_part

        add_part(cls)

    # --- the one method you implement ---

    def apply(self, value: TIn, /) -> TOut:
        """Do the work. Pure: same input, same output, no surprises.

        The `/` marks everything before it as positional-only, which is what
        lets your brick call the parameter `orders` or `totals` instead of
        `value`. Without it, renaming a parameter you override is a type error
        — someone could be calling `apply(value=...)` by name.
        """
        raise NotImplementedError(f"{type(self).__name__} has studs but no apply()")

    # --- snapping ---

    def snap[TNext](self, other: Brick[TOut, TNext]) -> Brick[TIn, TNext]:
        """Snap another brick onto this one and get back **a brick**.

        Note the return type. Two bricks snapped together are not a "pipeline"
        or a "chain" or some new second-class thing — they are a brick, with the
        outer studs of the pair. That is why you can snap a five-brick assembly
        onto a three-brick assembly without anyone writing code for that case.
        """
        return Stack(parts=[*self._parts(), *other._parts()])

    def __or__[TNext](self, other: Brick[TOut, TNext]) -> Brick[TIn, TNext]:
        """`a | b` is exactly `a.snap(b)`.

        `|` is not magic and it is not a new language feature. Python looked for
        a method named `__or__` and found this one. That is the entire trick.
        Every operator you have ever used is a method with an odd name.
        """
        return self.snap(other)

    def run[T](self: Brick[None, T]) -> T:
        """Run a finished build.

        The `self:` annotation is the interesting part: this method only exists
        on bricks whose input studs are `None` — that is, builds that start with
        a source and need nothing handed to them. Ask a half-finished build to
        `.run()` and the type checker says no. Try it (lab 01).
        """
        return self.apply(None)

    # --- plumbing ---

    def _parts(self) -> list[Brick[Any, Any]]:
        return [self]

    def _to_config(self) -> BaseModel:
        return self

    @classmethod
    def _from_config(cls, config: BaseModel) -> Self:
        return config  # type: ignore[return-value]

    def instructions(self) -> Instructions:
        """Write this build down as data. See `Stack.rebuild` for the way back."""
        return self.dump_component()

    def blueprint(self) -> str:
        """Draw this build as a diagram. Import-free, prints anywhere."""
        from .blueprint import draw

        return draw(self)


class StackConfig(BaseModel):
    """A stack's settings are *other bricks' instruction booklets*.

    This is the part worth staring at. A booklet can contain booklets, so one
    piece of JSON describes an arbitrarily deep build. Nothing in the framework
    special-cases depth.
    """

    parts: list[Instructions]


class Stack[TIn, TOut](Brick[TIn, TOut]):
    """Several bricks in a row, behaving as one brick."""

    parts: list[SkipValidation[Brick[Any, Any]]]
    """`SkipValidation` because a stack holds *your* bricks, not copies of them.

    Without it, pydantic would helpfully rebuild each part as a plain `Brick`,
    reading the fields it knows about and dropping the subclass — every part
    would arrive with its `apply()` amputated. Helpfulness you did not ask for
    is just damage with good manners.
    """

    # Declared explicitly, so __init_subclass__ leaves them alone: a stack is
    # the one brick that cannot be its own config.
    component_config_schema: ClassVar[type[BaseModel]] = StackConfig
    component_provider_override: ClassVar[str | None] = "bausatz.brick.Stack"

    def apply(self, value: TIn, /) -> TOut:
        out: Any = value
        for part in self.parts:
            out = part.apply(out)
        return cast(TOut, out)

    def _parts(self) -> list[Brick[Any, Any]]:
        return list(self.parts)

    def _to_config(self) -> StackConfig:
        return StackConfig(parts=[p.instructions() for p in self.parts])

    @classmethod
    def _from_config(cls, config: StackConfig) -> Self:  # pyright: ignore[reportIncompatibleMethodOverride]
        # Narrower than the base's `BaseModel` on purpose: this is the one
        # brick whose config is a separate class. The loader only ever calls
        # this with the schema declared above, so the narrowing is sound —
        # but the checker cannot see that, so we say so out loud.
        return cls(parts=[Brick.load_component(p, Brick) for p in config.parts])

    @staticmethod
    def rebuild(instructions: Instructions | dict[str, Any]) -> Brick[Any, Any]:
        """Turn an instruction booklet back into a working build.

        `rebuild(x.instructions())` gives you something that behaves exactly
        like `x`. That sentence is a *property* — it is true for every brick,
        including ones that do not exist yet. Lab 03 turns it into a test.

        The return type is `Brick[Any, Any]`, and that is honest rather than
        lazy: the booklet is data that arrived at runtime, so nobody can know
        its studs before reading it. `Any` here marks a real edge of knowledge.
        Everywhere else in this kit, `Any` would be a place someone gave up.
        """
        return cast("Brick[Any, Any]", Brick.load_component(instructions, Brick))


class Passthrough[T](Brick[T, T]):
    """Does nothing, on purpose.

    A brick that changes nothing sounds useless. It is the most interesting
    brick in the box — see lab 03. (Ask yourself: what is `+ 0` for?)
    """

    def apply(self, value: T, /) -> T:
        return value


def studs_of(brick: Brick[Any, Any] | type[Brick[Any, Any]]) -> tuple[str, str]:
    """Read a brick's declared input and output studs, as text.

    Introspection, not magic: writing `class AddVat(Brick[float, float])`
    records `float, float` on the class, and we read it back out. A stack's
    studs are the first brick's input and the last brick's output — exactly
    what your hands would tell you about a row of real bricks.
    """
    if isinstance(brick, Stack) and brick.parts:
        return studs_of(brick.parts[0])[0], studs_of(brick.parts[-1])[1]

    cls = brick if isinstance(brick, type) else type(brick)
    for ancestor in getattr(cls, "__mro__", ()):
        meta = getattr(ancestor, "__pydantic_generic_metadata__", None)
        if meta and meta.get("origin") is Brick and len(meta.get("args", ())) == 2:
            takes, gives = meta["args"]
            return _type_name(takes), _type_name(gives)

    # non-pydantic generics, kept so the helper works on plain classes too
    for base in getattr(cls, "__orig_bases__", ()):
        origin = get_origin(base)
        if origin is not None and isinstance(origin, type) and issubclass(origin, Brick):
            args = get_args(base)
            if len(args) == 2:
                return _type_name(args[0]), _type_name(args[1])
    return "?", "?"


def _type_name(t: Any) -> str:
    if t is None or t is type(None):
        return "nothing"
    if isinstance(t, type):
        return t.__name__
    return str(t).replace("typing.", "").replace("bausatz.orders.", "")
