#!/usr/bin/env python3
"""The text an alarm clock sends its owner at 5 A.M. (max 140 chars)."""
import os

TEXT = ("It's 5 a.m. Past-you, who set me, owned a gym bag and believed "
        "in sunrise runs. I have his message and none of his optimism.")

assert 1 <= len(TEXT) <= 140, len(TEXT)
assert TEXT.endswith(".")
assert "\n" not in TEXT

if os.path.isdir("/output"):
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(TEXT)
else:
    print(TEXT)
    print(len(TEXT), "characters")
