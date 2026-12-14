# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""DNA-collision membrane v0.1.0: do the weak-site law and
majority shielding/repair unify into one law?

Fusion of two classical toys, reimplemented self-contained:
- dna-fecundity-membrane: binary patterns on a 48-cell hex
  torus (degree 6); a weak site has <=1 same-bit neighbour;
  weak-site count causally governs copying survival
  (v0.15.0-v0.18.0).
- membrane-collision: cold membranes carrying a code vs a
  hot noisy membrane; majority shielding saturates at 3,
  fatigue accumulates, majority coupling repairs completely
  with healers untouched, and error independence (not
  majority size) carries the repair information
  (v0.2.0-v0.5.0).

Unified model: phase oscillators on the hex torus,
double-well pinning -a*sin(2*theta), neighbour coupling
kappa at the DNA boundary ratio kappa/a = 0.34, site-to-site
inter-membrane coupling g, hot membrane = uniform phases +
ongoing noise eta. Collision parameters inherited from
membrane-collision (a=0.25, g=1, T_coll=10, settle=2) with
kappa pilot-ranged (see KAPPA).

Classical toy only. "DNA", "hot", "collision", "trauma",
"healing" are metaphors. No claims about real DNA, biology,
particle physics, brains, or living systems.
"""

import numpy as np

N = 48
LQ, LR = 6, 8
DT = 0.05
A_PIN = 0.25
KAPPA = 0.05                  # kappa/a = 0.20; pilot-ranged
# (seed 999): total neighbour pull between collision
# total-strength match (0.033) and DNA ratio (0.085);
# weak-count/fidelity Spearman strongest here
SIGMA_COLD = 0.1
VIABLE = 0.90
G_BASE = 1.0
T_COLL = 10.0
T_SETTLE = 2.0


def hex_adjacency(lq=LQ, lr=LR):
    adj = np.zeros((lq * lr, 6), dtype=int)
    edges = set()
    for q in range(lq):
        for r in range(lr):
            i = q * lr + r
            nb = [((q + 1) % lq, r), ((q - 1) % lq, r),
                  (q, (r + 1) % lr), (q, (r - 1) % lr),
                  ((q + 1) % lq, (r - 1) % lr),
                  ((q - 1) % lq, (r + 1) % lr)]
            adj[i] = [a * lr + b for a, b in nb]
            for j in adj[i]:
                edges.add((min(i, int(j)), max(i, int(j))))
    return adj, sorted(edges)


HEX_ADJ, HEX_EDGES = hex_adjacency()
ADJ_MAT = np.zeros((N, N))
for _i in range(N):
    ADJ_MAT[_i, HEX_ADJ[_i]] = 1.0
EDGE_A = np.array([e[0] for e in HEX_EDGES])
EDGE_B = np.array([e[1] for e in HEX_EDGES])


def same_counts(bits):
    """Same-bit neighbour count per site. bits (..., N)."""
    bits = np.asarray(bits)
    nb = bits[..., HEX_ADJ]                 # (..., N, 6)
    return np.sum(nb == bits[..., :, None], axis=-1)


def weak_mask(bits):
    return same_counts(bits) <= 1


def weak_count(bits):
    return np.sum(weak_mask(bits), axis=-1)


def wall_edges(bits):
    bits = np.asarray(bits)
    return np.sum(bits[..., EDGE_A] != bits[..., EDGE_B], axis=-1)


def decode(theta):
    x = theta % (2 * np.pi)
    return (np.abs(x - np.pi) <
            np.minimum(x, 2 * np.pi - x)).astype(int)


def fidelity(theta, code):
    return np.mean(decode(theta) == np.asarray(code), axis=-1)


def integrate(theta, steps, rng=None, pairs=(), eta_map=None,
              pin=None, kappa=KAPPA, a=A_PIN, dt=DT):
    """theta: (trials, membranes, N). pairs: (i, j, g) site
    coupling. eta_map: {membrane: noise}. pin: (membrane,
    code (trials,N) or (N,), a_code) code-directed pinning."""
    th = theta.copy()
    eta_map = eta_map or {}
    for _ in range(steps):
        s = np.sin(th)
        c = np.cos(th)
        flat_s = s.reshape(-1, N)
        flat_c = c.reshape(-1, N)
        coup = kappa * (flat_c * (flat_s @ ADJ_MAT.T)
                        - flat_s * (flat_c @ ADJ_MAT.T))
        force = coup.reshape(th.shape) - a * 2 * s * c
        for (i, j, g) in pairs:
            d = g * np.sin(th[:, j, :] - th[:, i, :])
            force[:, i, :] += d
            force[:, j, :] -= d
        if pin is not None:
            m, code, a_code = pin
            force[:, m, :] -= a_code * np.sin(
                th[:, m, :] - np.asarray(code) * np.pi)
        th = th + dt * force
        for m, eta in eta_map.items():
            if eta > 0:
                th[:, m, :] += eta * np.sqrt(dt) * rng.normal(
                    0, 1, th[:, m, :].shape)
    return th


def steps_for(t):
    return int(round(t / DT))


def cold_phases(rng, codes):
    """codes (trials, membranes, N) bits -> phases + jitter."""
    return codes * np.pi + rng.normal(0, SIGMA_COLD, codes.shape)


def hit(rng, cold_theta, eta, g=G_BASE):
    """One hot hit on cold membranes (trials, n_cold, N):
    fresh hot membrane coupled to every cold for T_COLL,
    then settle. Returns settled cold phases."""
    trials, n_cold, _ = cold_theta.shape
    hot = rng.uniform(0, 2 * np.pi, (trials, 1, N))
    th = np.concatenate([hot, cold_theta], axis=1)
    pairs = [(0, 1 + i, g) for i in range(n_cold)]
    th = integrate(th, steps_for(T_COLL), rng=rng, pairs=pairs,
                   eta_map={0: eta})
    th = integrate(th, steps_for(T_SETTLE))
    return th[:, 1:, :]


def repeated_hits(rng, codes, eta, n_hits, g=G_BASE):
    """codes (trials, n_cold, N). Returns fidelity history
    (n_hits, trials, n_cold) and final phases."""
    th = cold_phases(rng, codes)
    hist = []
    for _ in range(n_hits):
        th = hit(rng, th, eta, g=g)
        hist.append(fidelity(th, codes))
    return np.array(hist), th


def couple_repair(spec_theta, partner_thetas, g, tau):
    """Specimen (trials,N) coupled to m partners (trials,m,N)
    at g for tau, settle, return (specimen, partners)."""
    th = np.concatenate([spec_theta[:, None, :],
                         partner_thetas], axis=1)
    m = partner_thetas.shape[1]
    pairs = [(0, 1 + i, g) for i in range(m)]
    th = integrate(th, steps_for(tau), pairs=pairs)
    th = integrate(th, steps_for(T_SETTLE))
    return th[:, 0, :], th[:, 1:, :]


def greedy_weak_flips(code, dose):
    """Flip sites greedily to reduce weak count by >= dose
    (each step: weak site whose flip minimises weak count,
    ties lowest index). Returns (edited, flips)."""
    code = np.asarray(code).copy()
    start = int(weak_count(code))
    flips = []
    while start - int(weak_count(code)) < dose:
        wm = weak_mask(code)
        if not wm.any():
            break
        best, best_w = None, None
        for i in np.where(wm)[0]:
            trial = code.copy()
            trial[i] ^= 1
            w = int(weak_count(trial))
            if best_w is None or w < best_w:
                best, best_w = int(i), w
        code[best] ^= 1
        flips.append(best)
        if len(flips) > 12:
            break
    return code, flips


def wall_matched_edit(code, target_dwall, rng):
    """Greedy flips reducing wall edges by ~target_dwall
    without reducing weak count (weak-neutral wall control,
    cf. DNA v0.17.0 WNW). Returns (edited, flips)."""
    code = np.asarray(code).copy()
    w0 = int(wall_edges(code))
    weak0 = int(weak_count(code))
    flips = []
    while w0 - int(wall_edges(code)) < target_dwall:
        best, best_gain = None, 0
        order = rng.permutation(N)
        for i in order:
            trial = code.copy()
            trial[i] ^= 1
            if int(weak_count(trial)) < weak0:
                continue
            gain = int(wall_edges(code)) - int(wall_edges(trial))
            if gain > best_gain:
                best, best_gain = int(i), gain
        if best is None:
            break
        code[best] ^= 1
        flips.append(best)
        if len(flips) > 12:
            break
    return code, flips


def auc(scores, labels):
    """Rank AUC, higher score -> positive label."""
    scores = np.asarray(scores, dtype=float)
    labels = np.asarray(labels, dtype=bool)
    order = np.argsort(scores, kind="mergesort")
    ranks = np.empty(len(scores), dtype=float)
    ranks[order] = np.arange(1, len(scores) + 1)
    # average ranks for ties
    s_sorted = scores[order]
    i = 0
    while i < len(scores):
        j = i
        while j + 1 < len(scores) and s_sorted[j + 1] == s_sorted[i]:
            j += 1
        if j > i:
            ranks[order[i:j + 1]] = np.mean(ranks[order[i:j + 1]])
        i = j + 1
    n_pos = labels.sum()
    n_neg = len(labels) - n_pos
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    return float((ranks[labels].sum()
                  - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def spearman(x, y):
    def rank(v):
        order = np.argsort(v, kind="mergesort")
        r = np.empty(len(v), dtype=float)
        r[order] = np.arange(len(v), dtype=float)
        return r
    rx, ry = rank(np.asarray(x, float)), rank(np.asarray(y, float))
    return float(np.corrcoef(rx, ry)[0, 1])


def grf_patterns(rng, n, steps):
    """Smooth-field domain patterns: diffuse a random field
    on the hex torus, threshold at the median. steps sets
    domain size (hence weak count / wall count)."""
    x = rng.normal(0, 1, (n, N))
    for _ in range(steps):
        x = x + 0.35 * (x @ ADJ_MAT.T / 6 - x)
    return (x > np.median(x, axis=1, keepdims=True)).astype(int)
