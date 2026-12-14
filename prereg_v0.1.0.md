<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.1.0 — DNA × collision: one law?

Frozen BEFORE measuring. Scored seed 111; robustness seed
222 (kept out of package, same bars). Pilot seed 999 used
only for design ranging (operating point, pattern family,
doses); pilot values quoted below, bars set below pilot
magnitudes where directional.

## Question

Do the DNA weak-site law (weak site = ≤1 same-bit
neighbour on the hex torus; weak count causally governs
copying survival) and the collision majority laws
(shielding saturates at 3; fatigue; majority repair
complete; error independence carries repair information)
unify into one law on one substrate?

## Model (self-contained reimplementation)

48-cell hex torus (6×8 axial, degree 6, 144 edges), phase
oscillators, pinning a=0.25, neighbour coupling κ=0.05
(κ/a=0.20, pilot-ranged: total neighbour pull between the
collision total-strength match 0.033 and the DNA boundary
ratio 0.085; weak/fidelity Spearman strongest at 0.05),
dt=0.05. Cold membrane = code phases 0/π + jitter 0.1.
Hot hit = fresh uniform hot membrane, noise η=2.5 during
T_coll=10 site-coupled at g=1 to every cold, settle T=2
(melt-band side: pilot single fidelity 0.876 at η=2.5 vs
0.815 at η=2.0, viability spread maximal). Viable =
fidelity ≥0.90. Patterns: smooth-field domain patterns
(diffused random field, median threshold; diffusion steps
set domain size). Random patterns are NOT collision-stable
codes on hex (pilot fidelity 0.68, walls 71/144) — stated
limit. Classical toy; metaphors only; no DNA chemistry,
biology, or particle claims.

## Experiments and frozen claims

E1 Weak sites under collision. 400 patterns (steps
2/3/4/6 ×100), 8 trials each, single cold, 1 hit η=2.5.
Per-pattern viable rate and mean fidelity; per-site flip
rates by weak status.
- C1: AUC(−weak, viable-rate ≥0.5) ≥ 0.70. (Pilot 0.834.)
- C2: Spearman(weak, mean fidelity) ≤ −0.35. (Pilot −0.56.)
- C3: shuffled-weak AUC ∈ [0.40, 0.60] (null control).
- C4: per-site flip rate at weak sites ≥ 2× non-weak.

E2 Majority repair mechanism. Wound pool: same 400×4
patterns, 3 hits single (pilot fidelity 0.759). Repair
arms on copies: majority m=2 healthy partners g=0.5 τ=5;
code-directed pinning a_code=0.5 τ=10; dissenter majority
(complement code) m=2 g=0.5 τ=5; no repair. Per-site
flip-back rate among wounded-flipped sites, weak (in code)
vs non-weak.
- C5: majority flip-back non-weak − weak ≥ 0.20.
  (Pilot 0.73 vs 0.04.)
- C6: code-directed flip-back non-weak − weak ≥ 0.10
  (same site profile direction). (Pilot 0.30 vs 0.06.)
- C7: dissenter majority fidelity to own code ≤ wounded
  fidelity (transmission, not knowledge).

E3 Error independence = weak-set diversity? Constructed
wounds: specimen code with k=8 flipped sites S; two
partners each with 8 flips, fraction f ∈ {0, 0.5, 1} of S
shared, rest outside S (weak counts matched by
construction, reported). 200 base patterns (steps 3/4/6/8
×50), repair m=2 g=0.5 τ=5. Weak-set Jaccard between
specimen and partners computed per trial.
- C8: repair fidelity f=0 − f=1 ≥ 0.05, monotone
  f0 ≥ f0.5 ≥ f1. (Pilot 0.953/0.869/0.833.)
- C9: Spearman(weak-set Jaccard, repair fidelity) ≤ −0.30
  pooled over f arms.

E4 Shielding composition. Low-weak (≤1) vs high-weak (≥3)
pattern trios (same code ×3) and singles, 6 hits η=2.5,
≥80 patterns per level.
- C10: trio fidelity hit6 low − high ≥ 0.02.
  (Pilot 0.748 vs 0.724.)
- C11: trio − single fidelity hit6 ≥ 0.03 at both levels
  (shielding on hex substrate). (Pilot +0.064/+0.100.)

E5 Flip + shield. High-weak trios (≥3, ≥100 patterns):
member 0 unedited vs greedy weak-flip dose-2 edited vs
weak-neutral wall-matched edit (matched Δwall); members
1–2 original code; 6 hits η=2.5; group fidelity hit6 and
high-member fidelity hit6.
- C12: weak-flip group fidelity hit6 − wall-edit ≥ 0.005
  AND weak-flip − none ≥ 0.005. (Pilot +0.001/+0.013 —
  deliberately risky: copying-law superiority may not
  transfer to collision.)

## Falsification / reading

Unification is supported if C1–C2 (weak predicts collision
survival), C5 (repair leaves weak sites), and C8–C9
(overlap = weak-set diversity) hold together: one
weak-site mechanism under copying, collision, and repair.
C12 failing while C1 holds = the lever is
copying-specific; reported as partial unification, bars
never moved.

## Power / runtime

E1 3200 trial-membranes; E2 1600 specimens ×4 arms; E3
600 repairs; E4 ~160 groups ×6 hits + singles; E5 ~300
groups ×6 hits. Vectorized batches, single-thread BLAS.
Estimated scored runtime < 5 min.
