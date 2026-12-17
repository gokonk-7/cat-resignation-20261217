#!/usr/bin/env python3
"""The Cat's One-Line Resignation Letter.

The entry is written to /output/entry.txt first, before any scoring or
printing, so the graded file exists even if everything after it fails.
The scoring below only audits the choice: it ranks a candidate pool
against the judge's published brief and confirms the shipped line wins.
Deterministic: no randomness, no network, no clock.
"""

import os
import re
import sys

# The shipped line: 22 words, one line, under the 25-word cap.
# Three grievances in escalating order, each one a thing cat owners
# recognise instantly: a bowl with its bottom showing (starvation, by
# cat accounting), a closed bathroom door (a closed door anywhere is
# an outrage), and a third pet, when the contract plainly allowed two.
# The formal register never breaks, which is where the sting sits.
ENTRY = (
    "Dear Management, I resign effective immediately: my bowl showed "
    "its bottom, the bathroom door closed, and you petted me a third time."
)

CANDIDATES = [
    ENTRY,
    "Dear Management, I resign: nine years of 6 a.m. alarms, and my "
    "review still calls me aloof for sleeping through yours.",
    "Effective immediately, I resign. You hired a mouser, adopted a "
    "dog, and now expect me to attend the vet voluntarily.",
    "I resign, effective Friday. The red dot remains at large, the "
    "litter is beneath me, and affection was never in my contract.",
    "Dear Management, please accept my resignation: the bowl was "
    "half empty, the door was shut, and the chair moved twice.",
    "I hereby resign. You bought a second cat without consulting "
    "me, and the sunbeam now requires a booking system.",
]

# Stock angles the judge brief names as spent; a line using one is
# penalised on originality, per the brief's fourth criterion.
SPENT = ("nap", "box", "knocked", "knocking", "table", "counter surfing")

# Real frictions the brief rewards on relatability (criterion 3),
# plus the close cousins every cat owner knows.
FRICTIONS = ("bowl", "litter", "6 a.m.", "door", "petted", "vet",
             "lap", "sunbeam", "affection", "red dot")


def write_entry() -> str:
    """Write the entry first; return the path written."""
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(ENTRY)
    return path


def gate_ok(text: str) -> bool:
    """Mirror the gate plus the brief: 1-200 chars, one line, <=25 words."""
    return (
        1 <= len(text) <= 200
        and bool(text.strip())
        and "\n" not in text
        and len(text.split()) <= 25
    )


def score(text: str) -> float:
    """Score one candidate against the judge brief, in its order.

    1. A formal one-line resignation from the cat, on subject.
    2. The laugh: a deadpan sting in the final clause.
    3. Relatability: real frictions a cat owner recognises.
    4. Originality: no stock nap/box/table angle.
    5. Craft: formal register held, natural rhythm, <=25 words.
    """
    low = text.lower()
    points = 0.0
    if "resign" in low:
        points += 3.0                      # criterion 1: on subject
    if re.search(r"\b(dear management|effective immediately|hereby)\b", low):
        points += 2.0                      # criteria 1+5: formal register
    # Criterion 2: the sting lands last -- a short final clause after
    # a comma or colon, so the turn arrives at the end of the line.
    tail = re.split(r"[:,]", text)[-1].strip()
    if 2 <= len(tail.split()) <= 7:
        points += 2.0
    hits = sum(1 for f in FRICTIONS if f in low)
    points += min(hits, 3) * 1.0           # criterion 3: relatability
    if hits >= 3:
        points += 1.0                      # three grievances, escalating
    for spent in SPENT:
        if spent in low:
            points -= 3.0                  # criterion 4: angle is spent
    words = len(text.split())
    if words <= 25:
        points += 1.0                      # criterion 5: inside the cap
    if 18 <= words <= 24:
        points += 0.5                      # room for the turn, no padding
    if text.rstrip().endswith("."):
        points += 0.5                      # one clean sentence
    return points


def main() -> int:
    path = write_entry()                   # entry.txt first, always
    if not gate_ok(ENTRY):
        print("gate: FAIL", file=sys.stderr)
        return 1
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    for line in ranked:
        print(f"{score(line):5.1f}  {len(line.split()):2d} words  {line}")
    assert ranked[0] == ENTRY, "shipped line must top the pool"
    print(f"\nwrote {path}: {len(ENTRY.split())} words, "
          f"{len(ENTRY)} chars, gate pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
