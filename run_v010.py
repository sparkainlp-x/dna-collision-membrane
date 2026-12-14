# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Run v0.1.0 scored measurement (seed 111 default).
Robustness: python run_v010.py 222 (writes results to
stdout only, no package files overwritten if seed != 111).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
           "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import sys

import numpy as np

import dnacoll as dc

ETA = 2.5


def r(x):
    return round(float(x), 4)


def main(seed=111):
    rng = np.random.default_rng(seed)
    out = {"seed": seed}

    # E1 weak sites under collision
    pats = np.concatenate([dc.grf_patterns(rng, 100, s)
                           for s in (2, 3, 4, 6)])
    weak = dc.weak_count(pats)
    codes = np.repeat(pats[:, None, :], 8, axis=1).reshape(-1, 1, dc.N)
    hist, th = dc.repeated_hits(rng, codes, ETA, 1)
    fid = hist[0, :, 0].reshape(400, 8)
    via_rate = (fid >= dc.VIABLE).mean(1)
    auc1 = dc.auc(-weak, via_rate >= 0.5)
    rng_shuf = np.random.default_rng(seed + 5000)
    auc_shuf = dc.auc(-rng_shuf.permutation(weak), via_rate >= 0.5)
    spear = dc.spearman(weak, fid.mean(1))
    flipped = dc.decode(th[:, 0]) != codes[:, 0]
    wm = np.repeat(dc.weak_mask(pats), 8, axis=0)
    flip_weak = flipped[wm].mean()
    flip_non = flipped[~wm].mean()
    out["e1"] = {"weak_mean": r(weak.mean()),
                 "fid": r(fid.mean()), "via_rate": r(via_rate.mean()),
                 "auc": r(auc1), "auc_shuffled": r(auc_shuf),
                 "spearman_weak_fid": r(spear),
                 "flip_rate_weak": r(flip_weak),
                 "flip_rate_nonweak": r(flip_non)}

    # E2 majority repair mechanism
    codes4 = np.repeat(pats[:, None, :], 4, axis=1).reshape(-1, 1, dc.N)
    _, thw = dc.repeated_hits(rng, codes4, ETA, 3)
    spec, code = thw[:, 0], codes4[:, 0]
    wounded_fid = dc.fidelity(spec, code)
    partners = np.repeat(dc.cold_phases(rng, code[:, None, :]), 2, axis=1)
    s_maj, p_maj = dc.couple_repair(spec, partners, 0.5, 5)
    diss = np.repeat(dc.cold_phases(rng, (1 - code)[:, None, :]), 2, axis=1)
    s_dis, _ = dc.couple_repair(spec, diss, 0.5, 5)
    th_pin = dc.integrate(spec[:, None, :], dc.steps_for(10),
                          pin=(0, code, 0.5))
    s_pin = dc.integrate(th_pin, dc.steps_for(2))[:, 0]
    wflip = dc.decode(spec) != code
    wm2 = dc.weak_mask(code)

    def flipback(s2):
        back = dc.decode(s2) == code
        return (r(back[wflip & wm2].mean()),
                r(back[wflip & ~wm2].mean()))

    maj_w, maj_n = flipback(s_maj)
    pin_w, pin_n = flipback(s_pin)
    out["e2"] = {"wounded_fid": r(wounded_fid.mean()),
                 "majority_fid": r(dc.fidelity(s_maj, code).mean()),
                 "majority_via": r((dc.fidelity(s_maj, code) >= dc.VIABLE).mean()),
                 "partner_fid": r(dc.fidelity(
                     p_maj, np.repeat(code[:, None, :], 2, axis=1)).mean()),
                 "majority_flipback_weak": maj_w,
                 "majority_flipback_nonweak": maj_n,
                 "codepin_fid": r(dc.fidelity(s_pin, code).mean()),
                 "codepin_flipback_weak": pin_w,
                 "codepin_flipback_nonweak": pin_n,
                 "dissenter_fid_own": r(dc.fidelity(s_dis, code).mean())}

    # E3 overlap sweep
    base = np.concatenate([dc.grf_patterns(rng, 50, s)
                           for s in (3, 4, 6, 8)])
    k = 8
    e3 = {}
    jac_all, fid_all = [], []
    for f in (0.0, 0.5, 1.0):
        spec_code = base.copy()
        part_codes = []
        for t in range(len(base)):
            S = rng.choice(dc.N, k, replace=False)
            spec_code[t, S] ^= 1
            pcs = []
            for _m in range(2):
                pc = base[t].copy()
                n_shared = int(f * k)
                shared = (rng.choice(S, n_shared, replace=False)
                          if n_shared else np.array([], int))
                rest = rng.choice(
                    [i for i in range(dc.N) if i not in S],
                    k - n_shared, replace=False)
                pc[np.concatenate([shared, rest]).astype(int)] ^= 1
                pcs.append(pc)
            part_codes.append(pcs)
        part_codes = np.array(part_codes)
        spec3 = dc.cold_phases(rng, spec_code[:, None, :])[:, 0]
        partners3 = dc.cold_phases(rng, part_codes)
        s3, p3 = dc.couple_repair(spec3, partners3, 0.5, 5)
        fid3 = dc.fidelity(s3, base)
        ws = dc.weak_mask(spec_code)
        wp = dc.weak_mask(part_codes.reshape(-1, dc.N)).reshape(
            len(base), 2, dc.N)
        inter = np.sum(ws[:, None, :] & wp, axis=2).mean(1)
        union = np.sum(ws[:, None, :] | wp, axis=2).mean(1)
        jac = inter / np.maximum(union, 1)
        jac_all.extend(jac.tolist())
        fid_all.extend(fid3.tolist())
        e3[str(f)] = {"repair_fid": r(fid3.mean()),
                      "repair_via": r((fid3 >= dc.VIABLE).mean()),
                      "partner_fid": r(dc.fidelity(
                          p3, np.repeat(base[:, None, :], 2, axis=1)).mean()),
                      "weak_spec": r(dc.weak_count(spec_code).mean()),
                      "weak_part": r(dc.weak_count(
                          part_codes.reshape(-1, dc.N)).mean()),
                      "jaccard": r(jac.mean())}
    e3["spearman_jaccard_fid"] = r(dc.spearman(jac_all, fid_all))
    out["e3"] = e3

    # E4 shielding composition
    pool = np.concatenate([dc.grf_patterns(rng, 200, s)
                           for s in (2, 3, 4, 6, 8)])
    pw = dc.weak_count(pool)
    low = pool[pw <= 1][:100]
    high = pool[pw >= 3][:100]
    e4 = {"n_low": int(len(low)), "n_high": int(len(high)),
          "weak_low": r(dc.weak_count(low).mean()),
          "weak_high": r(dc.weak_count(high).mean())}
    for name, basep in (("low", low), ("high", high)):
        hist_t, _ = dc.repeated_hits(
            rng, np.repeat(basep[:, None, :], 3, axis=1), ETA, 6)
        hist_s, _ = dc.repeated_hits(rng, basep[:, None, :], ETA, 6)
        e4[name] = {
            "trio_fid": [r(x) for x in hist_t.mean(axis=(1, 2))],
            "trio_via": [r(x) for x in (hist_t >= dc.VIABLE).mean(axis=(1, 2))],
            "single_fid": [r(x) for x in hist_s.mean(axis=(1, 2))]}
    out["e4"] = e4

    # E5 flip + shield
    pool5 = np.concatenate([dc.grf_patterns(rng, 200, s)
                            for s in (2, 3, 4)])
    high5 = pool5[dc.weak_count(pool5) >= 3][:120]
    edited = np.array([dc.greedy_weak_flips(c, 2)[0] for c in high5])
    walled = np.array([
        dc.wall_matched_edit(
            c, int(dc.wall_edges(high5[i]) - dc.wall_edges(edited[i])),
            rng)[0] for i, c in enumerate(high5)])
    e5 = {"n": int(len(high5)),
          "weak_orig": r(dc.weak_count(high5).mean()),
          "weak_edited": r(dc.weak_count(edited).mean()),
          "weak_walled": r(dc.weak_count(walled).mean()),
          "walls_orig": r(dc.wall_edges(high5).mean()),
          "walls_edited": r(dc.wall_edges(edited).mean()),
          "walls_walled": r(dc.wall_edges(walled).mean())}
    for name, member0 in (("none", high5), ("weakflip", edited),
                          ("walledit", walled)):
        codes5 = np.stack([member0, high5, high5], axis=1)
        hist5, _ = dc.repeated_hits(rng, codes5, ETA, 6)
        e5[name] = {
            "group_fid": [r(x) for x in hist5.mean(axis=(1, 2))],
            "high_member_fid_h6": r(hist5[5, :, 1:].mean()),
            "member0_fid_h6": r(hist5[5, :, 0].mean())}
    out["e5"] = e5

    claims = {
        "C1": out["e1"]["auc"] >= 0.70,
        "C2": out["e1"]["spearman_weak_fid"] <= -0.35,
        "C3": 0.40 <= out["e1"]["auc_shuffled"] <= 0.60,
        "C4": out["e1"]["flip_rate_weak"] >= 2 * out["e1"]["flip_rate_nonweak"],
        "C5": maj_n - maj_w >= 0.20,
        "C6": pin_n - pin_w >= 0.10,
        "C7": out["e2"]["dissenter_fid_own"] <= out["e2"]["wounded_fid"],
        "C8": (e3["0.0"]["repair_fid"] - e3["1.0"]["repair_fid"] >= 0.05
               and e3["0.0"]["repair_fid"] >= e3["0.5"]["repair_fid"]
               >= e3["1.0"]["repair_fid"]),
        "C9": e3["spearman_jaccard_fid"] <= -0.30,
        "C10": e4["low"]["trio_fid"][5] - e4["high"]["trio_fid"][5] >= 0.02,
        "C11": (e4["low"]["trio_fid"][5] - e4["low"]["single_fid"][5] >= 0.03
                and e4["high"]["trio_fid"][5] - e4["high"]["single_fid"][5] >= 0.03),
        "C12": (e5["weakflip"]["group_fid"][5] - e5["walledit"]["group_fid"][5] >= 0.005
                and e5["weakflip"]["group_fid"][5] - e5["none"]["group_fid"][5] >= 0.005),
    }
    out["claims"] = {k: bool(v) for k, v in claims.items()}
    out["score"] = f"{sum(claims.values())}/{len(claims)}"
    return out


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 111
    res = main(seed)
    print(json.dumps(res, indent=1, sort_keys=True))
    if seed == 111:
        with open("results_v0.1.0.json", "w") as fh:
            json.dump(res, fh, indent=1, sort_keys=True)
            fh.write("\n")
