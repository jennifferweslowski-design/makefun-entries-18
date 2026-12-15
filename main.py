#!/usr/bin/env python3
"""One short line: the funniest reason for running late today (max 200)."""
import os

REASON = ("Late because the neighbor's cat was asleep on my keys and "
          "charged rent for them: one tuna, paid in full, receipt "
          "withheld out of spite.")

assert 1 <= len(REASON) <= 200, len(REASON)
assert "\n" not in REASON

if os.path.isdir("/output"):
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(REASON)
else:
    print(REASON)
    print(len(REASON), "characters")
