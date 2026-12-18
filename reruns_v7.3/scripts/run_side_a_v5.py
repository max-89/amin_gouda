#!/usr/bin/env python3
"""Recipe-matched conditional permutation (Side Analysis A) for v5 expanded 7-mixed-lab cohort."""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed


def _import_v5(pdir: str):
    if pdir not in sys.path:
        sys.path.insert(0, pdir)
    import run_phase1_v5 as P  # noqa: E402
    return P


def clr_oof(y, cache, n):
    from sklearn.linear_model import LogisticRegression
    oof = np.full(n, np.nan)
    for _, tr, te, _m_tr, _m_te, zc_tr, zc_te in cache:
        y_tr = y[tr]
        if len(np.unique(y_tr)) < 2:
            continue
        clf = LogisticRegression(C=0.05, class_weight="balanced", max_iter=500, random_state=42)
        oof[te] = clf.fit(zc_tr, y_tr).predict_proba(zc_te)[:, 1]
    return oof


def auroc_set(P, y, s, studies, cells, complete):
    v = ~np.isnan(s)
    ws = P.stratified_within_study_auroc(y[v], s[v], studies[v])
    wc = P.stratified_within_study_auroc(y[v], s[v], cells[v])
    vc = v & complete
    wcc = P.stratified_within_study_auroc(y[vc], s[vc], cells[vc])
    return {
        "pooled": P.fast_auroc(y[v], s[v]),
        "within_study": ws[0], "within_study_pairs": ws[3], "within_study_k": ws[2],
        "within_cell_all": wc[0], "within_cell_all_pairs": wc[3], "within_cell_all_k": wc[2],
        "within_cell_complete": wcc[0], "within_cell_complete_pairs": wcc[3],
        "within_cell_complete_k": wcc[2],
    }


def permute_in_strata(rng, y, strata, pk):
    y_perm = y.copy()
    for s in np.unique(strata):
        ix = np.where(strata == s)[0]
        seen, clusters, labs = {}, [], []
        for i in ix:
            key = (pk[i], int(y[i]))
            if key not in seen:
                seen[key] = len(clusters)
                clusters.append([])
                labs.append(int(y[i]))
            clusters[seen[key]].append(i)
        if len(set(labs)) < 2:
            continue
        perm = rng.permutation(np.asarray(labs, dtype=int))
        for c, lab in zip(clusters, perm):
            y_perm[c] = lab
    return y_perm


def _perm_chunk(pdir, idxs, y, cells, pk, cache, studies, complete, base):
    P = _import_v5(pdir)
    out = []
    for i in idxs:
        rng = np.random.default_rng(base + int(i))
        yp = permute_in_strata(rng, y, cells, pk)
        s = clr_oof(yp, cache, len(y))
        r = auroc_set(P, yp, s, studies, cells, complete)
        r["perm"] = int(i)
        r["n_labels_changed"] = int((yp != y).sum())
        out.append(r)
    return out


TABLE4_SGBS = [
    ("Lactobacillus_delbrueckii", "SGB7020", -1),
    ("Leuconostoc_mesenteroides", "SGB7126", +1),
    ("Lactococcus_lactis", "SGB7985", +1),
    ("Lacticaseibacillus_paracasei", "SGB7142", +1),
    ("Brevibacterium_aurantiacum", "SGB16639", +1),
    ("Limosilactobacillus_fermentum", "SGB7106", +1),
    ("Lacticaseibacillus_casei", "SGB7143", +1),
    ("Thermus_thermophilus", "SGB17566", -1),
    ("Streptococcus_raffinosi", "SGB8005", -1),
    ("Enterococcus_faecalis", "SGB7962", +1),
    ("Schleiferilactobacillus_harbinensis", "SGB7136", +1),
    ("Lacticaseibacillus_rhamnosus", "SGB7144", +1),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, required=True)
    ap.add_argument("--overrides-csv", type=str, required=True)
    ap.add_argument("--out-dir", type=str, required=True)
    ap.add_argument("--n-perm", type=int, default=1000)
    args = ap.parse_args()

    pdir = str(Path(__file__).resolve().parent)
    P = _import_v5(pdir)
    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    meta, X, y, _, _, _, _, all_sgbs, _ = P.load_cfmd_cohort(
        data_dir / "cFMD_v1.3.2.zip", data_dir=data_dir, overrides_csv=Path(args.overrides_csv)
    )

    studies = meta["dataset_name"].to_numpy()
    tech = meta["technology_of_production"].to_numpy()
    starter = meta["starter_culture"].to_numpy()
    cells = np.array([f"{a}|{b}|{c}" for a, b, c in zip(studies, tech, starter)])
    complete = (tech != "__MISSING__") & (starter != "__MISSING__")
    pk = meta["prod_key"].to_numpy()

    cache = P.build_perm_outer_cache(meta, X)
    fixed = P.fixed_pipeline_eval(-1, meta, X, y, cache)
    s_obs = clr_oof(y, cache, len(y))
    obs = auroc_set(P, y, s_obs, studies, cells, complete)
    chk = abs(obs["within_study"] - fixed["Bio_CLR_LogReg_within_study_auroc"])
    assert chk < 1e-9, f"Diff {chk}"

    pd.DataFrame({"dataset_name": studies, "prod_key": pk, "cell": cells, "y_raw": y, "clr_oof": s_obs}).to_csv(
        out_dir / "a_oof_clr_fixedC_v5.csv", index=False
    )

    rows = []
    for c in np.unique(cells):
        m = cells == c
        n1, n0 = int(y[m].sum()), int((1 - y[m]).sum())
        rows.append({
            "cell": c, "dataset_name": studies[m][0], "technology": tech[m][0], "starter": starter[m][0],
            "complete": bool(complete[m][0]), "n_raw": n1, "n_past": n0, "n_pairs": n1 * n0,
            "n_raw_prod": int(pd.unique(pk[m & (y == 1)]).size),
            "n_past_prod": int(pd.unique(pk[m & (y == 0)]).size),
            "clr_auroc": P.fast_auroc(y[m], s_obs[m]) if n1 and n0 else np.nan,
        })
    cell_df = pd.DataFrame(rows).sort_values(["n_pairs", "cell"], ascending=[False, True])
    cell_df.to_csv(out_dir / "a_cells_pair_counts_v5.csv", index=False)
    mixed = cell_df[cell_df["n_pairs"] > 0]

    t0 = time.time()
    n_chunks = max(1, min(args.n_perm, 50))
    chunks = [list(range(k, args.n_perm, n_chunks)) for k in range(n_chunks)]
    chunks = [c for c in chunks if c]
    res = Parallel(n_jobs=-1, backend="loky")(
        delayed(_perm_chunk)(pdir, c, y, cells, pk, cache, studies, complete, 20261129) for c in chunks
    )
    perm_df = pd.DataFrame([r for ch in res for r in ch]).sort_values("perm")
    perm_df.to_csv(out_dir / f"a_cond_perm_null_{args.n_perm}_v5.csv", index=False)

    summ = {"n_perm": int(len(perm_df)), "elapsed_s": round(time.time() - t0, 1)}
    for key in ["within_study", "within_cell_all", "within_cell_complete", "pooled"]:
        col = perm_df[key].to_numpy(dtype=float)
        col = col[np.isfinite(col)]
        k = int((col >= obs[key]).sum())
        summ[key] = {
            "obs": obs[key], "null_mean": float(col.mean()),
            "null_sd": float(col.std(ddof=1)) if len(col) > 1 else np.nan,
            "k_ge": k, "n": int(len(col)), "p": (k + 1) / (len(col) + 1),
        }

    # Within-cell prevalence shifts
    pres = X > 0
    mixed_cells = mixed["cell"].tolist()
    K = X.shape[1]
    w_all = np.zeros(K); wsum_all = 0.0
    n_rgt = np.zeros(K, dtype=int); n_pgt = np.zeros(K, dtype=int)
    units_present = np.zeros(K, dtype=int)
    for c in mixed_cells:
        m = cells == c
        r_keys = pd.unique(pk[m & (y == 1)])
        p_keys = pd.unique(pk[m & (y == 0)])
        r_vec = np.array([pres[m & (pk == q) & (y == 1)].any(axis=0) for q in r_keys])
        p_vec = np.array([pres[m & (pk == q) & (y == 0)].any(axis=0) for q in p_keys])
        d = r_vec.mean(axis=0) - p_vec.mean(axis=0)
        w = float(len(r_keys) * len(p_keys))
        w_all += w * d; wsum_all += w
        n_rgt += (d > 0); n_pgt += (d < 0)
        units_present += r_vec.sum(axis=0) + p_vec.sum(axis=0)

    tax = pd.DataFrame({
        "sgb": all_sgbs,
        "species": [s.split("|s__")[-1].split("|")[0] if "|s__" in s else "" for s in all_sgbs],
        "diff_pairweighted_all": w_all / wsum_all if wsum_all else np.nan,
        "cells_raw_gt_past": n_rgt, "cells_past_gt_raw": n_pgt,
        "units_present": units_present,
    })
    t4_rows = []
    for sp, sgb, v4_dir in TABLE4_SGBS:
        hit = tax[tax["sgb"].str.endswith(f"|t__{sgb}")]
        r = hit.iloc[0].to_dict() if len(hit) else {"sgb": sgb, "species": sp, "diff_pairweighted_all": np.nan, "cells_raw_gt_past": 0, "cells_past_gt_raw": 0, "units_present": 0}
        r["v4_mixed_prev_dir"] = v4_dir
        r["v5_within_cell_dir"] = int(np.sign(r["diff_pairweighted_all"])) if pd.notna(r["diff_pairweighted_all"]) else 0
        t4_rows.append(r)
    t4_df = pd.DataFrame(t4_rows)
    t4_df.to_csv(out_dir / "a_taxa_within_cell_v5.csv", index=False)

    out_summary = {
        "observed": obs, "cond_perm": summ,
        "n_mixed_cells": int(len(mixed)),
        "table4_dir_agree_v4": int((t4_df["v5_within_cell_dir"] == t4_df["v4_mixed_prev_dir"]).sum()),
    }
    (out_dir / "side_a_v5_summary.json").write_text(json.dumps(out_summary, indent=2), encoding="utf-8")
    print(f"SIDE_A_V5 PASS n_perm={summ['n_perm']} ws={obs['within_study']:.4f} vs null={summ['within_study']['null_mean']:.4f} p={summ['within_study']['p']:.4f}")


if __name__ == "__main__":
    main()
