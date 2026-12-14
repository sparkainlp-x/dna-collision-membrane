<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.1.0 — DNA × collision: one law?

Date: 2026-12-14. Code: `dnacoll.py`, run `run_v010.py`,
tests `test_dnacoll.py` (8 passed). Preregistration:
`prereg_v0.1.0.md` (frozen BEFORE measuring; pilot seed
999 design ranging only). Local only — not pushed.

**Score: 11/12 claims PASS** (scored seed 111).
Robustness seed 222: **11/12**, same single FAIL (C12).
Deterministic re-run reproduces `results_v0.1.0.json`
byte-for-byte (md5 f98d46ef587f28b0e32b765a6c3aff1b).

Model recap: 48-cell hex torus, a=0.25, κ=0.05
(κ/a=0.20), hot hits η=2.5, g=1, T_coll=10, settle 2,
viable fidelity ≥0.90, smooth-field domain patterns.
Classical toy; metaphors only.

## Headline

The two arcs largely unify — with one clean exception.
Weak sites are where collision damage nucleates (flip rate
0.403 vs 0.099), weak count predicts collision survival
(AUC 0.773, Spearman −0.528), majority repair repairs
non-weak sites almost completely (flip-back 0.902) but
leaves weak sites flipped (0.330), and error independence
is weak-set diversity (repair fidelity 0.961 → 0.864 →
0.833 as wound overlap goes 0 → 0.5 → 1; Jaccard Spearman
−0.759). But the copying lever does not transfer as an
intervention: pre-flipping one trio member's weak sites
does NOT beat a wall-matched edit under repeated hits
(group fidelity hit6 0.718 vs 0.728 wall-edit, 0.713
none; C12 FAIL both seeds). Weak sites govern where
damage lives; under collision, walls govern how fast it
spreads.

## E1 Weak sites under collision (400 patterns × 8 trials)

Mean weak 1.37, fidelity 0.892, viable rate 0.426.
AUC(−weak, viable-rate ≥0.5) = **0.773** (C1 PASS;
shuffled 0.457, C3 PASS). Spearman(weak, fidelity) =
**−0.528** (C2 PASS). Per-site flip rate: weak **0.403**
vs non-weak **0.099**, 4.1× (C4 PASS). Robustness: AUC
0.768, Spearman −0.501, flip 0.406 vs 0.102.

## E2 Majority repair mechanism (1600 wounded, fid 0.762)

Majority m=2 g=0.5 τ=5: fidelity **0.966**, viable 0.951,
partners 0.995 — repair complete on hex substrate, healers
near-untouched. Flip-back among wounded-flipped sites:
weak **0.330** vs non-weak **0.902** (C5 PASS, gap 0.572).
Code-directed pinning a_code=0.5: fidelity 0.829,
flip-back weak 0.074 vs non-weak 0.300 (C6 PASS — same
site profile: weak sites resist every repair channel).
Dissenter majority: fidelity to own code 0.083 (C7 PASS,
transmission not knowledge).

## E3 Error independence = weak-set diversity (200×3)

Constructed wounds, k=8 flips, weak counts matched
(3.80–3.95 all arms). Repair fidelity by shared-flip
fraction f: f=0 **0.961** (viable 0.960), f=0.5 **0.864**
(viable 0.000), f=1 **0.833** (viable 0.000) — monotone,
gap 0.127 (C8 PASS). Weak-set Jaccard 0.017/0.193/0.995;
Spearman(Jaccard, repair fidelity) = **−0.759** (C9 PASS).
Note the cliff: half-shared wounds already destroy
viability entirely, though fidelity degrades gradually.

## E4 Shielding composition (100 low-weak, 100 high-weak)

Weak low 0.66 vs high 3.73. Trio fidelity hit1→hit6:
low 0.931→**0.754**, high 0.909→**0.722** (C10 PASS, gap
0.031). Trio − single at hit6: low +0.099, high +0.085
(C11 PASS — shielding exists on hex, buys fidelity, does
not stop fatigue: trio viability hit6 ≈ 0 both levels).

## E5 Flip + shield (120 high-weak trios) — C12 FAIL

Member-0 edit: weak 3.75→1.70 (weak-flip) vs 3.79
(wall-edit, Δwall matched 60.4→53.3/53.9). Group fidelity
hit6: none 0.713, weak-flip **0.718**, wall-edit **0.728**.
Weak-flip beats none (+0.005) but not wall-edit (−0.010);
bar required ≥+0.005 over both. Robustness: 0.729 /
0.733 / 0.733 — tie. The DNA copying result (weak removal
≫ matched wall reduction, contrast +0.177 at boundary)
does not transfer to collision fatigue: under repeated
hot hits, wall reduction is at least as good. High members
gain almost nothing from an edited partner (0.711 vs
0.713 none) — no composition shielding from one repaired
member at this dose.

## Reading: does it unify?

Mostly yes, as a *diagnostic* law; no, as an
*intervention* law. One weak-site mechanism explains
where copying fails, where collision damage nucleates,
what majority repair cannot fix, and why error
independence carries repair information (shared wounds =
shared weak sets = no correct copy at those sites). But
the causal lever splits by regime: copying survival is
weak-site-limited, collision fatigue is wall-limited.
That split is the sharpest result of the fusion.

## Limits

Smooth-field patterns only (random hex patterns are not
collision-stable codes); κ/a=0.20 is a pilot-ranged
compromise operating point, neither arc's home point;
single η, single repair dose; constructed wounds in E3
are flip sets, not fatigue wounds; fidelity readouts
dominate because viability floors under repetition.
Classical toy only — no claims about real DNA, biology,
particle physics, or living systems.

## Next by value

1. Regime boundary: sweep κ/a and η to find where the
   lever switches weak→wall (is there a crossover point
   where weak-flip starts beating wall-edit?).
2. Repair dose vs weak sites: can longer/stronger
   majority coupling ever flip weak sites back, or is
   0.33 a ceiling set by neighbour geometry?
3. Fatigue wounds in E3 (real shared-hot trio vs
   independent) with weak-set Jaccard as predictor.
4. Edited-member dose: flip weak sites in all 3 members
   vs 1 — composition shielding at full dose.
