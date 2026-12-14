<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# dna-collision-membrane

Classical toy fusing two arcs on one substrate: the DNA
fecundity membrane weak-site law (weak site = ≤1 same-bit
neighbour on a 48-cell hex torus; weak count causally
governs copying survival) and membrane-collision majority
laws (shielding, fatigue, majority repair, error
independence).

## v0.1.0 — 11/12 PASS both seeds

- Weak count predicts collision survival (AUC 0.773,
  Spearman −0.528); weak sites flip 4.1× more under hot
  hits (0.403 vs 0.099).
- Majority repair is complete (fidelity 0.762→0.966,
  partners 0.995) but leaves weak sites flipped
  (flip-back 0.330 vs 0.902 non-weak); code-directed
  pinning shows the same site profile.
- Error independence = weak-set diversity: repair
  fidelity 0.961/0.864/0.833 at wound overlap 0/0.5/1,
  Jaccard Spearman −0.759.
- Shielding exists on hex (trio−single +0.085..0.099 at
  hit6), fatigue not stopped; low-weak trios outlast
  high-weak (0.754 vs 0.722).
- FAIL kept: pre-flipping one member's weak sites does
  not beat a wall-matched edit under repeated hits
  (0.718 vs 0.728). Diagnostic law unifies; intervention
  lever splits by regime (copying weak-limited, collision
  wall-limited).

## Run

```
~/workspace/.py311/bin/python3.11 -m pytest test_dnacoll.py -q
~/workspace/.py311/bin/python3.11 run_v010.py        # seed 111
~/workspace/.py311/bin/python3.11 run_v010.py 222    # robustness
```

## Honest limits

Classical simulation toy only. "DNA", "hot", "collision",
"healing" are metaphors. No claims about real DNA,
biology, particle physics, brains, or living systems.
Smooth-field domain patterns only; κ/a=0.20 pilot-ranged
compromise operating point; single η and repair dose.

Local only — not pushed. License: AGPL-3.0-only.
