#!/usr/bin/env python3
"""
MULTIMODAL-MEMORY-BOT — demonstration edition, small scale.
A family memory bot: an episode diary of home life, kept on the device and recalled with citations.

Our own small implementation, written for the QUENNE multimodal
foundations program. No upstream code is used. Pure Python standard
library only. Nothing leaves this device; there are no network calls.

What it does
------------
- Keeps episodic memory as plain, human-readable lines in
  episodes.jsonl — one episode per line, easy to read and edit by hand.
- Each episode has a date, people, a place and a text note, and may
  also carry an image caption and/or an audio transcript. Those two
  fields are stored text descriptions only: no vision model and no
  speech model runs in this edition.
- "recall" answers a question by TF-IDF word matching over the stored
  episodes (the same retrieval pattern as our Wave 1 RAG-ANYTHING),
  then quotes the best episode word for word with its citation
  (episode id + date). If nothing matches well enough, it says so
  plainly instead of guessing.
- "add" appends a new episode to the plain file, so the memory truly
  persists between runs. "timeline" lists episodes in date order.
  "summary" counts people, places and dates — simple counting over
  the stored notes, nothing more.

Honest ceiling: this is retrieval over stored notes. There is no
learning, no training and no language model in this edition. The
program does not understand; it matches words and quotes records.

Usage
-----
  python3 memory.py timeline
  python3 memory.py summary
  python3 memory.py recall "what did we do at the river gate?"
  python3 memory.py recall "medicine box" --person Mara
  python3 memory.py recall "sandbags" --after 2026-10-01 --before 2026-10-31
  python3 memory.py add --date 2026-11-20 --people "Aya Mori" \
      --place "Harbour Steps" --text "What happened, in plain words." \
      --caption "Optional stored photo caption." \
      --transcript "Optional stored voice transcript."
  python3 memory.py --file other-episodes.jsonl timeline
"""
import argparse
import json
import math
import os
import re
import sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FILE = os.path.join(BASE, "episodes.jsonl")

# A recall must clear this cosine score, or we honestly say that no
# episode in memory matches. Tuned on the shipped sample (see
# docs/DEMO-RESULTS.md); it is a word-matching gate, not understanding.
MATCH_THRESHOLD = 0.08

STOP = set("""a an the is are was were be been of to in on at for and or by with from as it its
this that these those what which who whom when where how why can could do does did should would
i you we they he she his her their our my me us him them about into per tell show say said
remember recall know please there here any some""".split())


def stem(word):
    """Very light plural handling only: sandbags -> sandbag."""
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def tokens(text):
    return [stem(t) for t in re.findall(r"[a-z0-9]+", (text or "").lower())
            if t not in STOP and (len(t) > 1 or t.isdigit())]


# ---------------------------------------------------------------- store

def load_episodes(path=DEFAULT_FILE):
    """Read the plain episode file. One JSON object per line."""
    episodes = []
    if not os.path.exists(path):
        return episodes
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                ep = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path} line {line_no} is not valid JSON: {exc}")
            for key in ("id", "date", "people", "place", "text"):
                if key not in ep:
                    raise ValueError(f"{path} line {line_no}: episode is missing '{key}'")
            ep.setdefault("image_caption", "")
            ep.setdefault("audio_transcript", "")
            episodes.append(ep)
    episodes.sort(key=lambda e: (e["date"], e["id"]))
    return episodes


def next_id(episodes):
    highest = 0
    for ep in episodes:
        m = re.fullmatch(r"E(\d+)", str(ep["id"]))
        if m:
            highest = max(highest, int(m.group(1)))
    return f"E{highest + 1:02d}"


def add_episode(path, date, people, place, text, image_caption="", audio_transcript=""):
    """Append one episode to the plain file. This is real persistence:
    the next run reads it back from disk."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date or ""):
        raise ValueError("date must look like 2026-11-20 (year-month-day)")
    if not text.strip():
        raise ValueError("an episode needs a text note")
    episodes = load_episodes(path)
    ep = {
        "id": next_id(episodes),
        "date": date,
        "people": [p.strip() for p in people if p.strip()],
        "place": place.strip(),
        "text": text.strip(),
        "image_caption": image_caption.strip(),
        "audio_transcript": audio_transcript.strip(),
    }
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(ep, ensure_ascii=False) + "\n")
    return ep


# ------------------------------------------------------------- retrieval

# Field weights: the note itself counts most; people and place count
# double so "what did Mara ...?" and "at the hall ...?" land well;
# caption and transcript count fully, so a fact stored only there is
# still findable — that is the multimodal point of this demo.
FIELD_WEIGHTS = {"text": 2, "people": 2, "place": 2,
                 "image_caption": 2, "audio_transcript": 2, "date": 1}


def episode_fields(ep):
    return {
        "text": ep["text"],
        "people": " ".join(ep["people"]),
        "place": ep["place"],
        "image_caption": ep.get("image_caption", ""),
        "audio_transcript": ep.get("audio_transcript", ""),
        "date": ep["date"],
    }


class MemoryIndex:
    """TF-IDF cosine index over episodes (Wave 1 RAG-ANYTHING pattern)."""

    def __init__(self, episodes):
        self.episodes = episodes
        self.N = len(episodes)
        df = Counter()
        self.tf = []
        for ep in episodes:
            c = Counter()
            for field, weight in FIELD_WEIGHTS.items():
                for t in tokens(episode_fields(ep)[field]):
                    c[t] += weight
            self.tf.append(c)
            for t in c:
                df[t] += 1
        self.idf = {t: math.log((self.N + 1) / (n + 1)) + 1.0
                    for t, n in df.items()}
        self.vecs, self.norms = [], []
        for c in self.tf:
            v = {t: (1 + math.log(n)) * self.idf[t] for t, n in c.items()}
            self.vecs.append(v)
            self.norms.append(math.sqrt(sum(x * x for x in v.values())) or 1.0)

    def search(self, query, top_k=3):
        q = Counter(tokens(query))
        if not q or not self.episodes:
            return []
        qv = {t: (1 + math.log(n)) * self.idf.get(t, math.log(self.N + 1) + 1.0)
              for t, n in q.items()}
        qn = math.sqrt(sum(x * x for x in qv.values())) or 1.0
        scored = []
        for i, v in enumerate(self.vecs):
            s = sum(qv[t] * v.get(t, 0.0) for t in qv) / (qn * self.norms[i])
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda pair: (-pair[0], self.episodes[pair[1]]["id"]))
        return [(s, self.episodes[i]) for s, i in scored[:top_k]]


def matched_fields(ep, query):
    """Which stored fields actually contain the question's words.
    This is how an answer can honestly say 'found in the photo
    caption' or 'found in the voice transcript'."""
    q = set(tokens(query))
    hits = []
    labels = {"text": "text note", "people": "people", "place": "place",
              "image_caption": "image caption (stored text)",
              "audio_transcript": "audio transcript (stored text)"}
    for field, label in labels.items():
        if q & set(tokens(episode_fields(ep)[field])):
            hits.append(label)
    return hits


def filter_episodes(episodes, person=None, after=None, before=None):
    out = []
    for ep in episodes:
        if person and not any(person.lower() in p.lower() for p in ep["people"]):
            continue
        if after and ep["date"] < after:
            continue
        if before and ep["date"] > before:
            continue
        out.append(ep)
    return out


def recall(question, episodes, top_k=3):
    """Return (answer_text, results). Answer quotes episodes verbatim."""
    results = MemoryIndex(episodes).search(question, top_k=top_k)
    results = [(s, ep) for s, ep in results if s >= MATCH_THRESHOLD]
    if not results:
        return (f"Question: {question}\n\n"
                "Not in memory: no stored episode matches that question "
                "well enough, so I will not guess. "
                f"({len(episodes)} episodes were searched.)"), []
    score, ep = results[0]
    lines = [f"Question: {question}", "",
             f"Best match — episode {ep['id']} · {ep['date']} · {ep['place']} "
             f"· people: {', '.join(ep['people']) or '—'} (score {score:.3f})",
             f'  Note: "{ep["text"]}"']
    if ep.get("image_caption"):
        lines.append(f'  Image caption (stored text): "{ep["image_caption"]}"')
    if ep.get("audio_transcript"):
        lines.append(f'  Audio transcript (stored text): "{ep["audio_transcript"]}"')
    hits = matched_fields(ep, question)
    if hits:
        lines.append(f"  Matched in: {', '.join(hits)}.")
    lines.append(f"  Citation: [{ep['id']} · {ep['date']}]")
    if len(results) > 1:
        lines += ["", "Other possible matches:"]
        for s, other in results[1:]:
            lines.append(f"  - [{other['id']} · {other['date']}] {other['place']} "
                         f"(score {s:.3f})")
    return "\n".join(lines), results


def timeline(episodes):
    lines = [f"Timeline — {len(episodes)} episodes"
             + (f", {episodes[0]['date']} to {episodes[-1]['date']}" if episodes else "")]
    for ep in episodes:
        marks = []
        if ep.get("image_caption"):
            marks.append("photo caption")
        if ep.get("audio_transcript"):
            marks.append("voice transcript")
        mark = f"  [{', '.join(marks)}]" if marks else ""
        first = ep["text"] if len(ep["text"]) <= 72 else ep["text"][:69] + "..."
        lines.append(f"{ep['date']}  {ep['id']}  {ep['place']} — "
                     f"{', '.join(ep['people'])}: {first}{mark}")
    return "\n".join(lines)


def summary(episodes):
    """Simple counting over stored notes. No inference, no learning."""
    if not episodes:
        return "Memory is empty: no episodes stored."
    people = Counter(p for ep in episodes for p in ep["people"])
    places = Counter(ep["place"] for ep in episodes)
    captions = sum(1 for ep in episodes if ep.get("image_caption"))
    transcripts = sum(1 for ep in episodes if ep.get("audio_transcript"))
    lines = [f"Episodes stored: {len(episodes)} "
             f"({episodes[0]['date']} to {episodes[-1]['date']})",
             f"With an image caption (stored text): {captions}",
             f"With an audio transcript (stored text): {transcripts}",
             "", "People (counted from episodes):"]
    lines += [f"  {name}: {n}" for name, n in people.most_common()]
    lines += ["", "Places (counted from episodes):"]
    lines += [f"  {name}: {n}" for name, n in places.most_common()]
    return "\n".join(lines)


# ------------------------------------------------------------------- CLI

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="MULTIMODAL-MEMORY-BOT — episodic memory demo (retrieval over stored notes).")
    parser.add_argument("--file", default=DEFAULT_FILE,
                        help="episode file (default: episodes.jsonl beside this script)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("timeline", help="list episodes in date order")
    sub.add_parser("summary", help="count people, places and dates")
    p_recall = sub.add_parser("recall", help="ask a question of the memory")
    p_recall.add_argument("question")
    p_recall.add_argument("--person", help="only episodes with this person")
    p_recall.add_argument("--after", help="only episodes on/after this date (YYYY-MM-DD)")
    p_recall.add_argument("--before", help="only episodes on/before this date (YYYY-MM-DD)")
    p_recall.add_argument("--top", type=int, default=3)
    p_add = sub.add_parser("add", help="append a new episode to the plain file")
    p_add.add_argument("--date", required=True)
    p_add.add_argument("--people", default="", help="comma-separated names")
    p_add.add_argument("--place", default="")
    p_add.add_argument("--text", required=True)
    p_add.add_argument("--caption", default="", help="stored image caption text")
    p_add.add_argument("--transcript", default="", help="stored audio transcript text")
    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            ep = add_episode(args.file, args.date, args.people.split(","),
                             args.place, args.text, args.caption, args.transcript)
            print(f"Stored episode {ep['id']} · {ep['date']} in {args.file}")
            return 0
        episodes = load_episodes(args.file)
        if args.command == "timeline":
            print(timeline(episodes))
        elif args.command == "summary":
            print(summary(episodes))
        elif args.command == "recall":
            chosen = filter_episodes(episodes, args.person, args.after, args.before)
            text, _ = recall(args.question, chosen, top_k=args.top)
            print(text)
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
