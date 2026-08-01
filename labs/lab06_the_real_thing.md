# LAB 06 — You have been using production code the whole time

Open `src/bausatz/_vendor/component_config.py`.

That file is not a teaching imitation. It is copied, byte for byte, out of
[microsoft/autogen](https://github.com/microsoft/autogen), where it is the
configuration system for a multi-agent framework with tens of thousands of
users. Check it yourself:

```bash
shasum -a 256 src/bausatz/_vendor/component_config.py
# compare with PROVENANCE.md
```

Everything you did in labs 01–05 ran through it. `Brick` is a thin wrapper
around `Component` and `ComponentBase`. `instructions()` is `dump_component()`.
`rebuild()` is `load_component()`. The booklet is `ComponentModel`. The name
change was for the metaphor; the machinery is theirs.

---

## The five ideas, in their real names

| The kit calls it | AutoGen calls it | Where |
| --- | --- | --- |
| the booklet | `ComponentModel` | `component_config.py:18` |
| a brick's settings schema | `ComponentSchemaType.component_config_schema` | `:310` |
| writing a build down | `ComponentToConfig.dump_component()` | `:145` |
| following the booklet | `ComponentLoader.load_component()` | `:195` |
| the door, and its allowlist | `_get_trusted_namespaces()` | `:65` |

Two things we simplified, and you should know which:

1. **A brick is its own config.** Real AutoGen components declare a *separate*
   pydantic class and write `_to_config()` / `_from_config()` by hand. We point
   the schema at the class itself (`Brick.__init_subclass__`), which removes
   about fifteen lines per brick. Their way survives a component whose settings
   are not its fields; ours does not. Our own `Stack` is exactly that case —
   look at how it opts out.

2. **Everything here is synchronous.** AutoGen is `async` throughout, because
   its components call models over the network. Nothing else differs.

---

## Go and read

You have a sparse clone at `~/PythonProjects/autogen`. If not:

```bash
git clone --filter=blob:none --sparse https://github.com/microsoft/autogen.git
cd autogen && git sparse-checkout set python/packages/autogen-ext
```

**Read these three, in this order.** They are the same three parts you have
written five times each:

1. `python/packages/autogen-ext/src/autogen_ext/cache_store/diskcache.py`
   — the smallest real component in the repository. Find the studs, the knobs,
   and the work. It will take you two minutes, and that is the point.

2. `python/packages/autogen-ext/src/autogen_ext/models/cache/_chat_completion_cache.py`
   — look at `ChatCompletionCacheConfig` (line 24): its fields are
   `ComponentModel`. A component whose settings are other components. That is
   your `Stack`, in production, wrapping a language-model client in a cache.

3. `python/packages/autogen-ext/src/autogen_ext/code_executors/docker/_docker_code_executor.py:137`
   — `component_provider_override` written by hand. Ask why they bothered.
   (Hint: the class lives in `..._docker_code_executor`, with an underscore.
   What would `dump_component()` have written into a booklet that has to keep
   working after they rename that private module?)

---

## The exercise

Pick **one** integration from `autogen_ext` you have heard of — Anthropic,
Ollama, Redis, ChromaDB, Docker, MCP. Open it and answer, in writing:

1. What are its studs? (Which abstract class does it implement — its `Memory`,
   `ChatCompletionClient`, `CodeExecutor`?)
2. What are its knobs? (The config fields.)
3. What does `dump_component()` produce for it — and what does it deliberately
   leave out? *Look for the API key.*

Question 3 is the interesting one, and it is a real design problem, not a quiz.
A booklet is meant to be shareable. A booklet is also meant to rebuild the
thing exactly. An API key is required to rebuild and catastrophic to share.
Find out what they chose. Then decide whether you agree.

---

## What you actually learned

Not "the Component pattern". Five things that outlive it:

- **A type is a shape, and a machine can check shapes before you run** — for
  free, in a language people told you does not do that.
- **Parse at the edge.** Make the outside world into objects that cannot be
  wrong, once, and everything downstream gets to be simple.
- **Configuration is data.** Data can be printed, diffed, mailed, versioned and
  reproduced. Behaviour buried in a loop can only be re-read.
- **A property beats a hundred examples.** `rebuild(x.instructions()) == x` is
  fifteen lines and tests code that does not exist yet.
- **Every extension point is a door.** Default deny, allowlist, and be most
  suspicious of the error message that tells you how to open it.

An AI will write you all of this on request. What it cannot do is notice, on
your behalf, that the report has been quietly wrong since March. That part is
still the job — and it is the whole job.
