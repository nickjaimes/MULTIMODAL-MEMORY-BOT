# Wave Plan — MULTIMODAL-MEMORY-BOT

Part of the **Multimodal Foundations Program** (founder's order, Dec 15, 2026):
build the buildable foundation repositories into working editions, in waves,
honestly labelled at their true scale. Wave 1 (LOCALMIND / PRIVATE-DOCUMENT-QA,
MINICPM-OCR, RAG-ANYTHING) was built first. This repository is **Wave 2**,
paired with M3-AGENT — one engine, two repos.

## Wave 2 target — demonstration scale

The practical edition of the memory idea, inspired by M3-Agent
(ByteDance-Seed/m3-agent, Apache 2.0 — credit stands in the README):

- A small assistant demo: you show it things and tell it things across a
  session of episodes (photos with notes, short voice/typed entries); it
  keeps an episode diary on the device.
- Days later in the demo script, you ask "what did I show you about…?" and it
  answers from its diary with the episode cited — the same honesty pattern as
  the fleet's other houses: memory you can inspect.
- The diary is plain, readable files owned by the user — in the spirit of
  SG SOCIAL CIRCLE's law: the member's data lives in the member's own place.

## Evidence required before any status change

- A recorded demo run: episodes in, diary files out, recall questions
  answered with correct episode citations.
- README status changes only to what the run proves, labelled
  **"Demonstration — small scale"**.

## Honest ceilings

- Small, scripted demonstration — not a continuously perceiving agent.
- Recall is retrieval over stored notes, not machine learning; the edition
  will say so in plain words.

*Plan written Dec 15, 2026. Status remains: foundation — not yet built.*

## True results — December 15, 2026

Built and run locally on December 15, 2026, on the same shared
engine as its pair M3-AGENT, with its own branding and sample life.
Full record: `docs/DEMO-RESULTS.md`.

- **Episode diary:** `episodes.jsonl`, 16 original fictional
  episodes of a family home (2026-09-06 to 2026-11-22), each with
  date, people, place and text note; 4 carry an image caption and 2
  an audio transcript, both stored text descriptions. Plain lines,
  readable and editable by hand, owned by the user.
- **Recall:** TF-IDF word matching over the stored episodes (Wave 1
  RAG-ANYTHING pattern, our own code), answers quoted word for word
  with episode id + date citations. Person and date-range filters,
  a timeline listing, and an `add` command that appends to the plain
  file are included.
- **Evidence run:** `python3 run_demo.py --write` — **10/10 checks
  passed**: 9 recall questions with expected top citation and
  expected words (including one answerable only from an
  image-caption field, one only from an audio-transcript field, and
  one not-in-memory question answered honestly), plus 1
  add-then-recall persistence check on a temporary copy.
- **Status now:** Demonstration — small scale, exactly as far as
  that run proves.
- **Honest ceilings, unchanged:** small, scripted demonstration —
  not a continuously perceiving agent. Recall is retrieval over
  stored notes, not machine learning; captions and transcripts are
  stored text, and no vision or speech model runs in this edition.
