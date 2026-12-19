"""Dump strict + probe cohort (meta + abundance matrix) for a run configuration.
usage: python3 -I dump_cohort.py <tag> <overrides_csv> [exclude_csv]   (env LAB_MAP selects grouping)"""
import sys, os
sys.path.insert(0, os.environ.get("PIPELINE_DIR", "reruns_v7.3/scripts"))
from pathlib import Path
import numpy as np, pandas as pd
import run_phase1_v5 as rp

tag, ov = sys.argv[1], sys.argv[2]
R = Path(os.environ.get("CFMD_DATA_DIR", "data"))
out = Path(os.environ.get("COHORT_DIR", "cohort"))
ms, Xs, ys, um_s, mf, Xf, um_f, sgbs, exlog = rp.load_cfmd_cohort(R / "cFMD_v1.3.2.zip", R, Path(ov))
ms.to_csv(out / f"meta_strict_{tag}.csv", index=False)
mf.to_csv(out / f"meta_fac_{tag}.csv", index=False)
np.savez_compressed(out / f"X_{tag}.npz", Xs=Xs, Xf=Xf, sgbs=np.array(sgbs), y=ys)
print(tag, ms.shape, mf.shape, len(sgbs), exlog)
