#!/usr/bin/env python3
"""
MULTIMODAL-MEMORY-BOT — test and demo harness.

Runs real recall questions against the shipped episodes.jsonl and
checks, for each one, that the expected episode is the top citation
and that the expected words appear in the quoted answer. One question
can only be answered from an image-caption field, one only from an
audio-transcript field, and one is not in memory at all and must be
answered honestly. A final check adds a new episode to a temporary
copy of the file and recalls it, proving persistence without touching
the shipped sample.

Usage:
  python3 run_demo.py           # print PASS/FAIL results
  python3 run_demo.py --write   # also save docs/DEMO-RESULTS.md

Exit code is 0 only if every check passes.
"""
import os
import shutil
import sys
import tempfile

import memory

BASE = os.path.dirname(os.path.abspath(__file__))

# (question, expected episode id or None for "not in memory", words that
#  must appear in the answer, what this check proves)
QUESTIONS = [('Who taught Milo to fold dumplings, and what was in the filling?',
  'E01',
  ['Rosa', 'chives'],
  'plain text-note recall with citation'),
 ('What did the photo show beside the terracotta pots in the garden?',
  'E02',
  ['blue watering can'],
  'answerable only from the image-caption field'),
 ("What is the secret of Rosa's pumpkin soup?",
  'E05',
  ['sesame oil', 'white pepper'],
  'answerable only from the audio-transcript field'),
 ('What did Ben and Milo build with a drawbridge?',
  'E03',
  ['cardboard castle'],
  'recall across weeks of episodes'),
 ("What happened with Milo's science fair volcano?",
  'E06',
  ['volcano', 'foam'],
  'text-note recall, different place'),
 ('What was the largest sweet potato shaped like?',
  'E12',
  ['duck', 'Captain Quack'],
  'specific detail recall with citation'),
 ("What did Ben repair on Milo's bicycle?",
  'E13',
  ['bell', 'brake pads'],
  'late-episode recall'),
 ('What was the name of the dragon in the chapter Milo read aloud?',
  'E15',
  ['Ember'],
  'long-term recall near the end of the diary'),
 ('What password did the astronaut use on the moon cheese station?',
  None,
  ['Not in memory'],
  'not in memory: must say so, not guess')]

# (episode to add to a temp copy, question, words that must appear)
PERSISTENCE = ({'audio_transcript': '',
  'date': '2026-11-25',
  'image_caption': '',
  'people': ['Milo Alvarez', 'Ben Alvarez'],
  'place': 'Garden',
  'text': "Milo's green kite got stuck in the pine tree, and Ben freed it with the "
          'tall ladder while Milo held the string.'},
 'Where did the green kite get stuck?',
 ['green kite', 'pine tree'])


def run_checks():
    episodes = memory.load_episodes()
    rows, samples = [], []
    for question, expected_id, keywords, proves in QUESTIONS:
        answer, results = memory.recall(question, episodes)
        top_id = results[0][1]["id"] if results else None
        score = results[0][0] if results else 0.0
        if expected_id is None:
            ok = top_id is None and "Not in memory" in answer
        else:
            ok = (top_id == expected_id
                  and all(k.lower() in answer.lower() for k in keywords))
        rows.append({"question": question, "expected": expected_id or "— (none)",
                     "got": top_id or "— (none)", "score": score,
                     "keywords": ", ".join(keywords), "proves": proves,
                     "ok": ok})
        samples.append(answer)

    # Persistence: add to a temporary copy, never the shipped sample.
    add_args, question, keywords = PERSISTENCE
    with tempfile.TemporaryDirectory() as tmp:
        tmp_file = os.path.join(tmp, "episodes.jsonl")
        shutil.copyfile(memory.DEFAULT_FILE, tmp_file)
        new_ep = memory.add_episode(tmp_file, **add_args)
        reloaded = memory.load_episodes(tmp_file)
        answer, results = memory.recall(question, reloaded)
        top_id = results[0][1]["id"] if results else None
        ok = (top_id == new_ep["id"]
              and all(k.lower() in answer.lower() for k in keywords)
              and len(reloaded) == len(episodes) + 1)
        rows.append({"question": f"[add-then-recall] {question}",
                     "expected": new_ep["id"], "got": top_id or "— (none)",
                     "score": results[0][0] if results else 0.0,
                     "keywords": ", ".join(keywords),
                     "proves": "add appends to the plain file; a fresh load recalls it",
                     "ok": ok})
        samples.append(answer)
    return episodes, rows, samples


def report(episodes, rows, samples):
    passed = sum(1 for r in rows if r["ok"])
    lines = [f"MULTIMODAL-MEMORY-BOT demo — {len(episodes)} shipped episodes, "
             f"{episodes[0]['date']} to {episodes[-1]['date']}", ""]
    for r in rows:
        mark = "PASS" if r["ok"] else "FAIL"
        lines.append(f"[{mark}] {r['question']}")
        lines.append(f"       expected {r['expected']}, got {r['got']} "
                     f"(score {r['score']:.3f}); words checked: {r['keywords']}")
        lines.append(f"       proves: {r['proves']}")
    lines += ["", f"Result: {passed}/{len(rows)} checks passed."]
    return "\n".join(lines), passed


def write_results(episodes, rows, samples):
    passed = sum(1 for r in rows if r["ok"])
    captions = sum(1 for e in episodes if e.get("image_caption"))
    transcripts = sum(1 for e in episodes if e.get("audio_transcript"))
    lines = [
        "# Demo Results — MULTIMODAL-MEMORY-BOT",
        "",
        "Real run of `python3 run_demo.py --write` on December 15, 2026, "
        "on the founder's machine, pure Python standard library. "
        "The sample episodes are original and fictional, written for this demo.",
        "",
        f"- Episodes in the shipped `episodes.jsonl`: **{len(episodes)}** "
        f"({episodes[0]['date']} to {episodes[-1]['date']})",
        f"- Episodes carrying an image caption (stored text): **{captions}**",
        f"- Episodes carrying an audio transcript (stored text): **{transcripts}**",
        f"- Checks passed: **{passed}/{len(rows)}** "
        f"({len(rows) - 1} recall questions + 1 add-then-recall persistence check)",
        "",
        "| # | Question | Expected | Got | Score | Result | What it proves |",
        "|---|----------|----------|-----|-------|--------|----------------|",
    ]
    for i, r in enumerate(rows, 1):
        lines.append(f"| {i} | {r['question']} | {r['expected']} | {r['got']} "
                     f"| {r['score']:.3f} | {'PASS' if r['ok'] else 'FAIL'} "
                     f"| {r['proves']} |")
    lines += ["", "## Sample answers, exactly as printed", ""]
    for answer in (samples[1], samples[2], samples[-2]):
        lines += ["```", answer, "```", ""]
    lines += [
        "## Honest reading of these numbers",
        "",
        "Recall is TF-IDF word matching over stored notes, and answers quote "
        "the stored episode with its citation. No learning, no training and "
        "no language model is involved. Captions and transcripts are stored "
        "text descriptions; no vision or speech model ran. A question whose "
        "words do not appear in any episode is answered \"Not in memory\" "
        "rather than guessed.",
        "",
    ]
    path = os.path.join(BASE, "docs", "DEMO-RESULTS.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def main(argv):
    episodes, rows, samples = run_checks()
    text, passed = report(episodes, rows, samples)
    print(text)
    if "--write" in argv:
        print(f"\nSaved {write_results(episodes, rows, samples)}")
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
