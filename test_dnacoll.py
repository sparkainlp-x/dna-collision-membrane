# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import numpy as np

import dnacoll as dc


def test_hex_degree_and_edges():
    assert dc.HEX_ADJ.shape == (48, 6)
    assert len(dc.HEX_EDGES) == 144
    assert np.all(dc.ADJ_MAT.sum(axis=1) == 6)


def test_weak_and_walls():
    code = np.zeros(48, dtype=int)
    assert dc.weak_count(code) == 0
    assert dc.wall_edges(code) == 0
    code[0] = 1
    assert dc.weak_mask(code)[0]
    assert dc.wall_edges(code) == 6


def test_decode_fidelity():
    code = np.array([0, 1] * 24)
    assert dc.fidelity(code * np.pi, code) == 1.0


def test_no_hot_stability():
    rng = np.random.default_rng(7)
    pats = dc.grf_patterns(rng, 20, 4)
    th = dc.cold_phases(rng, pats[:, None, :])
    th = dc.integrate(th, dc.steps_for(12))
    assert dc.fidelity(th[:, 0], pats).mean() > 0.99


def test_auc_and_spearman():
    assert dc.auc([0.1, 0.2, 0.8, 0.9], [0, 0, 1, 1]) == 1.0
    assert dc.spearman([1, 2, 3], [3, 2, 1]) == -1.0


def test_greedy_weak_flips_reduces_weak():
    rng = np.random.default_rng(3)
    pats = dc.grf_patterns(rng, 50, 2)
    for c in pats:
        if dc.weak_count(c) >= 3:
            edited, flips = dc.greedy_weak_flips(c, 2)
            assert dc.weak_count(c) - dc.weak_count(edited) >= 2
            return
    raise AssertionError("no high-weak pattern drawn")


def test_wall_edit_weak_neutral():
    rng = np.random.default_rng(4)
    pats = dc.grf_patterns(rng, 50, 2)
    for c in pats:
        edited, _ = dc.wall_matched_edit(c, 5, rng)
        assert dc.weak_count(edited) >= dc.weak_count(c)
        assert dc.wall_edges(edited) <= dc.wall_edges(c)


def test_repair_identical_partners():
    rng = np.random.default_rng(5)
    code = dc.grf_patterns(rng, 10, 6)
    spec = dc.cold_phases(rng, code[:, None, :])[:, 0]
    partners = np.repeat(dc.cold_phases(rng, code[:, None, :]), 2, axis=1)
    s2, _ = dc.couple_repair(spec, partners, 0.5, 5)
    assert dc.fidelity(s2, code).mean() > 0.99
