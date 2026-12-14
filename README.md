# MULTIMODAL-MEMORY-BOT — Long-Term Multimodal Memory Bot

## Status: Demonstration — small scale

A personal assistant demo that remembers past visual and auditory
interactions over time — as an episode diary of plain files on this
device. You show it things and tell it things; days later you ask
"what did I show you about…?" and it answers from its diary, quoting
the episode with its citation. Memory you can inspect.

This status is only as far as the recorded run proves (see
`docs/DEMO-RESULTS.md`).

## Why this foundation stands

Ordered by founder Nick Santiago on December 14, 2026, as one of the
practical multimodal builds for future use. It stands beside the
other multimodal foundation repositories created that day, paired
with M3-AGENT — one shared engine, two houses. The diary is plain,
readable files owned by the user, in the spirit of SG SOCIAL
CIRCLE's law: the member's data lives in the member's own place.

## What works (proven by the run)

- **An episode diary as a plain file.** `episodes.jsonl` holds 16
  episodes (2026-09-06 to 2026-11-22), one readable line each: date,
  people, place, text note, and — on some episodes — an image
  caption and/or an audio transcript. The sample life is original and
  fictional: a family home with Ana, Ben, Grandma Rosa, Milo and
  neighbour Sofia.
- **Recall with citations.** A question is matched against the stored
  episodes (TF-IDF word matching, the same pattern as our Wave 1
  RAG-ANYTHING) and the best episode is quoted word for word with its
  citation, like `[E05 · 2026-09-22]`, plus a note of which stored
  field matched.
- **Multimodal fields really count.** One test question can only be
  answered from an image caption (the blue watering can beside the
  terracotta pots) and one only from an audio transcript (the secret
  of Rosa's pumpkin soup). Both pass.
- **Honest "not in memory".** A question about something never stored
  is answered plainly — no guessing.
- **Adding truly persists.** The `add` command appends a new episode
  to the plain file; a fresh run reads it back and recalls it. The
  test proves this on a temporary copy, so the shipped sample stays
  clean.
- **Timeline and summary.** Episodes listed in date order; people,
  places and dates counted from the stored notes.
- **Filters.** Recall can be narrowed by person and by date range.

## How to run

Pure Python 3 standard library. No installs, no network, nothing
leaves the device.

```
python3 memory.py timeline
python3 memory.py summary
python3 memory.py recall "What is the secret of Rosa's pumpkin soup?"
python3 memory.py recall "dumplings" --person Rosa
python3 memory.py recall "garden" --after 2026-10-01 --before 2026-10-31
python3 memory.py add --date 2026-11-25 --people "Milo Alvarez, Ben Alvarez" \
    --place "Garden" --text "What happened, in plain words." \
    --caption "Optional stored photo caption." \
    --transcript "Optional stored voice transcript."
python3 run_demo.py            # the full test harness
python3 run_demo.py --write    # tests + refresh docs/DEMO-RESULTS.md
```

Use `--file other-episodes.jsonl` before the command to keep a
separate diary file.

## Tested — real numbers

Run on December 15, 2026 (`python3 run_demo.py --write`, full record
in `docs/DEMO-RESULTS.md`):

- 16 shipped episodes; 4 carry an image caption, 2 carry an audio
  transcript.
- **10/10 checks passed**: 9 recall questions (each checked for the
  expected episode as top citation and expected words in the quoted
  answer), including the caption-only question, the transcript-only
  question and the not-in-memory question, plus 1 add-then-recall
  persistence check on a temporary copy.

## Honest ceilings — read this plainly

- **Recall is retrieval over stored notes, not machine learning.**
  No learning, no training and no language model is in this edition.
  The program does not understand; it matches words and quotes
  records.
- **Captions and transcripts are stored text descriptions.** No
  vision model and no speech model runs in this edition, and this is
  not a continuously perceiving agent. A photo or a voice note must
  first be turned into words by a person or another tool; this demo
  remembers the words.
- Word matching has word-matching limits: a question using none of
  the stored words will honestly answer "Not in memory", even if a
  human would see the connection.
- Small, scripted demonstration: 16 fictional episodes prove the
  road, not a lifetime of memory.

## Upstream credit

This foundation is inspired by **M3-Agent (ByteDance-Seed/m3-agent)**,
credited by name. License: Apache 2.0. No upstream code was copied,
forked, or cloned into this repository. Any future working edition
must honour the upstream license and credit the upstream project
plainly.

## In this repository

- `README.md` — this paper
- `memory.py` — the memory engine and command line (our own code)
- `episodes.jsonl` — the sample episode diary, plain and editable
- `run_demo.py` — test harness (10 checks, PASS/FAIL)
- `docs/DEMO-RESULTS.md` — the recorded real run
- `docs/WAVE-PLAN.md` — the Wave 2 plan and its true results
- `docs/FOUNDATION-NOTES.md` — the founding notes, kept as written
- `LICENSE-NOTE.md` — whose words are whose, in plain language

---
QUENNE Initiative · SAFEWAY GUARDIAN family · Every invention tells a
story. Every story protects a life.

*Founded December 14, 2026. Demonstration edition built December 15,
2026 — small scale, honestly labelled.*
