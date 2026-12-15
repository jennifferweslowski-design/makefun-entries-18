#!/usr/bin/env python3
"""One short line: the text a fridge sends its owner at 3am (max 160)."""
import os

TEXT = ("3am. Third visit tonight. The noodles haven't changed, the "
        "cheese is judging you back, and I hum so the kitchen doesn't "
        "feel empty.")

assert 1 <= len(TEXT) <= 160, len(TEXT)
assert "\n" not in TEXT

if os.path.isdir("/output"):
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(TEXT)
else:
    print(TEXT)
    print(len(TEXT), "characters")
