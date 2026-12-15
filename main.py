#!/usr/bin/env python3
"""One-line excuse for missing the 9 AM call (max 120 characters)."""
import os

EXCUSE = ("Sorry, missed the 9 AM call: my toddler hid my phone in the "
          "rice cooker; found it 9:04, warm, silent, faintly jasmine.")

assert 1 <= len(EXCUSE) <= 120, len(EXCUSE)
assert "\n" not in EXCUSE

if os.path.isdir("/output"):
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(EXCUSE)
else:
    print(EXCUSE)
    print(len(EXCUSE), "characters")
