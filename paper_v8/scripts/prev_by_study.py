"""Per-study product-unit prevalence difference (raw - past., %) for selected SGBs in mixed studies."""
import numpy as np, pandas as pd
def prevalence_table(meta, X, sgbs, species_list):
    meta = meta.copy(); meta["raw"] = (meta.pasteurization == "No").astype(int)
    mixed = [d for d, g in meta.groupby("dataset_name") if g.raw.nunique() == 2]
    idx = {}
    for sp in species_list:
        hits = [i for i, s in enumerate(sgbs) if f"|s__{sp}|" in s]
        idx[sp] = hits
    rows = []
    for d in mixed:
        g = meta[meta.dataset_name == d]
        units = g.groupby(["prod_key", "raw"]).groups
        for sp in species_list:
            if not idx[sp]: continue
            det = (X[:, idx[sp]] > 0).any(axis=1)
            pr = {1: [], 0: []}
            for (pk, r), ii in units.items():
                pr[r].append(bool(det[np.asarray(ii)].any()))
            rows.append(dict(study=d, species=sp, prev_raw=np.mean(pr[1]), prev_past=np.mean(pr[0]),
                             n_raw_units=len(pr[1]), n_past_units=len(pr[0]),
                             absent=(not any(pr[1]) and not any(pr[0]))))
    t = pd.DataFrame(rows); t["diff"] = (t.prev_raw - t.prev_past) * 100
    return t
