# The labs

Do them in order. Each one breaks something the previous one built, on purpose.

Roughly 20–30 minutes each. Every lab is a file you run; the exercises are in
comments, and the broken code is commented out with instructions to uncomment
it, so the repository stays green until you make it fail yourself.

| # | File | The question it answers |
| --- | --- | --- |
| 00 | `lab00_the_script_that_works.py` | The AI-written script works. So what is missing? |
| 01 | `lab01_studs.py` | Why won't the wrong brick go on — and who told me before I ran it? |
| 02 | `lab02_settings_are_data.py` | Where should bad input die? |
| 03 | `lab03_write_it_down.py` | How do I send someone *exactly* what I ran? |
| 04 | `lab04_build_your_own.py` | What does it cost someone else to extend my code? |
| 05 | `lab05_the_provider_is_a_door.py` | Who else can use the extension point I just built? |
| 06 | `lab06_the_real_thing.md` | Was any of this real? |

## Do lab 00 properly

It is the only lab with no new syntax in it, and it is the one that makes the
rest land. Its five change requests are what the whole kit is an answer to. If
you skip it, labs 01–05 will look like ceremony invented by someone who enjoys
ceremony.

## The two commands

```bash
uv run pytest     # does it work?
uv run pyright    # does it make sense?
```

The second is the one you are not used to. It is this repository's `javac`.
See `docs/from-java.md`.

## Answers

There are none written down, deliberately. Every exercise is checkable by
running something — `pytest`, `pyright`, or the file itself. If you cannot tell
whether you got it right, that is the exercise.
