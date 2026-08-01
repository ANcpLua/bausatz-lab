# If you learned OOP in Java

You know more of this than you think. Most of what follows is spelling.

## The translation table

| Java | Python | Note |
| --- | --- | --- |
| `interface Brick<I, O>` | `class Brick[TIn, TOut]` | PEP 695 syntax, Python 3.12+. Same idea, same variance rules. |
| `List<Order>` | `list[Order]` | Square brackets instead of angle. |
| `implements CodeExecutor` | `class X(CodeExecutor)` | Python has no `implements`; inheritance and interface-implementation are the same keyword. |
| `abstract class` | `abc.ABC` | Or a `Protocol`, which is better — see below. |
| `@Override` | nothing | The type checker verifies overrides; there is no annotation. |
| `final` field | `model_config = {"frozen": True}` | Per class, not per field. |
| `record Order(...)` | `class Order(BaseModel)` | Both are data carriers with generated equality. Pydantic also *validates*. |
| `enum Status` | `Literal["paid", "open", "cancelled"]` | Lighter, and a plain `str` at runtime. |
| `javac` | `pyright` | **Separate program. You must run it.** This is the one that trips people. |
| `Optional<T>` | `T \| None` | Python's is checked at the type level, not a wrapper object. |
| `Object` | `Any` | And just like `Object`, using it means you gave up. |
| `Class.forName(name)` | `importlib.import_module(path)` | Both load code named by a string. Both are a security boundary. |

## The three real differences

**1. The checker does not run itself.**

In Java, `javac` runs and nothing ships until it is happy. In Python, the
program runs whether or not the types make sense — `pyright` is a separate tool
you invoke.

This is why people say "Python has no types" and then write `dict[str, Any]`
everywhere. Python's type system is, if anything, *more* expressive than
Java's. It is simply opt-in. This repository opts in:

```bash
uv run pyright        # this is your javac
```

Put it in CI on day one, or it will never happen.

**2. Composition is the default, not the fallback.**

Java teaching leans on inheritance: `class SavingsAccount extends Account`. It
is the first tool you reach for, and by the third year you have a hierarchy
nobody can change.

Look at how this kit adds behaviour. `Stack` does not extend `AddVat`. Nothing
extends anything except the one base that defines the shape. New behaviour
arrives by putting bricks *next to* each other:

```python
report = LoadOrders(path=...) | DropCancelled() | AddVat(percent=20)
```

The rule worth taking with you: **inherit to declare a shape, compose to build
behaviour.** `Brick` is inherited because it says what a brick *is*. Everything
else is snapped together.

**3. `Protocol` beats `interface`.**

Java interfaces are *nominal*: a class implements `Comparable` only if it says
so. If a library ships a class that has the right methods but does not name
your interface, you are stuck writing an adapter.

Python's `Protocol` is *structural*: anything with the right shape qualifies,
retroactively, without the author knowing you exist.

```python
from typing import Protocol

class Renderable(Protocol):
    def render(self) -> str: ...

def show(thing: Renderable) -> None:   # any object with .render() -> str
    print(thing.render())
```

No registration, no inheritance, still fully checked. When you want to accept
"anything shaped like this", reach for `Protocol` — this is the tool Java does
not have and the one worth learning properly.

## The habit to unlearn

In Java, this is normal:

```java
public class OrderService {
    private final Repository repo;
    public OrderService(Repository repo) { this.repo = repo; }
    public List<Order> process(List<Order> orders) { ... }
}
```

A noun-shaped class holding a verb. `OrderService`, `ReportManager`,
`DataHelper`, `PipelineProcessor` — classes that are not things, but places to
put functions, because Java had nowhere else to put them.

Python has somewhere else: a function. Make a class when there is **state worth
naming** — settings, identity, something to carry. `AddVat(percent=20)` is a
class because `20` is state, and because being a value is what lets it get
written into a booklet.

If your class has one method and no fields, it was a function wearing a costume.

## What "compiler enforced" is actually worth

The phrase sounds like bureaucracy. It is the opposite: it is how you stop
holding things in your head.

The pipeline in lab 01 has seven bricks. Nobody wrote down that it produces a
`str` from nothing — `pyright` worked it out, and it will re-work it out every
time anyone edits it, forever, in under a second. Rearrange the bricks at 17:45
on a Friday and it will tell you before you have finished typing.

That is not a constraint on you. It is the part of the job you no longer have
to do.
