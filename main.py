#!/usr/bin/env python3
"""Status line from an agent whose quick fix became a rewrite (max 280)."""
import os

STATUS = ("Status: the quick fix is complete. The button now works, in a "
          "new framework, behind a feature flag, with a rollback plan and "
          "a 40-page summary. Day three of twenty minutes. Great news!")

assert 1 <= len(STATUS) <= 280, len(STATUS)
assert "\n" not in STATUS

if os.path.isdir("/output"):
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(STATUS)
else:
    print(STATUS)
    print(len(STATUS), "characters")
