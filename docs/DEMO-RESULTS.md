# Demo Results — MULTIMODAL-MEMORY-BOT

Real run of `python3 run_demo.py --write` on December 15, 2026, on the founder's machine, pure Python standard library. The sample episodes are original and fictional, written for this demo.

- Episodes in the shipped `episodes.jsonl`: **16** (2026-09-06 to 2026-11-22)
- Episodes carrying an image caption (stored text): **4**
- Episodes carrying an audio transcript (stored text): **2**
- Checks passed: **10/10** (9 recall questions + 1 add-then-recall persistence check)

| # | Question | Expected | Got | Score | Result | What it proves |
|---|----------|----------|-----|-------|--------|----------------|
| 1 | Who taught Milo to fold dumplings, and what was in the filling? | E01 | E01 | 0.470 | PASS | plain text-note recall with citation |
| 2 | What did the photo show beside the terracotta pots in the garden? | E02 | E02 | 0.443 | PASS | answerable only from the image-caption field |
| 3 | What is the secret of Rosa's pumpkin soup? | E05 | E05 | 0.479 | PASS | answerable only from the audio-transcript field |
| 4 | What did Ben and Milo build with a drawbridge? | E03 | E03 | 0.314 | PASS | recall across weeks of episodes |
| 5 | What happened with Milo's science fair volcano? | E06 | E06 | 0.336 | PASS | text-note recall, different place |
| 6 | What was the largest sweet potato shaped like? | E12 | E12 | 0.453 | PASS | specific detail recall with citation |
| 7 | What did Ben repair on Milo's bicycle? | E13 | E13 | 0.287 | PASS | late-episode recall |
| 8 | What was the name of the dragon in the chapter Milo read aloud? | E15 | E15 | 0.487 | PASS | long-term recall near the end of the diary |
| 9 | What password did the astronaut use on the moon cheese station? | — (none) | — (none) | 0.000 | PASS | not in memory: must say so, not guess |
| 10 | [add-then-recall] Where did the green kite get stuck? | E17 | E17 | 0.388 | PASS | add appends to the plain file; a fresh load recalls it |

## Sample answers, exactly as printed

```
Question: What did the photo show beside the terracotta pots in the garden?

Best match — episode E02 · 2026-09-10 · Garden · people: Ana Alvarez (score 0.443)
  Note: "Ana planted tomato seedlings along the sunny fence and tied each stem loosely to a bamboo stick."
  Image caption (stored text): "Photo caption: a blue watering can stands beside terracotta pots on the garden path."
  Matched in: place, image caption (stored text).
  Citation: [E02 · 2026-09-10]

Other possible matches:
  - [E07 · 2026-10-02] Garden (score 0.123)
  - [E01 · 2026-09-06] Kitchen (score 0.123)
```

```
Question: What is the secret of Rosa's pumpkin soup?

Best match — episode E05 · 2026-09-22 · Kitchen · people: Rosa Alvarez (score 0.479)
  Note: "Rosa left a voice note in the kitchen while the evening soup simmered on the stove."
  Audio transcript (stored text): "Rosa said: the secret of my pumpkin soup is toasted sesame oil and a pinch of white pepper at the very end."
  Matched in: text note, people, audio transcript (stored text).
  Citation: [E05 · 2026-09-22]

Other possible matches:
  - [E09 · 2026-10-11] Market (score 0.087)
```

```
Question: What password did the astronaut use on the moon cheese station?

Not in memory: no stored episode matches that question well enough, so I will not guess. (16 episodes were searched.)
```

## Honest reading of these numbers

Recall is TF-IDF word matching over stored notes, and answers quote the stored episode with its citation. No learning, no training and no language model is involved. Captions and transcripts are stored text descriptions; no vision or speech model ran. A question whose words do not appear in any episode is answered "Not in memory" rather than guessed.
