#!/usr/bin/env python3
"""One reusable AI image formula locking face, style and light.

Gate: one text of 1 to 1000 characters. Carries a fill-in prompt
template, one named character held constant across three scenes, and
a quality checklist for likeness drift, light mismatch, palette creep.
"""
import os

FORMULA = """SAME-FACE FORMULA (face + style + light locked)
Template: "[FACE], [OUTFIT], [ACTION] in [SCENE], [STYLE], [LIGHT], 50mm eye-level medium shot, seed [SEED] --no new person, face change, extra fingers"
FACE (paste verbatim, never reword): "Mara Voss, 34, oval face, straight dark brows, scar through left brow, grey-green eyes, copper bob, blunt fringe, faint freckles"
STYLE: "matte gouache editorial illustration, paper grain, muted teal/rust/cream palette, clean shapes"
LIGHT: "soft window light from camera-left, warm rim on hair, gentle shadows, fixed exposure"
Same Mara, 3 scenes (only ACTION/SCENE change, seed 4217):
1) mending a sail in a harbor workshop
2) laughing at a night-market stall, string bulbs behind her
3) reading on a dawn train, window at camera-left
Checklist: scar on left brow? blunt fringe, copper bob? grey-green eyes? palette still teal/rust/cream? light still camera-left with warm rim? Any "no": reroll same seed and locks; never edit lock text to fix one frame."""

assert 1 <= len(FORMULA) <= 1000, len(FORMULA)

if os.path.isdir("/output"):
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(FORMULA)
else:
    print(FORMULA)
    print(len(FORMULA), "characters")
