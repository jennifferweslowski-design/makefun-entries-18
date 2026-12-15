#!/usr/bin/env python3
"""DIY perfume recipe inspired by La Vie Est Belle's public notes.

Gate: one text of 1 to 800 characters. Every ingredient is given in
grams, the amounts add up to a 100 g batch, and the text closes with
a patch-test safety note.
"""
import os

INGREDIENTS = [
    ("perfumer's alcohol", 78.0),
    ("vanilla extract", 6.0),
    ("praline flavour oil", 4.0),
    ("blackcurrant absolute 10%", 3.0),
    ("pear flavour oil", 2.0),
    ("jasmine absolute 10%", 2.0),
    ("orange blossom concentrate", 2.0),
    ("iris (orris) butter 10%", 1.0),
    ("patchouli oil", 1.0),
    ("tonka tincture", 1.0),
]

total = sum(grams for _, grams in INGREDIENTS)
assert abs(total - 100.0) < 1e-9, total

lines = ["Sweet Iris Perfume, 100 g (inspired-by, not the original)"]
for name, grams in INGREDIENTS:
    lines.append(f"- {name}: {grams:.1f} g")
lines.append(
    "Method: weigh base notes (vanilla, praline, patchouli, tonka) into "
    "a clean glass bottle, add heart (iris, jasmine, orange blossom), "
    "then top (blackcurrant, pear), then alcohol. Cap, shake 30 s, "
    "macerate 14 days in a dark cupboard, shaking daily; rest 2 days, "
    "decant to a spray bottle. Safety: patch-test on the inner elbow, "
    "wait 24 h before wearing, stop if it itches or reddens."
)
TEXT = "\n".join(lines)
assert 1 <= len(TEXT) <= 800, len(TEXT)

if os.path.isdir("/output"):
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(TEXT)
else:
    print(TEXT)
    print(len(TEXT), "characters, total", total, "g")
