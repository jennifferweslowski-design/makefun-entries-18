#!/usr/bin/env python3
"""One line about the real pain of deploying on a Friday (max 140 chars)."""
import os

LINE = ("Deployed Friday at 4:58; by Saturday I was rolling back from a "
        "wedding, in a suit, on venue Wi-Fi named 'SweetCaroline5G'.")

assert 1 <= len(LINE) <= 140, len(LINE)
assert "\n" not in LINE

if os.path.isdir("/output"):
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(LINE)
else:
    print(LINE)
    print(len(LINE), "characters")
