"""
Phase 2-ready Leakage-Free Classical & Confound Benchmark v2 on cFMD v1.3.2.

Addresses all Round 3 statistical, stacking, conformal, and biomarker audit findings:
  1. Honest non-zero permutation-style bootstrap p-values: p = 2*(k+1)/(B+1), B=10,000,
     using study-stratified product-cluster resampling.
  2. One frozen primary combined model (Combined_Stack_CLR_Meta) over a fixed
     6-test confirmatory Holm family (3 powered mixed Tier 1A studies + Tier 2B
     within-study 6-mixed LGO + Tier 1B UNINA->NonUNINA within-study + Tier 1B
     NonUNINA->UNINA within-study); no duplicated rows, all else exploratory.
  3. Stratified within-study AUROC + DerSimonian-Laird & HKSJ random-effects
     meta-analysis of per-study delta-AUROC with I^2 and tau^2.
  4. Nested C-grid tuning strictly inside training folds (matched tuning budget);
     lab-grouped inner OOF for cross-lab stackers; missingness indicators +
     complete-metadata sensitivity check; drops asymmetric training-only study
     centering from primary arms (symmetric label-free test centering kept as sensitivity).
  5. Permutation within-study null (count set by --n-perm) scored on BOTH within-study (~0.50 null)
     and pooled (~0.785 single-class inflation) AUROCs.
  6. Fixed-model finite-sample Mondrian split conformal evaluation (class-conditional
     coverage, set size, abstention, trivial-abstain flag) + out-of-study Facoltative audit.
  7. Within-mixed-study product-level biomarker prevalences + Salter 2014 kit-contaminant
     risk flags + full per-study source-paper audit sheet for Prof. Amin Gouda.

v3 Clean-Cohort Upgrade: excludes PfeferT_xxxx (broth-enriched E. coli-spiked) &
  thermised rows, adds product-cluster permutations, stacker offset diagnostics,
  and No-Thermisation-Facoltative sensitivity.
Outputs cleanly into h:/Amin_gouda/results_v3/ without modifying v1/v2.

v4 (2026-11-28), limited changes; all other code is v3:
  1. The observed LGO AUROCs are also computed with the permutation null's own fixed-C
     pipeline (recipe C=1.0, CLR C=0.05, max_iter 500); p-values use these matched values.
     Tuned observed values stay in the output, labelled as unmatched. p = (k+1)/(n+1).
  3. Prevalence and co-occurrence use one unit per (study, product key, label).
  4. Non-cooked subset: starter == Selected, technology in {Uncooked, Semicooked} (no cooked curd, no pasta filata, no unknown).
  7c. Log: SGBs non-zero in the strict cohort, MetaRefSGB version per study.
  8. Stale counts in strings now come from the data.
  Logging only: count of fitted folds with no learned stacker (behaviour unchanged).
"""

import argparse
import io
import json
import math
import time
import warnings
import zipfile
from pathlib import Path

warnings.filterwarnings("ignore", message="X does not have valid feature names")

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import stats
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import OneHotEncoder, StandardScaler

try:
    import xgboost as xgb
    HAS_XGB = True
except Exception:
    HAS_XGB = False

try:
    import lightgbm as lgb
    HAS_LGBM = True
except Exception:
    HAS_LGBM = False

try:
    import shap
    HAS_SHAP = True
except Exception:
    HAS_SHAP = False


STARTER_SPECIES = (
    "s__Streptococcus_thermophilus",
    "s__Lactococcus_lactis",
    "s__Lactococcus_cremoris",
    "s__Lactobacillus_helveticus",
    "s__Lactobacillus_delbrueckii",
)

UNINA_STUDIES = {
    "CM_UNINA_FFOOD",
    "DeFilippisF_xxxx",
    "MASTER_WP4_UNINA_1",
    "MASTER_WP4_UNINA_2",
    "UNINA_SM_2025",
}


# --- Sensitivity patch: alternative laboratory groupings (env LAB_MAP = B | C | D; LAB_MERGE=1 means B) ---
import os as _os
_TEAGASC_OLD = ["WalshAM_2020", "BertuzziAS_2018", "LeechJ_2020", "QuigleyL_2016"]
_LAB_MAPS = {
    # B: TEAGASC_1 with the older Teagasc studies
    "B": {**{s: "TEAGASC" for s in _TEAGASC_OLD}, "MASTER_WP4_TEAGASC_1": "TEAGASC",
          "MilaniC_2019": "PARMA", "FontanaF_2023": "PARMA", "WolfeBE_2014": "DUTTON", "SaakC_2023": "DUTTON"},
    # C: provenance-based (TEAGASC_1 sequenced with the MASTER/UNINA datasets at Trento)
    "C": {**{s: "TEAGASC" for s in _TEAGASC_OLD}, "MASTER_WP4_TEAGASC_1": "UNINA",
          "MilaniC_2019": "PARMA", "FontanaF_2023": "PARMA", "WolfeBE_2014": "DUTTON", "SaakC_2023": "DUTTON"},
    # D: TEAGASC_1 bridges UNINA and Teagasc, so both form one block
    "D": {**{s: "UNINA" for s in _TEAGASC_OLD}, "MASTER_WP4_TEAGASC_1": "UNINA",
          "MilaniC_2019": "PARMA", "FontanaF_2023": "PARMA", "WolfeBE_2014": "DUTTON", "SaakC_2023": "DUTTON"},
}
def _lab_of(ds_series):
    base = np.where(ds_series.isin(UNINA_STUDIES), "UNINA", ds_series.astype(str))
    key = _os.environ.get("LAB_MAP") or ("B" if _os.environ.get("LAB_MERGE") == "1" else None)
    if key:
        mp = _LAB_MAPS[key]
        base = np.array([mp.get(str(d), b) for d, b in zip(ds_series, base)], dtype=object)
    return base

MIXED_STUDIES = [
    "UNINA_SM_2025",
    "WalshAM_2020",
    "DeFilippisF_xxxx",
    "MASTER_WP4_UNINA_1",
    "WolfeBE_2014",
    "CM_UNINA_FFOOD",
]

POWERED_MIXED_STUDIES = [
    "UNINA_SM_2025",
    "DeFilippisF_xxxx",
    "WolfeBE_2014",
]

# Salter et al. (2014) BMC Biology kit/reagent contaminant genera
KIT_CONTAMINANT_GENERA = (
    "|g__Cutibacterium|",
    "|g__Bradyrhizobium|",
    "|g__Sphingomonas|",
    "|g__Ralstonia|",
    "|g__Methylobacterium|",
    "|g__Burkholderia|",
    "|g__Acinetobacter|",
    "|g__Stenotrophomonas|",
    "|g__Novosphingobium|",
    "|g__Comamonas|",
    "|g__Brevundimonas|",
)

EXCLUDED_STUDIES = {"PfeferT_xxxx"}

C_GRID_DEFAULT = (0.01, 0.05, 0.2, 1.0)

# v4 logging only: one entry per fit_predict_fold call -> (learned stacker fitted, stack key present)
STACK_LEARNED_LOG = []


def assign_dairy_guild(sgb: str) -> str:
    starters = (
        "s__Streptococcus_thermophilus",
        "s__Lactococcus_lactis",
        "s__Lactococcus_cremoris",
        "s__Lactobacillus_helveticus",
        "s__Lactobacillus_delbrueckii",
        "s__Propionibacterium_freudenreichii",
        "s__Leuconostoc_mesenteroides",
        "s__Leuconostoc_pseudomesenteroides",
    )
    nslab = (
        "s__Lacticaseibacillus_",
        "s__Lactiplantibacillus_",
        "s__Levilactobacillus_",
        "s__Limosilactobacillus_",
        "s__Lentilactobacillus_",
        "s__Latilactobacillus_",
        "s__Schleiferilactobacillus_",
        "s__Lactobacillus_",
        "s__Pediococcus_",
        "s__Enterococcus_",
    )
    psychro_entero = (
        "s__Pseudomonas_",
        "s__Psychrobacter_",
        "s__Acinetobacter_",
        "s__Brochothrix_",
        "s__Flavobacterium_",
        "s__Enterobacter_",
        "s__Escherichia_",
        "s__Hafnia_",
        "s__Serratia_",
        "s__Klebsiella_",
        "s__Citrobacter_",
        "s__Morganella_",
        "s__Proteus_",
        "o__Enterobacterales",
        "f__Pseudomonadaceae",
        "f__Moraxellaceae",
    )
    staph = ("s__Staphylococcus_", "s__Mammaliicoccus_")
    rind_smear = (
        "s__Brevibacterium_",
        "s__Corynebacterium_",
        "s__Brachybacterium_",
        "s__Halomonas_",
        "s__Psychroflexus_",
        "s__Glutamicibacter_",
        "s__Arthrobacter_",
        "s__Yaniella_",
        "s__Debaryomyces_",
        "s__Geotrichum_",
        "s__Penicillium_",
        "s__Scopulariopsis_",
    )

    if any(t in sgb for t in starters):
        return "Starters"
    if any(t in sgb for t in nslab):
        return "NSLAB"
    if any(t in sgb for t in psychro_entero):
        return "Psychrotrophs_Enterobacterales"
    if any(t in sgb for t in staph):
        return "Staphylococci"
    if any(t in sgb for t in rind_smear):
        return "Rind_Smear_Halotolerant"
    return "Other"


def holm_adjust(pvals):
    p = np.asarray(pvals, dtype=float)
    m = len(p)
    if m == 0:
        return np.array([], dtype=float)
    order = np.argsort(p)
    scaled = np.minimum(1.0, p[order] * (m - np.arange(m)))
    adj_sorted = np.maximum.accumulate(scaled)
    adj = np.empty(m, dtype=float)
    adj[order] = adj_sorted
    return adj


def fast_auroc(y_true, y_score):
    y = np.asarray(y_true)
    s = np.asarray(y_score, dtype=np.float64)
    pos = y == 1
    n1 = int(pos.sum())
    n0 = int(len(y) - n1)
    if n1 == 0 or n0 == 0:
        return np.nan
    ranks = stats.rankdata(s, method="average")
    return float((ranks[pos].sum() - 0.5 * n1 * (n1 + 1)) / (n1 * n0))


def stratified_within_study_auroc(y_true, y_score, studies):
    y = np.asarray(y_true)
    s = np.asarray(y_score, dtype=np.float64)
    st = np.asarray(studies)
    num = 0.0
    den = 0.0
    aucs = []
    for g in np.unique(st):
        m = st == g
        yg = y[m]
        n1 = int((yg == 1).sum())
        n0 = int((yg == 0).sum())
        if n1 == 0 or n0 == 0:
            continue
        auc_g = fast_auroc(yg, s[m])
        w = float(n1 * n0)
        num += w * auc_g
        den += w
        aucs.append(auc_g)
    if den == 0.0:
        return np.nan, np.nan, 0, 0
    return float(num / den), float(np.mean(aucs)), int(len(aucs)), int(den)


def expit(x):
    x = np.asarray(x, dtype=np.float64)
    return 1.0 / (1.0 + np.exp(-np.clip(x, -40.0, 40.0)))


def clip_logit(p, eps=1e-4):
    p = np.clip(p, eps, 1.0 - eps)
    return np.log(p / (1.0 - p))


def load_cfmd_cohort(zip_path: Path, data_dir: Path | None = None, overrides_csv: Path | None = None):
    zf = zipfile.ZipFile(zip_path)
    names = zf.namelist()
    meta_dfs = []
    tax_files = {}
    for n in names:
        if n.endswith("_additional_cheese_metadata.tsv"):
            df = pd.read_csv(io.BytesIO(zf.read(n)), sep="\t", low_memory=False)
            df.columns = [c.strip().lower() for c in df.columns]
            meta_dfs.append(df)
        elif n.endswith("_taxonomic_profiles.tsv"):
            ds = n.split("/")[-2]
            tax_files[ds] = n

    cdf = pd.concat(meta_dfs, ignore_index=True)
    v5_override_log = {"applied": False}

    if overrides_csv is not None and Path(overrides_csv).exists():
        ov = pd.read_csv(overrides_csv, dtype=str, keep_default_na=False)
        relabeled = 0
        added_rows = []
        meta_all = None
        if data_dir is not None and (Path(data_dir) / "cFMD_metadata.tsv").exists():
            meta_all = pd.read_csv(Path(data_dir) / "cFMD_metadata.tsv", sep="\t", low_memory=False)
            meta_all.columns = [c.strip().lower() for c in meta_all.columns]
            meta_lookup = meta_all.drop_duplicates(subset=["dataset_name", "sample_id"]).set_index(["dataset_name", "sample_id"]).to_dict("index")
        else:
            meta_lookup = {}

        if "french_family" not in cdf.columns:
            cdf["french_family"] = np.nan

        for _, r in ov.iterrows():
            ds, sid, act = r["dataset_name"], r["sample_id"], r["action"]
            if act == "relabel":
                m = (cdf["dataset_name"] == ds) & (cdf["sample_id"].astype(str) == sid)
                assert m.sum() == 1, f"Override relabel expected 1 row for {(ds, sid)}, got {m.sum()}"
                for col in ["pasteurization", "commercial_name", "technology_of_production", "starter_culture", "milk_source", "part_of_cheese", "thermisation"]:
                    val = r[col]
                    cdf.loc[m, col] = np.nan if val == "" else val
                relabeled += 1
            elif act == "add":
                base = dict(meta_lookup.get((ds, sid), {}))
                base["dataset_name"] = ds
                base["sample_id"] = sid
                for col in ["pasteurization", "commercial_name", "technology_of_production", "starter_culture", "milk_source", "part_of_cheese", "thermisation", "french_family"]:
                    val = r.get(col, "")
                    base[col] = np.nan if val == "" else val
                added_rows.append(base)
        if added_rows:
            cdf = pd.concat([cdf, pd.DataFrame(added_rows)], ignore_index=True)
        v5_override_log = {
            "applied": True,
            "overrides_file": str(overrides_csv),
            "n_relabeled": relabeled,
            "n_added": len(added_rows),
            "studies_touched": sorted(ov["dataset_name"].unique().tolist()),
        }

    # --- v7.3 data-fix hook: drop listed non-cheese samples (env EXCLUDE_SAMPLES = csv with dataset_name,sample_id) ---
    _ex = _os.environ.get("EXCLUDE_SAMPLES")
    if _ex:
        _exdf = pd.read_csv(_ex, dtype=str)
        _key = set(zip(_exdf["dataset_name"], _exdf["sample_id"]))
        _before = len(cdf)
        cdf = cdf[[(d, str(s)) not in _key for d, s in zip(cdf["dataset_name"], cdf["sample_id"])]].copy()
        v5_override_log["n_excluded_samples_env"] = _before - len(cdf)
        assert _before - len(cdf) == len(_key), "exclusion list did not match exactly"
    target_studies = set(
        cdf[cdf["pasteurization"].isin(["Yes", "No", "Facoltative"])]["dataset_name"].dropna().unique()
    )
    sgb_set = set()
    study_tables = {}
    for ds in sorted(target_studies):
        if ds not in tax_files:
            continue
        df_t = pd.read_csv(io.BytesIO(zf.read(tax_files[ds])), sep="\t", low_memory=False)
        col0 = df_t.columns[0]
        sgb_rows = df_t[df_t[col0].astype(str).str.contains(r"\|t__SGB", regex=True)].copy()
        sgb_rows[col0] = sgb_rows[col0].astype(str)
        sgb_rows = sgb_rows.set_index(col0)
        study_tables[ds] = sgb_rows
        sgb_set.update(sgb_rows.index.tolist())

    all_sgbs = sorted(sgb_set)

    def extract_rows(sub_df):
        matched_rows = []
        matched_vecs = []
        unmatched = []
        for _, row in sub_df.iterrows():
            ds = row["dataset_name"]
            sid = str(row["sample_id"])
            tbl = study_tables.get(ds)
            if tbl is None:
                unmatched.append((ds, sid, str(row.get("commercial_name", ""))))
                continue
            cand1 = f"{ds}__{sid}"
            if cand1 in tbl.columns:
                col_key = cand1
            elif sid in tbl.columns:
                col_key = sid
            else:
                unmatched.append((ds, sid, str(row.get("commercial_name", ""))))
                continue
            s = tbl[col_key].reindex(all_sgbs).fillna(0.0).to_numpy(dtype=np.float32)
            matched_rows.append(row)
            matched_vecs.append(s)
        meta_out = pd.DataFrame(matched_rows).reset_index(drop=True)
        X_out = np.vstack(matched_vecs) if matched_vecs else np.zeros((0, len(all_sgbs)), dtype=np.float32)
        return meta_out, X_out, unmatched

    strict_raw_df = cdf[cdf["pasteurization"].isin(["Yes", "No"])].copy()
    n_pfefer_excluded = int(strict_raw_df["dataset_name"].isin(EXCLUDED_STUDIES).sum())
    strict_df = strict_raw_df[~strict_raw_df["dataset_name"].isin(EXCLUDED_STUDIES)].copy()
    n_thermised_excluded = int((strict_df["thermisation"] == "Yes").sum()) if "thermisation" in strict_df.columns else 0
    if "thermisation" in strict_df.columns:
        strict_df = strict_df[strict_df["thermisation"] != "Yes"].copy()
    fac_df = cdf[cdf["pasteurization"] == "Facoltative"].copy()

    exclusion_log = {
        "n_strict_raw_pasteurization_yes_no": int(len(strict_raw_df)),
        "n_excluded_pfefer_spiked_enriched": n_pfefer_excluded,
        "n_excluded_thermisation_yes": n_thermised_excluded,
        "v5_override_log": v5_override_log,
    }

    meta_strict, X_strict, unmatched_strict = extract_rows(strict_df)
    meta_fac, X_fac, unmatched_fac = extract_rows(fac_df)

    for m in (meta_strict, meta_fac):
        m["prod_key"] = (
            m["dataset_name"].astype(str) + "||" + m["commercial_name"].fillna(m["sample_id"]).astype(str)
        )
        m["lab_group"] = _lab_of(m["dataset_name"])
        if "thermisation" not in m.columns:
            m["thermisation"] = "__MISSING__"
        m["thermisation"] = m["thermisation"].fillna("__MISSING__").astype(str)
        # Preserve missingness indicators BEFORE fillna
        m["tech_is_missing"] = m["technology_of_production"].isna().astype(np.float32)
        m["starter_is_missing"] = m["starter_culture"].isna().astype(np.float32)
        m["n_of_reads"] = pd.to_numeric(m["n_of_reads"], errors="coerce")
        m["median_read_len"] = pd.to_numeric(m["median_read_len"], errors="coerce")
        m["reads_is_missing"] = m["n_of_reads"].isna().astype(np.float32)
        m["readlen_is_missing"] = m["median_read_len"].isna().astype(np.float32)
        for col in [
            "technology_of_production",
            "starter_culture",
            "milk_source",
            "part_of_cheese",
            "dna_extraction_kit",
            "sequencing_platform",
        ]:
            m[col] = m[col].fillna("__MISSING__").astype(str)

    y_strict = (meta_strict["pasteurization"] == "No").astype(int).to_numpy()
    exclusion_log["n_strict_clean"] = int(len(meta_strict))
    return meta_strict, X_strict, y_strict, unmatched_strict, meta_fac, X_fac, unmatched_fac, all_sgbs, exclusion_log


def export_study_audit_sheet(meta_strict, data_dir: Path, out_dir: Path):
    ds_tbl = pd.read_csv(data_dir / "cFMD_datasets.tsv", sep="\t", low_memory=False)
    ds_map = ds_tbl.set_index("Dataset").to_dict("index")

    meta_all = pd.read_csv(data_dir / "cFMD_metadata.tsv", sep="\t", low_memory=False)
    proj_map = {}
    country_map = {}
    for ds, grp in meta_all.groupby("dataset_name"):
        projs = sorted({str(x) for x in grp["project_accession"].dropna().unique() if str(x) != "nan"})
        studs = sorted({str(x) for x in grp["study_accession"].dropna().unique() if str(x) != "nan"})
        ctrys = sorted({str(x) for x in grp["country"].dropna().unique() if str(x) != "nan"})
        proj_map[ds] = "|".join(projs if projs else studs)
        country_map[ds] = "|".join(ctrys)

    rows = []
    for ds, grp in meta_strict.groupby("dataset_name"):
        info = ds_map.get(ds, {})
        n_raw = int((grp["pasteurization"] == "No").sum())
        n_past = int((grp["pasteurization"] == "Yes").sum())
        n_raw_p = int(grp.loc[grp["pasteurization"] == "No", "prod_key"].nunique())
        n_past_p = int(grp.loc[grp["pasteurization"] == "Yes", "prod_key"].nunique())
        acc = str(info.get("Accession number", "")) if pd.notna(info.get("Accession number", np.nan)) else ""
        if not acc:
            acc = proj_map.get(ds, "")
        ver = str(info.get("Version", "cFMDv1.3.2 (new in update)")) if pd.notna(info.get("Version", np.nan)) else "cFMDv1.3.2 (new in update)"
        ref = str(info.get("Reference", "")) if pd.notna(info.get("Reference", np.nan)) else ""
        if not ref and ds == "UNINA_SM_2025":
            ref = f"UNINA cFMD v1.3.2 update ({acc}); verify primary publication record"
        rows.append({
            "dataset_name": ds,
            "lab_group": grp["lab_group"].iloc[0],
            "is_mixed_class": bool(n_raw > 0 and n_past > 0),
            "n_samples": int(len(grp)),
            "n_products": int(grp["prod_key"].nunique()),
            "n_raw_samples": n_raw,
            "n_past_samples": n_past,
            "n_raw_products": n_raw_p,
            "n_past_products": n_past_p,
            "n_missing_commercial_name": int(grp["commercial_name"].isna().sum()),
            "n_named_products": int(grp["commercial_name"].dropna().nunique()),
            "thermisation_values": "|".join(sorted(grp["thermisation"].unique())),
            "countries": country_map.get(ds, ""),
            "technologies": "|".join(sorted(grp["technology_of_production"].unique())),
            "starters": "|".join(sorted(grp["starter_culture"].unique())),
            "kits": "|".join(sorted(grp["dna_extraction_kit"].unique())),
            "platforms": "|".join(sorted(grp["sequencing_platform"].unique())),
            "accession_number": acc,
            "cfmd_version": ver,
            "reference": ref,
            "prof_gouda_label_source_check": "TODO: Vat-logged / PDO-default / Mixed",
            "prof_gouda_notes": "",
        })
    audit_df = pd.DataFrame(rows).sort_values(["is_mixed_class", "n_samples"], ascending=[False, False])
    audit_df.to_csv(out_dir / "study_label_audit_20studies.csv", index=False)
    return audit_df


class FoldCLRTransform(BaseEstimator, TransformerMixin):
    def __init__(self, min_prev=2, pseudocount=1e-4, mask_idx=None, scale=True):
        self.min_prev = min_prev
        self.pseudocount = pseudocount
        self.mask_idx = mask_idx
        self.scale = scale

    def fit(self, X, y=None):
        X_use = X.copy()
        if self.mask_idx is not None and len(self.mask_idx) > 0:
            X_use[:, self.mask_idx] = 0.0
        prev = (X_use > 0).sum(axis=0)
        self.keep_ = prev >= self.min_prev
        if self.keep_.sum() == 0:
            self.keep_ = np.ones(X.shape[1], dtype=bool)
        if self.scale:
            Z = self._clr(X_use[:, self.keep_])
            self.scaler_ = StandardScaler()
            self.scaler_.fit(Z)
        return self

    def _clr(self, X_sub):
        L = np.log(np.clip(X_sub, 0.0, None) + self.pseudocount)
        return L - L.mean(axis=1, keepdims=True)

    def transform(self, X):
        X_use = X.copy()
        if self.mask_idx is not None and len(self.mask_idx) > 0:
            X_use[:, self.mask_idx] = 0.0
        Z = self._clr(X_use[:, self.keep_])
        if self.scale:
            Z = self.scaler_.transform(Z)
        return Z


class FoldPATransform(BaseEstimator, TransformerMixin):
    def __init__(self, min_prev=2, mask_idx=None):
        self.min_prev = min_prev
        self.mask_idx = mask_idx

    def fit(self, X, y=None):
        X_use = X.copy()
        if self.mask_idx is not None and len(self.mask_idx) > 0:
            X_use[:, self.mask_idx] = 0.0
        prev = (X_use > 0).sum(axis=0)
        self.keep_ = prev >= self.min_prev
        if self.keep_.sum() == 0:
            self.keep_ = np.ones(X.shape[1], dtype=bool)
        return self

    def transform(self, X):
        X_use = X.copy()
        if self.mask_idx is not None and len(self.mask_idx) > 0:
            X_use[:, self.mask_idx] = 0.0
        return (X_use[:, self.keep_] > 0).astype(np.float32)


def make_meta_features(df_tr, df_te):
    cols = ["technology_of_production", "starter_culture", "milk_source", "part_of_cheese"]
    enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    M_tr = enc.fit_transform(df_tr[cols])
    M_te = enc.transform(df_te[cols])
    miss_tr = df_tr[["tech_is_missing", "starter_is_missing"]].to_numpy(dtype=np.float32)
    miss_te = df_te[["tech_is_missing", "starter_is_missing"]].to_numpy(dtype=np.float32)
    fnames = enc.get_feature_names_out(cols).tolist() + ["tech_is_missing", "starter_is_missing"]
    return np.hstack([M_tr, miss_tr]), np.hstack([M_te, miss_te]), fnames


def make_tech_features(df_tr, df_te):
    cat_cols = ["dna_extraction_kit", "sequencing_platform"]
    enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    C_tr = enc.fit_transform(df_tr[cat_cols])
    C_te = enc.transform(df_te[cat_cols])

    r_tr_raw = np.log1p(df_tr["n_of_reads"].to_numpy(dtype=float))
    l_tr_raw = df_tr["median_read_len"].to_numpy(dtype=float)
    med_r = float(np.nanmedian(r_tr_raw)) if np.isfinite(r_tr_raw).any() else 0.0
    med_l = float(np.nanmedian(l_tr_raw)) if np.isfinite(l_tr_raw).any() else 150.0
    r_tr = np.where(np.isfinite(r_tr_raw), r_tr_raw, med_r)
    l_tr = np.where(np.isfinite(l_tr_raw), l_tr_raw, med_l)

    r_te_raw = np.log1p(df_te["n_of_reads"].to_numpy(dtype=float))
    l_te_raw = df_te["median_read_len"].to_numpy(dtype=float)
    r_te = np.where(np.isfinite(r_te_raw), r_te_raw, med_r)
    l_te = np.where(np.isfinite(l_te_raw), l_te_raw, med_l)

    sc = StandardScaler()
    N_tr = sc.fit_transform(np.column_stack([r_tr, l_tr]))
    N_te = sc.transform(np.column_stack([r_te, l_te]))
    miss_tr = df_tr[["reads_is_missing", "readlen_is_missing"]].to_numpy(dtype=np.float32)
    miss_te = df_te[["reads_is_missing", "readlen_is_missing"]].to_numpy(dtype=np.float32)
    return np.hstack([C_tr, N_tr, miss_tr]), np.hstack([C_te, N_te, miss_te])


def symmetric_study_center_sensitivity(Z_tr, studies_tr, Z_te, studies_te, min_n=5):
    """
    Symmetric label-free per-study centering (sensitivity analysis only):
    both training studies AND held-out test studies with n >= min_n have their
    own study-mean subtracted relative to training global mean. Studies with
    n < min_n remain unshifted relative to training global mean.
    """
    global_mean = Z_tr.mean(axis=0, keepdims=True)
    Z_tr_c = Z_tr.copy()
    for st in np.unique(studies_tr):
        m = studies_tr == st
        if m.sum() >= min_n:
            Z_tr_c[m] = Z_tr[m] - Z_tr[m].mean(axis=0, keepdims=True) + global_mean
    Z_te_c = Z_te.copy()
    for st in np.unique(studies_te):
        m = studies_te == st
        if m.sum() >= min_n:
            Z_te_c[m] = Z_te[m] - Z_te[m].mean(axis=0, keepdims=True) + global_mean
    return Z_tr_c, Z_te_c


def choose_inner_groups(df_tr, y_tr, inner_mode="lab"):
    min_cls = int(min((y_tr == 0).sum(), (y_tr == 1).sum()))
    if inner_mode == "lab":
        for col, min_g in [("lab_group", 4), ("dataset_name", 3)]:
            gvals = df_tr[col].to_numpy()
            if len(np.unique(gvals)) >= min_g and min_cls >= 2:
                ns = min(5, len(np.unique(gvals)), min_cls)
                sgkf = StratifiedGroupKFold(n_splits=ns)
                valid_folds = sum(
                    len(np.unique(y_tr[itr])) == 2 for itr, _ in sgkf.split(gvals, y_tr, gvals)
                )
                if valid_folds >= 2:
                    return gvals, col
    return df_tr["prod_key"].to_numpy(), "prod_key"


def fit_tuned_logreg(X_tr, y_tr, groups_tr, C_grid=C_GRID_DEFAULT, fixed_C=None):
    if fixed_C is not None:
        return LogisticRegression(
            C=fixed_C, class_weight="balanced", max_iter=2000, random_state=42
        ).fit(X_tr, y_tr), fixed_C

    n_uniq = len(np.unique(groups_tr))
    min_cls = int(min((y_tr == 0).sum(), (y_tr == 1).sum()))
    n_sp = min(3, n_uniq, min_cls)
    if n_sp < 2:
        best_C = 0.05 if X_tr.shape[1] > 100 else 1.0
        return LogisticRegression(
            C=best_C, class_weight="balanced", max_iter=2000, random_state=42
        ).fit(X_tr, y_tr), best_C

    sgkf = StratifiedGroupKFold(n_splits=n_sp)
    splits = [(itr, iva) for itr, iva in sgkf.split(X_tr, y_tr, groups_tr) if len(np.unique(y_tr[itr])) == 2]
    if len(splits) == 0:
        best_C = 0.05 if X_tr.shape[1] > 100 else 1.0
        return LogisticRegression(
            C=best_C, class_weight="balanced", max_iter=2000, random_state=42
        ).fit(X_tr, y_tr), best_C

    best_auc = -1.0
    best_C = C_grid[0]
    for c_val in C_grid:
        oof = np.full(len(y_tr), np.nan)
        for itr, iva in splits:
            clf_i = LogisticRegression(
                C=c_val, class_weight="balanced", max_iter=2000, random_state=42
            ).fit(X_tr[itr], y_tr[itr])
            oof[iva] = clf_i.predict_proba(X_tr[iva])[:, 1]
        v = ~np.isnan(oof)
        if len(np.unique(y_tr[v])) == 2:
            auc = fast_auroc(y_tr[v], oof[v])
            if auc > best_auc + 1e-12:
                best_auc = auc
                best_C = c_val

    final_clf = LogisticRegression(
        C=best_C, class_weight="balanced", max_iter=2000, random_state=42
    ).fit(X_tr, y_tr)
    return final_clf, best_C


def fit_predict_fold(
    df_tr, X_tr, y_tr, df_te, X_te, starter_idx,
    inner_mode="prod", compute_inner_oof=True, fast_perm_only=False,
    only_primary_stack=False, return_meta=False
):
    preds = {}
    fold_info = {"inner_mode_req": inner_mode, "inner_group_used": "none"}

    groups_tr, used_gcol = choose_inner_groups(df_tr, y_tr, inner_mode=inner_mode)
    fold_info["inner_group_used"] = used_gcol

    # 1. Gauge Metadata (nested C-tuned unless fast_perm_only)
    M_tr, M_te, _ = make_meta_features(df_tr, df_te)
    clf_meta, c_meta = fit_tuned_logreg(M_tr, y_tr, groups_tr, fixed_C=(1.0 if fast_perm_only else None))
    preds["Gauge_Metadata"] = clf_meta.predict_proba(M_te)[:, 1]
    fold_info["C_meta"] = c_meta

    # 2. Bio CLR LogReg
    clr_tf = FoldCLRTransform(min_prev=2)
    Zc_tr = clr_tf.fit_transform(X_tr)
    Zc_te = clr_tf.transform(X_te)
    clf_clr, c_clr = fit_tuned_logreg(Zc_tr, y_tr, groups_tr, fixed_C=(0.05 if fast_perm_only else None))
    preds["Bio_CLR_LogReg"] = clf_clr.predict_proba(Zc_te)[:, 1]
    fold_info["C_clr"] = c_clr
    fold_info["clr_coef_full"] = clf_clr.coef_[0]
    fold_info["clr_keep"] = clr_tf.keep_

    if fast_perm_only or only_primary_stack:
        min_cls = int(min((y_tr == 0).sum(), (y_tr == 1).sum()))
        n_u = len(np.unique(groups_tr))
        n_sp = min(5, n_u, min_cls)
        c_m_use = 1.0 if fast_perm_only else c_meta
        c_c_use = 0.05 if fast_perm_only else c_clr
        iter_use = 500 if fast_perm_only else 2000
        if compute_inner_oof and n_sp >= 2:
            sgkf = StratifiedGroupKFold(n_splits=n_sp)
            oof_meta = np.full(len(y_tr), np.nan)
            oof_clr = np.full(len(y_tr), np.nan)
            for itr, iva in sgkf.split(X_tr, y_tr, groups_tr):
                if len(np.unique(y_tr[itr])) < 2:
                    continue
                m_tr_i, m_va_i, _ = make_meta_features(df_tr.iloc[itr], df_tr.iloc[iva])
                c_m = LogisticRegression(C=c_m_use, class_weight="balanced", max_iter=iter_use, random_state=42).fit(m_tr_i, y_tr[itr])
                oof_meta[iva] = c_m.predict_proba(m_va_i)[:, 1]

                tf_c = FoldCLRTransform(min_prev=2)
                zc_i = tf_c.fit_transform(X_tr[itr])
                zc_v = tf_c.transform(X_tr[iva])
                c_c = LogisticRegression(C=c_c_use, class_weight="balanced", max_iter=iter_use, random_state=42).fit(zc_i, y_tr[itr])
                oof_clr[iva] = c_c.predict_proba(zc_v)[:, 1]
            v = (~np.isnan(oof_meta)) & (~np.isnan(oof_clr))
            if v.sum() >= 10 and len(np.unique(y_tr[v])) == 2:
                S_tr = np.column_stack([clip_logit(oof_meta[v]), clip_logit(oof_clr[v])])
                S_te = np.column_stack([clip_logit(preds["Gauge_Metadata"]), clip_logit(preds["Bio_CLR_LogReg"])])
                st_clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000, random_state=42).fit(S_tr, y_tr[v])
                preds["Combined_Stack_CLR_Meta"] = st_clf.predict_proba(S_te)[:, 1]
                fold_info["stack_w_meta"] = float(st_clf.coef_[0][0])
                fold_info["stack_w_clr"] = float(st_clf.coef_[0][1])
        STACK_LEARNED_LOG.append(("stack_w_meta" in fold_info, True))
        if "Combined_Stack_CLR_Meta" not in preds:
            preds["Combined_Stack_CLR_Meta"] = expit(
                0.5 * clip_logit(preds["Gauge_Metadata"]) + 0.5 * clip_logit(preds["Bio_CLR_LogReg"])
            )
        return (preds, fold_info) if return_meta else preds

    # 3. Gauge Technical
    T_tr, T_te = make_tech_features(df_tr, df_te)
    clf_tech, c_tech = fit_tuned_logreg(T_tr, y_tr, groups_tr)
    preds["Gauge_Technical"] = clf_tech.predict_proba(T_te)[:, 1]

    # 4. Bio PA LogReg (nested C-tuned)
    pa_tf = FoldPATransform(min_prev=2)
    Zp_tr = pa_tf.fit_transform(X_tr)
    Zp_te = pa_tf.transform(X_te)
    clf_pa, c_pa = fit_tuned_logreg(Zp_tr, y_tr, groups_tr)
    preds["Bio_PA_LogReg"] = clf_pa.predict_proba(Zp_te)[:, 1]
    fold_info["C_pa"] = c_pa

    # 5. Symmetric label-free test-centered sensitivity check (exploratory only)
    Zc_tr_sc, Zc_te_sc = symmetric_study_center_sensitivity(
        Zc_tr, df_tr["dataset_name"].to_numpy(), Zc_te, df_te["dataset_name"].to_numpy(), min_n=5
    )
    clf_sc, _ = fit_tuned_logreg(Zc_tr_sc, y_tr, groups_tr)
    preds["Sens_Bio_CLR_TestCentered"] = clf_sc.predict_proba(Zc_te_sc)[:, 1]

    # 6. Exploratory Tree Baselines (RF & HistGradientBoostingClassifier [+ XGB/LGBM if installed])
    # Use min_prev=5 for tree models to avoid 5,000+ ultra-sparse columns inflating CPU runtime
    clr_tree = FoldCLRTransform(min_prev=5)
    pa_tree = FoldPATransform(min_prev=5)
    Z_tree_tr = np.hstack([clr_tree.fit_transform(X_tr), pa_tree.fit_transform(X_tr)])
    Z_tree_te = np.hstack([clr_tree.transform(X_te), pa_tree.transform(X_te)])
    rf = RandomForestClassifier(
        n_estimators=300, min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=-1
    ).fit(Z_tree_tr, y_tr)
    preds["Bio_RF"] = rf.predict_proba(Z_tree_te)[:, 1]

    hgb = HistGradientBoostingClassifier(
        max_iter=100, max_depth=4, learning_rate=0.05, l2_regularization=1.0,
        class_weight="balanced", random_state=42
    ).fit(Z_tree_tr, y_tr)
    preds["Bio_HGB"] = hgb.predict_proba(Z_tree_te)[:, 1]

    if HAS_XGB:
        pos_w = max((y_tr == 0).sum() / max((y_tr == 1).sum(), 1), 0.1)
        xgbm = xgb.XGBClassifier(
            n_estimators=200, max_depth=4, learning_rate=0.05, subsample=0.8,
            colsample_bytree=0.5, scale_pos_weight=pos_w, eval_metric="logloss",
            random_state=42, n_jobs=-1,
        ).fit(Z_tree_tr, y_tr)
        preds["Bio_XGB"] = xgbm.predict_proba(Z_tree_te)[:, 1]
    if HAS_LGBM:
        lgbm = lgb.LGBMClassifier(
            n_estimators=200, max_depth=4, num_leaves=15, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.5, class_weight="balanced",
            random_state=42, n_jobs=-1, verbose=-1,
        ).fit(Z_tree_tr, y_tr)
        preds["Bio_LGBM"] = lgbm.predict_proba(Z_tree_te)[:, 1]

    # 7. Starter-Masking Negative Controls (nested C-tuned)
    clr_mask = FoldCLRTransform(min_prev=2, mask_idx=starter_idx)
    Zcm_tr = clr_mask.fit_transform(X_tr)
    Zcm_te = clr_mask.transform(X_te)
    clf_clrm, _ = fit_tuned_logreg(Zcm_tr, y_tr, groups_tr)
    preds["Ctrl_StarterMasked_CLR"] = clf_clrm.predict_proba(Zcm_te)[:, 1]

    pa_mask = FoldPATransform(min_prev=2, mask_idx=starter_idx)
    Zpm_tr = pa_mask.fit_transform(X_tr)
    Zpm_te = pa_mask.transform(X_te)
    clf_pam, _ = fit_tuned_logreg(Zpm_tr, y_tr, groups_tr)
    preds["Ctrl_StarterMasked_PA"] = clf_pam.predict_proba(Zpm_te)[:, 1]

    # 8. Exploratory equal-logit & concatenated fusion
    preds["Combined_EqualLogit_CLR_Meta"] = expit(
        0.5 * clip_logit(preds["Gauge_Metadata"]) + 0.5 * clip_logit(preds["Bio_CLR_LogReg"])
    )
    clf_cat, _ = fit_tuned_logreg(np.hstack([Zc_tr, M_tr * 2.0]), y_tr, groups_tr)
    preds["Combined_CLR_Concat_Meta"] = clf_cat.predict_proba(np.hstack([Zc_te, M_te * 2.0]))[:, 1]

    # 9. PRIMARY COMBINED MODEL: Combined_Stack_CLR_Meta (via lab- or prod-grouped inner OOF)
    min_cls = int(min((y_tr == 0).sum(), (y_tr == 1).sum()))
    n_u = len(np.unique(groups_tr))
    n_splits = min(5, n_u, min_cls)
    if compute_inner_oof and n_splits >= 2:
        sgkf = StratifiedGroupKFold(n_splits=n_splits)
        oof_meta = np.full(len(y_tr), np.nan)
        oof_clr = np.full(len(y_tr), np.nan)
        oof_pa = np.full(len(y_tr), np.nan)
        for itr, iva in sgkf.split(X_tr, y_tr, groups_tr):
            if len(np.unique(y_tr[itr])) < 2:
                continue
            m_tr_i, m_va_i, _ = make_meta_features(df_tr.iloc[itr], df_tr.iloc[iva])
            c_m = LogisticRegression(C=c_meta, class_weight="balanced", max_iter=2000, random_state=42).fit(m_tr_i, y_tr[itr])
            oof_meta[iva] = c_m.predict_proba(m_va_i)[:, 1]

            tf_c = FoldCLRTransform(min_prev=2)
            zc_i = tf_c.fit_transform(X_tr[itr])
            zc_v = tf_c.transform(X_tr[iva])
            c_c = LogisticRegression(C=c_clr, class_weight="balanced", max_iter=2000, random_state=42).fit(zc_i, y_tr[itr])
            oof_clr[iva] = c_c.predict_proba(zc_v)[:, 1]

            tf_p = FoldPATransform(min_prev=2)
            zp_i = tf_p.fit_transform(X_tr[itr])
            zp_v = tf_p.transform(X_tr[iva])
            c_p = LogisticRegression(C=c_pa, class_weight="balanced", max_iter=2000, random_state=42).fit(zp_i, y_tr[itr])
            oof_pa[iva] = c_p.predict_proba(zp_v)[:, 1]

        v = (~np.isnan(oof_meta)) & (~np.isnan(oof_clr))
        if v.sum() >= 10 and len(np.unique(y_tr[v])) == 2:
            lm_v = clip_logit(oof_meta[v])
            lc_v = clip_logit(oof_clr[v])
            S_tr = np.column_stack([lm_v, lc_v])
            S_te = np.column_stack([clip_logit(preds["Gauge_Metadata"]), clip_logit(preds["Bio_CLR_LogReg"])])
            st_clr = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000, random_state=42).fit(S_tr, y_tr[v])
            preds["Combined_Stack_CLR_Meta"] = st_clr.predict_proba(S_te)[:, 1]
            fold_info["stack_w_meta"] = float(st_clr.coef_[0][0])
            fold_info["stack_w_clr"] = float(st_clr.coef_[0][1])

            # Between-study inner-OOF offset diagnostic + mixed-study-only stacker sensitivity
            df_v = df_tr.iloc[v].copy()
            df_v["_y"] = y_tr[v]
            df_v["_lm"] = lm_v
            df_v["_lc"] = lc_v
            offsets = []
            mixed_ds_in_tr = set()
            for ds_k, g_ds in df_tr.assign(_y=y_tr).groupby("dataset_name"):
                if (g_ds["_y"] == 1).any() and (g_ds["_y"] == 0).any():
                    mixed_ds_in_tr.add(ds_k)
            for ds_k, g_ds in df_v.groupby("dataset_name"):
                offsets.append({
                    "dataset_name": str(ds_k),
                    "n": int(len(g_ds)),
                    "y_raw_mean": float(g_ds["_y"].mean()),
                    "is_mixed_in_tr": bool(ds_k in mixed_ds_in_tr),
                    "oof_meta_logit_mean": float(g_ds["_lm"].mean()),
                    "oof_meta_logit_std": float(g_ds["_lm"].std(ddof=0)),
                    "oof_clr_logit_mean": float(g_ds["_lc"].mean()),
                    "oof_clr_logit_std": float(g_ds["_lc"].std(ddof=0)),
                })
            fold_info["inner_oof_study_offsets"] = offsets

            mix_in_v = df_v["dataset_name"].isin(mixed_ds_in_tr).to_numpy()
            if mix_in_v.sum() >= 10 and len(np.unique(y_tr[v][mix_in_v])) == 2:
                st_mix = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000, random_state=42).fit(
                    S_tr[mix_in_v], y_tr[v][mix_in_v]
                )
                preds["Combined_StackMixedOnly_CLR_Meta"] = st_mix.predict_proba(S_te)[:, 1]
                fold_info["stack_mixed_only_w_meta"] = float(st_mix.coef_[0][0])
                fold_info["stack_mixed_only_w_clr"] = float(st_mix.coef_[0][1])

            vp = (~np.isnan(oof_meta)) & (~np.isnan(oof_pa))
            if vp.sum() >= 10 and len(np.unique(y_tr[vp])) == 2:
                Sp_tr = np.column_stack([clip_logit(oof_meta[vp]), clip_logit(oof_pa[vp])])
                Sp_te = np.column_stack([clip_logit(preds["Gauge_Metadata"]), clip_logit(preds["Bio_PA_LogReg"])])
                st_pa = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000, random_state=42).fit(Sp_tr, y_tr[vp])
                preds["Combined_Stack_PA_Meta"] = st_pa.predict_proba(Sp_te)[:, 1]
    else:
        preds["Combined_Stack_CLR_Meta"] = preds["Combined_EqualLogit_CLR_Meta"].copy()

    STACK_LEARNED_LOG.append(("stack_w_meta" in fold_info, "Combined_Stack_CLR_Meta" in preds))
    if "Combined_StackMixedOnly_CLR_Meta" not in preds:
        preds["Combined_StackMixedOnly_CLR_Meta"] = preds["Combined_EqualLogit_CLR_Meta"].copy()

    return (preds, fold_info) if return_meta else preds


def compute_metrics(y_true, y_prob, df_ref=None):
    if len(np.unique(y_true)) < 2:
        return {"n": int(len(y_true)), "n_raw": int((y_true == 1).sum()), "n_past": int((y_true == 0).sum()), "auroc": np.nan}
    ws_auc, ws_unw, n_mix_st, n_pairs = (np.nan, np.nan, 0, 0)
    if df_ref is not None:
        ws_auc, ws_unw, n_mix_st, n_pairs = stratified_within_study_auroc(
            y_true, y_prob, df_ref["dataset_name"].to_numpy()
        )
    return {
        "n": int(len(y_true)),
        "n_raw": int((y_true == 1).sum()),
        "n_past": int((y_true == 0).sum()),
        "n_products": int(df_ref["prod_key"].nunique()) if df_ref is not None else np.nan,
        "auroc": float(fast_auroc(y_true, y_prob)),
        "within_study_auroc": ws_auc,
        "within_study_auroc_unweighted": ws_unw,
        "n_mixed_studies_in_tier": n_mix_st,
        "n_within_study_pairs": n_pairs,
        "auprc": float(average_precision_score(y_true, y_prob)),
        "bal_acc": float(balanced_accuracy_score(y_true, (y_prob >= 0.5).astype(int))),
        "brier": float(brier_score_loss(y_true, y_prob)),
    }


def stratified_product_bootstrap_delta(
    y_true, p_a, p_b, prod_keys, studies=None, metric="pooled", n_boot=10000, seed=42
):
    """
    Study-stratified product-cluster bootstrap for delta_AUROC = metric(a) - metric(b).
    Exact conservative two-sided p-value: p = 2 * (k + 1) / (B_eff + 1), never literal 0.
    """
    rng = np.random.default_rng(seed)
    y_arr = np.asarray(y_true)
    pa = np.asarray(p_a, dtype=np.float64)
    pb = np.asarray(p_b, dtype=np.float64)
    pk = np.asarray(prod_keys)
    st = np.asarray(studies) if studies is not None else np.array(["_ALL_"] * len(y_arr))

    if metric == "within_study":
        auc_a, _, _, _ = stratified_within_study_auroc(y_arr, pa, st)
        auc_b, _, _, _ = stratified_within_study_auroc(y_arr, pb, st)
    else:
        auc_a = fast_auroc(y_arr, pa)
        auc_b = fast_auroc(y_arr, pb)
    obs = float(auc_a - auc_b)

    # Pre-index products inside each study stratum; track which strata are mixed
    strata = []
    mixed_strata_idx = []
    for si, s_val in enumerate(np.unique(st)):
        sm = st == s_val
        p_in_s = []
        for g in np.unique(pk[sm]):
            p_in_s.append(np.where(sm & (pk == g))[0])
        is_mix_s = (y_arr[sm] == 1).any() and (y_arr[sm] == 0).any()
        if is_mix_s:
            mixed_strata_idx.append(si)
        strata.append((s_val, p_in_s))

    deltas = np.empty(n_boot, dtype=np.float64)
    count_valid = 0
    for _ in range(n_boot):
        if metric == "within_study":
            num_a = 0.0
            num_b = 0.0
            den = 0.0
            for si in mixed_strata_idx:
                _, p_list = strata[si]
                m = len(p_list)
                picks = rng.integers(0, m, size=m)
                s_idx = np.concatenate([p_list[k] for k in picks])
                ys = y_arr[s_idx]
                n1 = int((ys == 1).sum())
                n0 = len(ys) - n1
                if n1 == 0 or n0 == 0:
                    continue
                w = float(n1 * n0)
                num_a += w * fast_auroc(ys, pa[s_idx])
                num_b += w * fast_auroc(ys, pb[s_idx])
                den += w
            if den == 0.0:
                continue
            deltas[count_valid] = (num_a - num_b) / den
            count_valid += 1
        else:
            idx_list = []
            for _, p_list in strata:
                m = len(p_list)
                picks = rng.integers(0, m, size=m)
                for k in picks:
                    idx_list.append(p_list[k])
            idx = np.concatenate(idx_list)
            yb = y_arr[idx]
            if len(np.unique(yb)) < 2:
                continue
            deltas[count_valid] = fast_auroc(yb, pa[idx]) - fast_auroc(yb, pb[idx])
            count_valid += 1

    deltas = deltas[:count_valid]
    if count_valid < 20:
        return {
            "auroc_b": float(auc_b),
            "auroc_a": float(auc_a),
            "delta_auroc": obs,
            "boot_se": np.nan,
            "ci_low": np.nan,
            "ci_high": np.nan,
            "p_boot": 1.0,
            "n_boot_valid": int(count_valid),
        }
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    k_tail = min(int((deltas <= 0.0).sum()), int((deltas >= 0.0).sum()))
    p_val = min(1.0, 2.0 * (k_tail + 1) / (count_valid + 1))
    assert p_val > 0.0
    return {
        "auroc_b": float(auc_b),
        "auroc_a": float(auc_a),
        "delta_auroc": obs,
        "boot_se": float(np.std(deltas, ddof=1)),
        "ci_low": float(lo),
        "ci_high": float(hi),
        "p_boot": float(p_val),
        "n_boot_valid": int(count_valid),
    }


def dersimonian_laird_re_meta(study_deltas, study_ses, study_names):
    """DerSimonian-Laird & HKSJ random-effects meta-analysis of per-study delta-AUROC."""
    y = np.asarray(study_deltas, dtype=float)
    se = np.maximum(np.asarray(study_ses, dtype=float), 0.01)
    v = se ** 2
    k = len(y)
    if k < 2:
        return {"k_studies": int(k), "status": "insufficient_studies"}

    w = 1.0 / v
    sum_w = float(w.sum())
    fe_est = float((w * y).sum() / sum_w)
    Q = float((w * (y - fe_est) ** 2).sum())
    df = k - 1
    p_Q = float(1.0 - stats.chi2.cdf(Q, df))
    C = sum_w - float((w ** 2).sum()) / sum_w
    tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
    i2 = max(0.0, (Q - df) / Q * 100.0) if Q > 0 else 0.0

    w_re = 1.0 / (v + tau2)
    sum_wre = float(w_re.sum())
    re_est = float((w_re * y).sum() / sum_wre)
    re_se = float(math.sqrt(1.0 / sum_wre))
    ci_wald = (float(re_est - 1.96 * re_se), float(re_est + 1.96 * re_se))
    p_wald = float(2.0 * (1.0 - stats.norm.cdf(abs(re_est) / re_se)))

    # HKSJ correction for small k
    q_hksj = float((w_re * (y - re_est) ** 2).sum() / df)
    re_se_hksj = float(math.sqrt(max(q_hksj, 1e-12) / sum_wre))
    t_crit = float(stats.t.ppf(0.975, df))
    ci_hksj = (float(re_est - t_crit * re_se_hksj), float(re_est + t_crit * re_se_hksj))
    p_hksj = float(2.0 * (1.0 - stats.t.cdf(abs(re_est) / re_se_hksj, df)))

    weights_pct = (w_re / sum_wre * 100.0).tolist()
    return {
        "k_studies": int(k),
        "studies": list(study_names),
        "study_deltas": [float(x) for x in y],
        "study_ses": [float(x) for x in se],
        "re_weights_pct": [float(x) for x in weights_pct],
        "fe_est": fe_est,
        "re_est": re_est,
        "re_se": re_se,
        "ci_wald_low": ci_wald[0],
        "ci_wald_high": ci_wald[1],
        "p_wald": p_wald,
        "hksj_se": re_se_hksj,
        "ci_hksj_low": ci_hksj[0],
        "ci_hksj_high": ci_hksj[1],
        "p_hksj": p_hksj,
        "Q": Q,
        "p_Q": p_Q,
        "tau2": float(tau2),
        "I2_pct": float(i2),
    }


def run_cv_experiment(df_sub, X_sub, y_sub, starter_idx, inner_mode="prod", n_splits=5):
    sgkf = StratifiedGroupKFold(n_splits=n_splits)
    oof_preds = {}
    for tr, te in sgkf.split(X_sub, y_sub, df_sub["prod_key"]):
        if len(np.unique(y_sub[tr])) < 2:
            continue
        fold_p = fit_predict_fold(
            df_sub.iloc[tr], X_sub[tr], y_sub[tr],
            df_sub.iloc[te], X_sub[te],
            starter_idx, inner_mode=inner_mode, compute_inner_oof=True,
        )
        for k, v in fold_p.items():
            if k not in oof_preds:
                oof_preds[k] = np.full(len(y_sub), np.nan)
            oof_preds[k][te] = v
    return oof_preds


def run_group_leaveout(df_sub, X_sub, y_sub, starter_idx, group_col, inner_mode="lab", fast_perm_only=False, only_primary_stack=False, collect_fold_coefs=False):
    groups = sorted(df_sub[group_col].unique())
    oof_preds = {}
    fold_infos = []
    for g in groups:
        te = np.where(df_sub[group_col].to_numpy() == g)[0]
        tr = np.where(df_sub[group_col].to_numpy() != g)[0]
        if len(np.unique(y_sub[tr])) < 2:
            continue
        fold_p, f_info = fit_predict_fold(
            df_sub.iloc[tr], X_sub[tr], y_sub[tr],
            df_sub.iloc[te], X_sub[te],
            starter_idx, inner_mode=inner_mode, compute_inner_oof=True,
            fast_perm_only=fast_perm_only, only_primary_stack=only_primary_stack, return_meta=True,
        )
        if collect_fold_coefs:
            f_info["held_out_group"] = str(g)
            fold_infos.append(f_info)
        for k, v in fold_p.items():
            if k not in oof_preds:
                oof_preds[k] = np.full(len(y_sub), np.nan)
            oof_preds[k][te] = v
    return (oof_preds, fold_infos) if collect_fold_coefs else oof_preds


def mondrian_conformal_exact(y_cal, p_cal, y_te, p_te, alpha=0.10):
    """Exact finite-sample class-conditional Mondrian conformal prediction with np.quantile(..., method='higher')."""
    s1 = 1.0 - np.asarray(p_cal[y_cal == 1], dtype=np.float64)
    s0 = np.asarray(p_cal[y_cal == 0], dtype=np.float64)
    n1, n0 = len(s1), len(s0)
    if n1 == 0 or n0 == 0:
        return None
    lvl1 = math.ceil((n1 + 1) * (1.0 - alpha)) / n1
    lvl0 = math.ceil((n0 + 1) * (1.0 - alpha)) / n0
    q1 = float(np.quantile(s1, lvl1, method="higher")) if lvl1 <= 1.0 else np.inf
    q0 = float(np.quantile(s0, lvl0, method="higher")) if lvl0 <= 1.0 else np.inf

    p_te = np.asarray(p_te, dtype=np.float64)
    in_raw = (1.0 - p_te) <= q1
    in_past = p_te <= q0
    set_size = in_raw.astype(int) + in_past.astype(int)
    abstain = (set_size == 2)
    empty = (set_size == 0)
    singleton = (set_size == 1)

    cov_all = float(np.where(y_te == 1, in_raw, in_past).mean())
    cov_raw = float(in_raw[y_te == 1].mean()) if (y_te == 1).any() else np.nan
    cov_past = float(in_past[y_te == 0].mean()) if (y_te == 0).any() else np.nan
    acc_sing = float(np.where(y_te[singleton] == 1, in_raw[singleton], in_past[singleton]).mean()) if singleton.any() else np.nan
    return {
        "alpha": float(alpha),
        "nominal_cov": float(1.0 - alpha),
        "n_cal_raw": int(n1),
        "n_cal_past": int(n0),
        "n_test": int(len(y_te)),
        "n_test_raw": int((y_te == 1).sum()),
        "n_test_past": int((y_te == 0).sum()),
        "cov_overall": cov_all,
        "cov_raw": cov_raw,
        "cov_past": cov_past,
        "mean_set_size": float(set_size.mean()),
        "abstain_rate": float(abstain.mean()),
        "singleton_rate": float(singleton.mean()),
        "empty_rate": float(empty.mean()),
        "singleton_acc": acc_sing,
        "q1": q1,
        "q0": q0,
        "is_trivial_abstain": bool(abstain.mean() >= 0.95),
    }


def stratified_product_split(df_sub, y_sub, cal_frac=0.35, seed=42):
    """Split df_sub indices into (train_idx, cal_idx) grouped by prod_key, stratified by (study, label)."""
    rng = np.random.default_rng(seed)
    tr_idx, cal_idx = [], []
    # Stratify by dataset_name + pasteurization so every study with enough products contributes to both train & cal
    for (ds, past), grp in df_sub.assign(_y=y_sub).groupby(["dataset_name", "pasteurization"]):
        prods = sorted(grp["prod_key"].unique())
        rng.shuffle(prods)
        if len(prods) == 1:
            tr_idx.extend(grp.index.tolist())
            continue
        n_cal = max(1, int(round(len(prods) * cal_frac)))
        n_cal = min(n_cal, len(prods) - 1)
        cal_prods = set(prods[:n_cal])
        cal_idx.extend(grp[grp["prod_key"].isin(cal_prods)].index.tolist())
        tr_idx.extend(grp[~grp["prod_key"].isin(cal_prods)].index.tolist())
    return np.array(sorted(tr_idx), dtype=int), np.array(sorted(cal_idx), dtype=int)


def run_fixed_model_conformal_suite(meta_strict, X_strict, y_strict, meta_fac, X_fac, starter_idx, out_dir: Path):
    conf_rows = []
    seeds = [42, 43, 44, 45, 46]
    unina_mask = (meta_strict["lab_group"] == "UNINA").to_numpy()
    non_unina_mixed_mask = ((meta_strict["lab_group"] != "UNINA") & meta_strict["dataset_name"].isin(MIXED_STUDIES)).to_numpy()
    unina_mixed_mask = ((meta_strict["lab_group"] == "UNINA") & meta_strict["dataset_name"].isin(MIXED_STUDIES)).to_numpy()

    def eval_split_across_seeds(split_name, tr_cal_mask, te_mask, inner_mode_tr, cal_frac=0.35, in_dist_threeway=False):
        tr_cal_df = meta_strict[tr_cal_mask].copy()
        per_model_alpha = {}
        for seed in seeds:
            if in_dist_threeway:
                # 60% train / 20% cal / 20% test within tr_cal_df
                tr_c_idx, te_local = stratified_product_split(tr_cal_df, y_strict[tr_cal_mask], cal_frac=0.22, seed=seed)
                sub_tr_df = tr_cal_df.loc[tr_c_idx]
                tr_local, cal_local = stratified_product_split(sub_tr_df, y_strict[tr_c_idx], cal_frac=0.28, seed=seed + 100)
                test_idx = te_local
            else:
                tr_local, cal_local = stratified_product_split(tr_cal_df, y_strict[tr_cal_mask], cal_frac=cal_frac, seed=seed)
                test_idx = np.where(te_mask)[0]

            if len(np.unique(y_strict[tr_local])) < 2 or len(np.unique(y_strict[cal_local])) < 2:
                continue
            eval_cat = np.concatenate([cal_local, test_idx])
            preds = fit_predict_fold(
                meta_strict.iloc[tr_local], X_strict[tr_local], y_strict[tr_local],
                meta_strict.iloc[eval_cat], X_strict[eval_cat],
                starter_idx, inner_mode=inner_mode_tr, compute_inner_oof=True,
                only_primary_stack=True,
            )
            n_c = len(cal_local)
            for mname in ["Bio_CLR_LogReg", "Combined_Stack_CLR_Meta"]:
                p_cal = preds[mname][:n_c]
                p_te = preds[mname][n_c:]
                for alpha in [0.05, 0.10]:
                    rc = mondrian_conformal_exact(y_strict[cal_local], p_cal, y_strict[test_idx], p_te, alpha=alpha)
                    if rc:
                        rc["n_test_raw_prods"] = int(meta_strict.iloc[test_idx].loc[y_strict[test_idx] == 1, "prod_key"].nunique())
                        rc["n_test_past_prods"] = int(meta_strict.iloc[test_idx].loc[y_strict[test_idx] == 0, "prod_key"].nunique())
                        per_model_alpha.setdefault((mname, alpha), []).append(rc)

        for (mname, alpha), rlist in per_model_alpha.items():
            agg = {"split": split_name, "model": mname, "alpha": alpha, "nominal_cov": 1.0 - alpha, "n_seeds": len(rlist)}
            num_keys = [
                "n_cal_raw", "n_cal_past", "n_test", "n_test_raw", "n_test_past",
                "n_test_raw_prods", "n_test_past_prods", "cov_overall", "cov_raw",
                "cov_past", "mean_set_size", "abstain_rate", "singleton_rate",
                "empty_rate", "singleton_acc", "q1", "q0",
            ]
            for k in num_keys:
                vals = [r[k] for r in rlist if r[k] is not None and not np.isnan(r[k])]
                agg[k] = float(np.mean(vals)) if vals else np.nan
            agg["is_trivial_abstain"] = bool(agg["abstain_rate"] >= 0.95)
            conf_rows.append(agg)

    eval_split_across_seeds("Exchangeable_InUNINA_5Seed", unina_mask, None, inner_mode_tr="prod", in_dist_threeway=True)
    eval_split_across_seeds("LabShift_UNINA_to_NonUNINA_All", unina_mask, ~unina_mask, inner_mode_tr="lab", cal_frac=0.35)
    eval_split_across_seeds("LabShift_UNINA_to_NonUNINA_Mixed", unina_mask, non_unina_mixed_mask, inner_mode_tr="lab", cal_frac=0.35)
    eval_split_across_seeds("LabShift_NonUNINA_to_UNINA_All", ~unina_mask, unina_mask, inner_mode_tr="lab", cal_frac=0.35)
    eval_split_across_seeds("LabShift_NonUNINA_to_UNINA_Mixed", ~unina_mask, unina_mixed_mask, inner_mode_tr="lab", cal_frac=0.35)
    for tech in ["Uncooked", "Semicooked", "Cooked_curd", "Pasta_filata"]:
        tm = (meta_strict["technology_of_production"] == tech).to_numpy()
        eval_split_across_seeds(f"TechShift_{tech}", ~tm, tm, inner_mode_tr="lab", cal_frac=0.30)

    conf_df = pd.DataFrame(conf_rows)
    conf_df.to_csv(out_dir / "phase1_conformal_v3.csv", index=False)

    # Facoltative Out-of-Study / Leave-Lab-Out Probe (alpha = 0.10, fixed calibration per lab holdout)
    fac_records = []
    if len(meta_fac) > 0:
        fac_df = meta_fac.copy()
        fac_df["lab_group"] = _lab_of(fac_df["dataset_name"])
        # Ensure DecadtH_2024 is tagged explicitly as Unseen_Study_PDO (its lab_group is DecadtH_2024, absent from strict)
        for lg, f_grp in fac_df.groupby("lab_group"):
            tr_pool_mask = (meta_strict["lab_group"] != lg).to_numpy()
            pool_df = meta_strict[tr_pool_mask].copy()
            tr_idx, cal_idx = stratified_product_split(pool_df, y_strict[tr_pool_mask], cal_frac=0.25, seed=42)
            eval_cat_df = pd.concat([meta_strict.iloc[cal_idx], f_grp], ignore_index=True)
            X_cat = np.vstack([X_strict[cal_idx], X_fac[f_grp.index.to_numpy()]])
            preds = fit_predict_fold(
                meta_strict.iloc[tr_idx], X_strict[tr_idx], y_strict[tr_idx],
                eval_cat_df, X_cat, starter_idx, inner_mode="lab", compute_inner_oof=True,
                only_primary_stack=True,
            )
            n_c = len(cal_idx)
            p_cal_clr = preds["Bio_CLR_LogReg"][:n_c]
            p_te_clr = preds["Bio_CLR_LogReg"][n_c:]
            s1 = 1.0 - p_cal_clr[y_strict[cal_idx] == 1]
            s0 = p_cal_clr[y_strict[cal_idx] == 0]
            q1 = float(np.quantile(s1, math.ceil((len(s1) + 1) * 0.90) / len(s1), method="higher")) if math.ceil((len(s1) + 1) * 0.90) <= len(s1) else np.inf
            q0 = float(np.quantile(s0, math.ceil((len(s0) + 1) * 0.90) / len(s0), method="higher")) if math.ceil((len(s0) + 1) * 0.90) <= len(s0) else np.inf
            in_r = (1.0 - p_te_clr) <= q1
            in_p = p_te_clr <= q0
            dec = np.where(in_r & in_p, "ABSTAIN", np.where(in_r, "CERTIFY_RAW", np.where(in_p, "CERTIFY_PAST", "EMPTY_OOD")))
            prov = "Unseen_Study_PDO" if lg == "DecadtH_2024" else "LeaveLabOut_PDO"
            for loc_i, orig_i in enumerate(f_grp.index.to_numpy()):
                r = f_grp.loc[orig_i]
                fac_records.append({
                    "dataset_name": r["dataset_name"],
                    "lab_group": lg,
                    "sample_id": r["sample_id"],
                    "commercial_name": r["commercial_name"],
                    "technology_of_production": r["technology_of_production"],
                    "starter_culture": r["starter_culture"],
                    "milk_processing": r.get("milk_processing", ""),
                    "provenance": prov,
                    "p_raw_Bio_CLR_LogReg": float(p_te_clr[loc_i]),
                    "p_raw_Combined_Stack_CLR_Meta": float(preds["Combined_Stack_CLR_Meta"][n_c + loc_i]),
                    "conformal_decision_90_CLR": str(dec[loc_i]),
                    "q1_cal": q1,
                    "q0_cal": q0,
                })
        pd.DataFrame(fac_records).to_csv(out_dir / "phase1_facoltative_v3.csv", index=False)
    return conf_df


def compute_biomarkers_guilds_and_cooccurrence(meta_strict, X_strict, y_strict, all_sgbs, starter_idx, lgo_infos, out_dir: Path):
    # Full fit only for pooled prev + reference full coef, paired cleanly with per-fold LGO coef mean/std & exact linear SHAP
    clr_full = FoldCLRTransform(min_prev=5)
    Zc_full = clr_full.fit_transform(X_strict)
    kept_mask = clr_full.keep_
    kept_sgbs = [s for s, k in zip(all_sgbs, kept_mask) if k]
    clf_full = LogisticRegression(C=0.05, class_weight="balanced", max_iter=2000, random_state=42).fit(Zc_full, y_strict)
    coef_full = clf_full.coef_[0]
    exact_lin_shap = np.abs((Zc_full - Zc_full.mean(axis=0, keepdims=True)) * coef_full).mean(axis=0)

    # Map LGO fold coefficients by SGB name
    sgb_to_lgo_coefs = {s: [] for s in kept_sgbs}
    for f_info in lgo_infos:
        f_keep = f_info["clr_keep"]
        f_coefs = f_info["clr_coef_full"]
        f_sgbs = [s for s, k in zip(all_sgbs, f_keep) if k]
        for s, c in zip(f_sgbs, f_coefs):
            if s in sgb_to_lgo_coefs:
                sgb_to_lgo_coefs[s].append(float(c))

    lgo_mean, lgo_std, lgo_consist = [], [], []
    for s in kept_sgbs:
        arr = np.asarray(sgb_to_lgo_coefs[s], dtype=float)
        if len(arr) == 0:
            lgo_mean.append(np.nan)
            lgo_std.append(np.nan)
            lgo_consist.append(0.0)
        else:
            m = float(arr.mean())
            lgo_mean.append(m)
            lgo_std.append(float(arr.std()))
            sgn = 1.0 if m >= 0 else -1.0
            lgo_consist.append(float((np.sign(arr) == sgn).mean()))

    # Product-level prevalence strictly inside each of the 6 mixed studies
    kept_idx = np.where(kept_mask)[0]
    X_kept = X_strict[:, kept_idx]
    prod_meta = meta_strict[["dataset_name", "prod_key", "pasteurization"]].copy()
    prod_meta["y_raw"] = y_strict

    study_raw_prevs = []
    study_past_prevs = []
    for ds in MIXED_STUDIES:
        m = (prod_meta["dataset_name"] == ds).to_numpy()
        df_s = prod_meta[m]
        Xs = X_kept[m] > 0
        raw_p = df_s.loc[df_s["y_raw"] == 1, "prod_key"].unique()
        past_p = df_s.loc[df_s["y_raw"] == 0, "prod_key"].unique()
        # v4: a key that holds both labels counts once per label, detection only over rows of that label
        keys_s = df_s["prod_key"].to_numpy()
        lab_s = df_s["y_raw"].to_numpy()
        r_vecs = [Xs[(keys_s == p) & (lab_s == 1)].any(axis=0) for p in raw_p]
        p_vecs = [Xs[(keys_s == p) & (lab_s == 0)].any(axis=0) for p in past_p]
        study_raw_prevs.append(np.mean(r_vecs, axis=0) if r_vecs else np.zeros(len(kept_sgbs)))
        study_past_prevs.append(np.mean(p_vecs, axis=0) if p_vecs else np.zeros(len(kept_sgbs)))

    study_raw_mat = np.vstack(study_raw_prevs)    # (6, K)
    study_past_mat = np.vstack(study_past_prevs)  # (6, K)
    mixed_mean_raw = study_raw_mat.mean(axis=0)
    mixed_mean_past = study_past_mat.mean(axis=0)
    mixed_diff = mixed_mean_raw - mixed_mean_past
    n_mix_raw_gt = (study_raw_mat > study_past_mat + 1e-9).sum(axis=0)
    n_mix_past_gt = (study_past_mat > study_raw_mat + 1e-9).sum(axis=0)

    starter_set = {all_sgbs[i] for i in starter_idx}
    top_df = pd.DataFrame({
        "sgb": kept_sgbs,
        "species": [s.split("|s__")[-1].split("|t__")[0] if "|s__" in s else s for s in kept_sgbs],
        "guild": [assign_dairy_guild(s) for s in kept_sgbs],
        "is_starter_masked_ctrl": [s in starter_set for s in kept_sgbs],
        "is_kit_contaminant_risk": [any(k in s for k in KIT_CONTAMINANT_GENERA) for s in kept_sgbs],
        "lgo_coef_mean": lgo_mean,
        "lgo_coef_std": lgo_std,
        "lgo_sign_consistency": lgo_consist,
        "full_clr_coef": coef_full,
        "exact_linear_shap": exact_lin_shap,
        "mixed_6study_mean_prod_prev_raw": mixed_mean_raw,
        "mixed_6study_mean_prod_prev_past": mixed_mean_past,
        "mixed_6study_prod_prev_diff": mixed_diff,
        "mixed_studies_raw_gt_past": n_mix_raw_gt,
        "mixed_studies_past_gt_raw": n_mix_past_gt,
        "pooled_sample_prev_raw": (X_kept[y_strict == 1] > 0).mean(axis=0),
        "pooled_sample_prev_past": (X_kept[y_strict == 0] > 0).mean(axis=0),
        "prev_QuigleyL_2016": (X_kept[(meta_strict["dataset_name"] == "QuigleyL_2016").to_numpy()] > 0).mean(axis=0),
    })

    if HAS_LGBM and HAS_SHAP:
        lgb_full = lgb.LGBMClassifier(
            n_estimators=200, max_depth=5, num_leaves=20, learning_rate=0.05,
            class_weight="balanced", random_state=42, n_jobs=-1, verbose=-1
        ).fit(Zc_full, y_strict)
        sv = shap.TreeExplainer(lgb_full).shap_values(Zc_full)
        if isinstance(sv, list):
            sv = sv[1]
        elif getattr(sv, "ndim", 2) == 3:
            sv = sv[:, :, 1]
        top_df["lgbm_mean_abs_shap"] = np.abs(sv).mean(axis=0)

    top_df = top_df.sort_values("exact_linear_shap", ascending=False)
    top_df.to_csv(out_dir / "phase1_top_sgbs_v3.csv", index=False)

    guild_df = top_df.groupby("guild").agg(
        n_sgbs=("sgb", "count"),
        sum_exact_linear_shap=("exact_linear_shap", "sum"),
        sum_abs_lgo_coef=("lgo_coef_mean", lambda x: float(np.abs(x).sum())),
        mean_mixed_prod_prev_raw=("mixed_6study_mean_prod_prev_raw", "mean"),
        mean_mixed_prod_prev_past=("mixed_6study_mean_prod_prev_past", "mean"),
        n_kit_risk_sgbs=("is_kit_contaminant_risk", "sum"),
    ).reset_index().sort_values("sum_exact_linear_shap", ascending=False)
    guild_df.to_csv(out_dir / "phase1_guild_summary_v3.csv", index=False)

    # Ecological co-occurrence (sample-level AND product-level, full cohort AND within-mixed-studies)
    species_targets = {
        "L_rhamnosus": "s__Lacticaseibacillus_rhamnosus",
        "E_coli": "s__Escherichia_coli",
        "S_aureus": "s__Staphylococcus_aureus",
    }
    pres = {}
    for lbl, sp in species_targets.items():
        cols = [i for i, s in enumerate(all_sgbs) if sp in s]
        pres[lbl] = (X_strict[:, cols].sum(axis=1) > 0).astype(int) if cols else np.zeros(len(y_strict), dtype=int)

    df_eco = meta_strict[["dataset_name", "prod_key", "pasteurization", "starter_culture", "technology_of_production"]].copy()
    for lbl, arr in pres.items():
        df_eco[lbl] = arr

    eco_rows = []
    for scope_name, df_scope in [
        ("FullCohort_Sample", df_eco),
        # v4: product unit = (study, product key, label)
        ("FullCohort_Product", df_eco.groupby(["dataset_name", "prod_key", "pasteurization"], as_index=False).agg({
            "starter_culture": "first", "technology_of_production": "first",
            "L_rhamnosus": "max", "E_coli": "max", "S_aureus": "max",
        })),
        ("Mixed6Studies_Product", df_eco[df_eco["dataset_name"].isin(MIXED_STUDIES)].groupby(
            ["dataset_name", "prod_key", "pasteurization"], as_index=False).agg({
            "starter_culture": "first", "technology_of_production": "first",
            "L_rhamnosus": "max", "E_coli": "max", "S_aureus": "max",
        })),
    ]:
        for past_lbl, sub in df_scope.groupby("pasteurization"):
            lr = sub["L_rhamnosus"].to_numpy().astype(bool)
            ec = sub["E_coli"].to_numpy().astype(bool)
            sa = sub["S_aureus"].to_numpy().astype(bool)
            t_ec = np.array([[(lr & ec).sum(), (lr & ~ec).sum()], [(~lr & ec).sum(), (~lr & ~ec).sum()]])
            t_sa = np.array([[(lr & sa).sum(), (lr & ~sa).sum()], [(~lr & sa).sum(), (~lr & ~sa).sum()]])
            or_ec, p_ec = stats.fisher_exact(t_ec, alternative="two-sided")
            or_sa, p_sa = stats.fisher_exact(t_sa, alternative="two-sided")
            eco_rows.append({
                "scope": scope_name,
                "stratum_value": str(past_lbl),
                "n": int(len(sub)),
                "prev_L_rhamnosus": float(lr.mean()),
                "prev_E_coli": float(ec.mean()),
                "prev_S_aureus": float(sa.mean()),
                "fisher_Lrham_vs_Ecoli_or": float(or_ec),
                "fisher_Lrham_vs_Ecoli_p": float(p_ec),
                "fisher_Lrham_vs_Saureus_or": float(or_sa),
                "fisher_Lrham_vs_Saureus_p": float(p_sa),
            })
    pd.DataFrame(eco_rows).to_csv(out_dir / "phase1_ecological_cooccurrence_v3.csv", index=False)
    return top_df, guild_df


def build_perm_outer_cache(meta_df, X_mat):
    """Precompute label-independent outer CLR and Metadata matrices across all LGO folds."""
    groups = sorted(meta_df["lab_group"].unique())
    cache = []
    for g in groups:
        te = np.where(meta_df["lab_group"].to_numpy() == g)[0]
        tr = np.where(meta_df["lab_group"].to_numpy() != g)[0]
        df_tr, df_te = meta_df.iloc[tr], meta_df.iloc[te]
        M_tr, M_te, _ = make_meta_features(df_tr, df_te)
        clr_tf = FoldCLRTransform(min_prev=2)
        Zc_tr = clr_tf.fit_transform(X_mat[tr])
        Zc_te = clr_tf.transform(X_mat[te])
        cache.append((g, tr, te, M_tr, M_te, Zc_tr, Zc_te))
    return cache


def _run_one_perm_seed(seed, meta_df, X_mat, y_orig, outer_cache):
    y_perm = _permute_labels_v3(seed, meta_df, y_orig)
    return fixed_pipeline_eval(seed, meta_df, X_mat, y_perm, outer_cache)


def _permute_labels_v3(seed, meta_df, y_orig):
    rng = np.random.default_rng(1000 + seed)
    y_perm = y_orig.copy()
    ds_arr = meta_df["dataset_name"].to_numpy()
    pk_arr = meta_df["prod_key"].to_numpy()
    for ds in np.unique(ds_arr):
        ix = np.where(ds_arr == ds)[0]
        # Permute at product-cluster level within study (or (prod_key, y) if any product spans both labels)
        clusters = []
        c_labels = []
        seen = {}
        for i in ix:
            key = (pk_arr[i], int(y_orig[i]))
            if key not in seen:
                seen[key] = len(clusters)
                clusters.append([])
                c_labels.append(int(y_orig[i]))
            clusters[seen[key]].append(i)
        perm_labels = rng.permutation(np.asarray(c_labels, dtype=int))
        for c_idxs, lbl in zip(clusters, perm_labels):
            y_perm[c_idxs] = lbl
    return y_perm


def fixed_pipeline_eval(seed, meta_df, X_mat, y_perm, outer_cache):
    """Fixed-C LGO pipeline of the permutation null. With the true labels it gives the
    matched observed values (v4 item 1)."""
    N = len(y_perm)
    oof_meta_all = np.full(N, np.nan)
    oof_clr_all = np.full(N, np.nan)
    oof_comb_all = np.full(N, np.nan)

    for _, tr, te, M_tr, M_te, Zc_tr, Zc_te in outer_cache:
        y_tr = y_perm[tr]
        if len(np.unique(y_tr)) < 2:
            continue
        p_m = LogisticRegression(C=1.0, class_weight="balanced", max_iter=500, random_state=42).fit(M_tr, y_tr).predict_proba(M_te)[:, 1]
        p_c = LogisticRegression(C=0.05, class_weight="balanced", max_iter=500, random_state=42).fit(Zc_tr, y_tr).predict_proba(Zc_te)[:, 1]
        oof_meta_all[te] = p_m
        oof_clr_all[te] = p_c

        df_tr = meta_df.iloc[tr]
        groups_tr, _ = choose_inner_groups(df_tr, y_tr, inner_mode="lab")
        min_cls = int(min((y_tr == 0).sum(), (y_tr == 1).sum()))
        n_sp = min(5, len(np.unique(groups_tr)), min_cls)
        if n_sp >= 2:
            sgkf = StratifiedGroupKFold(n_splits=n_sp)
            in_m = np.full(len(y_tr), np.nan)
            in_c = np.full(len(y_tr), np.nan)
            for itr, iva in sgkf.split(X_mat[tr], y_tr, groups_tr):
                if len(np.unique(y_tr[itr])) < 2:
                    continue
                m_i, m_v, _ = make_meta_features(df_tr.iloc[itr], df_tr.iloc[iva])
                in_m[iva] = LogisticRegression(C=1.0, class_weight="balanced", max_iter=400, random_state=42).fit(m_i, y_tr[itr]).predict_proba(m_v)[:, 1]
                tf_c = FoldCLRTransform(min_prev=2)
                zc_i = tf_c.fit_transform(X_mat[tr][itr])
                zc_v = tf_c.transform(X_mat[tr][iva])
                in_c[iva] = LogisticRegression(C=0.05, class_weight="balanced", max_iter=400, random_state=42).fit(zc_i, y_tr[itr]).predict_proba(zc_v)[:, 1]
            v = (~np.isnan(in_m)) & (~np.isnan(in_c))
            if v.sum() >= 10 and len(np.unique(y_tr[v])) == 2:
                S_tr = np.column_stack([clip_logit(in_m[v]), clip_logit(in_c[v])])
                S_te = np.column_stack([clip_logit(p_m), clip_logit(p_c)])
                st_clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=400, random_state=42).fit(S_tr, y_tr[v])
                oof_comb_all[te] = st_clf.predict_proba(S_te)[:, 1]
            else:
                oof_comb_all[te] = expit(0.5 * clip_logit(p_m) + 0.5 * clip_logit(p_c))
        else:
            oof_comb_all[te] = expit(0.5 * clip_logit(p_m) + 0.5 * clip_logit(p_c))

    studies = meta_df["dataset_name"].to_numpy()
    res = {"perm_seed": int(seed)}
    for m, arr in [
        ("Bio_CLR_LogReg", oof_clr_all),
        ("Gauge_Metadata", oof_meta_all),
        ("Combined_Stack_CLR_Meta", oof_comb_all),
    ]:
        v = ~np.isnan(arr)
        res[f"{m}_pooled_auroc"] = fast_auroc(y_perm[v], arr[v])
        ws, ws_unw, _, _ = stratified_within_study_auroc(y_perm[v], arr[v], studies[v])
        res[f"{m}_within_study_auroc"] = ws
        res[f"{m}_within_study_auroc_unweighted"] = ws_unw
    return res


def cohort_sgb_db_diagnostics(meta_strict, X_strict, meta_fac, all_sgbs, data_dir: Path, out_dir: Path):
    """7c (logging only): SGBs non-zero in >= 1 strict sample; MetaRefSGB version per study."""
    n_nonzero = int((X_strict > 0).any(axis=0).sum())
    ds_tbl = pd.read_csv(data_dir / "cFMD_datasets.tsv", sep="\t", low_memory=False)
    ver_col = "MetaRefSGB version"
    vmap = {}
    if ver_col in ds_tbl.columns:
        vmap = {str(k): (str(v) if pd.notna(v) else "NOT_LISTED") for k, v in zip(ds_tbl["Dataset"], ds_tbl[ver_col])}
    rows = []
    for s in sorted(set(meta_strict["dataset_name"]) | set(meta_fac["dataset_name"])):
        ms = meta_strict["dataset_name"] == s
        rows.append({
            "dataset_name": s,
            "metarefsgb_version": vmap.get(s, "NOT_LISTED"),
            "n_strict_profiles": int(ms.sum()),
            "n_strict_raw": int((meta_strict.loc[ms, "pasteurization"] == "No").sum()),
            "n_strict_past": int((meta_strict.loc[ms, "pasteurization"] == "Yes").sum()),
            "n_facoltative_profiles": int((meta_fac["dataset_name"] == s).sum()),
        })
    df = pd.DataFrame(rows)
    df["n_sgbs_union_all_profiles"] = int(len(all_sgbs))
    df["n_sgbs_nonzero_strict"] = n_nonzero
    df.to_csv(out_dir / "diag_cohort_sgb_db_v4.csv", index=False)
    by_ver = df[df["n_strict_profiles"] > 0].groupby("metarefsgb_version").agg(
        n_studies=("dataset_name", "count"), n_strict_profiles=("n_strict_profiles", "sum")).reset_index()
    return n_nonzero, df, by_ver


def main():
    t0 = time.time()
    # Unit test fast_auroc == sklearn.roc_auc_score
    rng_t = np.random.default_rng(0)
    yt = np.array([0, 0, 1, 1, 0, 1, 0, 1, 1, 0])
    st = rng_t.random(10)
    st[1] = st[0]
    assert abs(fast_auroc(yt, st) - roc_auc_score(yt, st)) < 1e-12

    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default="/content/data")
    ap.add_argument("--overrides-csv", type=str, default="")
    ap.add_argument("--out-dir", type=str, default="/content/results_v5")
    ap.add_argument("--exclude-studies", type=str, default="",
                    help="optional comma list of dataset_name values dropped after loading; default none")
    ap.add_argument("--n-perm", type=int, default=200)
    ap.add_argument("--n-boot", type=int, default=10000)
    ap.add_argument("--resume-from-oof", action="store_true")
    args = ap.parse_args()

    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    oof_dir = out_dir / "oof"
    out_dir.mkdir(parents=True, exist_ok=True)
    oof_dir.mkdir(parents=True, exist_ok=True)

    zip_path = data_dir / "cFMD_v1.3.2.zip"
    ov_path = Path(args.overrides_csv) if args.overrides_csv else (data_dir / "v5_label_overrides.csv")
    meta_strict, X_strict, y_strict, unmatched_strict, meta_fac, X_fac, unmatched_fac, all_sgbs, exclusion_log = load_cfmd_cohort(
        zip_path, data_dir=data_dir, overrides_csv=(ov_path if ov_path.exists() else None)
    )

    excl = [s.strip() for s in args.exclude_studies.split(",") if s.strip()]
    if excl:
        missing = [s for s in excl if s not in set(meta_strict["dataset_name"])]
        if missing:
            raise SystemExit(f"--exclude-studies names not in strict cohort: {missing}")
        keep = ~meta_strict["dataset_name"].isin(excl).to_numpy()
        exclusion_log["excluded_studies_arg"] = excl
        exclusion_log["n_excluded_by_arg"] = int((~keep).sum())
        meta_strict = meta_strict[keep].reset_index(drop=True)
        X_strict = X_strict[keep]
        y_strict = y_strict[keep]

    global MIXED_STUDIES
    mix_counts = []
    for ds_c, g_c in meta_strict.groupby("dataset_name"):
        if g_c["pasteurization"].nunique() == 2:
            mix_counts.append((len(g_c), str(ds_c)))
    mix_counts.sort(reverse=True)
    MIXED_STUDIES = [ds_c for _, ds_c in mix_counts]
    MIXED_LABS = sorted(meta_strict.loc[meta_strict["dataset_name"].isin(MIXED_STUDIES), "lab_group"].unique().tolist())

    def _can_run_tier1a(ds_name):
        m_s = (meta_strict["dataset_name"] == ds_name).to_numpy()
        y_s = y_strict[m_s]
        df_s = meta_strict[m_s]
        n_pk_r = int(df_s.loc[y_s == 1, "prod_key"].nunique())
        n_pk_p = int(df_s.loc[y_s == 0, "prod_key"].nunique())
        return min(5, int(y_s.sum()), int((1 - y_s).sum()), n_pk_r, n_pk_p) >= 2

    n_tier1a_units = sum(1 for ds in MIXED_STUDIES if _can_run_tier1a(ds))
    # Tier1A per eligible study + AllMixed + 2 Tier1B + 4 Tier2A + LGO + LOSO + NoThermFac + Tier3 + RE/Holm
    # + perm + conformal + biomarkers + cohort_sgb_db
    expected_units = n_tier1a_units + 1 + 2 + 4 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1
    print(f"CONFIG v4 out={out_dir} n_perm={args.n_perm} n_boot={args.n_boot} "
          f"exclude={','.join(excl) if excl else 'none'} expected_units={expected_units}", flush=True)

    units_done = []
    fb_state = {"mark": 0}

    def unit_done(name, extra=""):
        seg = STACK_LEARNED_LOG[fb_state["mark"]:]
        fb_state["mark"] = len(STACK_LEARNED_LOG)
        units_done.append(name)
        n_no = sum(1 for a, _ in seg if not a)
        n_nan = sum(1 for _, b in seg if not b)
        print(f"UNIT_DONE {name} {extra} folds={len(seg)} no_learned_stacker={n_no} stack_left_nan={n_nan}", flush=True)

    def oof_brief(oof, df_ref, y_ref):
        parts = [f"n={len(y_ref)}"]
        st_ref = df_ref["dataset_name"].to_numpy()
        for key, lab in [("Gauge_Metadata", "recipe"), ("Bio_CLR_LogReg", "clr"), ("Combined_Stack_CLR_Meta", "stack")]:
            if key not in oof:
                continue
            p = np.asarray(oof[key], dtype=float)
            v = ~np.isnan(p)
            pool = fast_auroc(y_ref[v], p[v]) if v.any() else np.nan
            ws = stratified_within_study_auroc(y_ref[v], p[v], st_ref[v])[0] if v.any() else np.nan
            parts.append(f"{lab}_pool={pool:.4f} {lab}_ws={ws:.4f}")
        return " ".join(parts)
    print(f"[Phase1 v4] Strict N={len(meta_strict)} (Raw={y_strict.sum()}, Past={(1-y_strict).sum()}), "
          f"products={meta_strict['prod_key'].nunique()}, studies={meta_strict['dataset_name'].nunique()}, "
          f"labs={meta_strict['lab_group'].nunique()}, SGBs={len(all_sgbs)}")
    print(f"[Phase1 v4] Unmatched strict ({len(unmatched_strict)}): {unmatched_strict}")
    print(f"[Phase1 v4] Facoltative matched N={len(meta_fac)} | Unmatched fac ({len(unmatched_fac)}): {unmatched_fac}")

    audit_df = export_study_audit_sheet(meta_strict, data_dir, out_dir)
    starter_idx = [i for i, s in enumerate(all_sgbs) if any(sp in s for sp in STARTER_SPECIES)]
    print(f"[Phase1 v4] Exclusions: {exclusion_log} | Exported {len(audit_df)}-study audit sheet. Starter masked SGBs: {len(starter_idx)}")

    summary_rows = []
    delta_rows = []

    def save_oof(tier_name, df_ref, y_ref, oof_dict):
        df_o = df_ref[["dataset_name", "sample_id", "prod_key", "lab_group", "pasteurization", "thermisation",
                       "technology_of_production", "starter_culture", "tech_is_missing", "starter_is_missing"]].copy()
        df_o["y_raw"] = y_ref
        for m, arr in oof_dict.items():
            df_o[m] = arr
        df_o.to_csv(oof_dir / f"oof_{tier_name}.csv", index=False)

    def record_eval(tier_name, mask, oof_dict, df_ref, y_ref, is_primary=False, delta_metric="pooled", seed_boot=42):
        idx = np.where(mask)[0]
        if len(idx) == 0 or len(np.unique(y_ref[idx])) < 2:
            return
        df_sub = df_ref.iloc[idx].reset_index(drop=True)
        y_sub = y_ref[idx]
        for model_name, probs in oof_dict.items():
            p_sub = probs[idx]
            v = ~np.isnan(p_sub)
            if v.sum() == 0 or len(np.unique(y_sub[v])) < 2:
                continue
            m = compute_metrics(y_sub[v], p_sub[v], df_sub.iloc[v])
            m["tier"] = tier_name
            m["model"] = model_name
            summary_rows.append(m)

        if "Gauge_Metadata" in oof_dict:
            p_meta_all = oof_dict["Gauge_Metadata"][idx]
            for cname in [
                "Combined_Stack_CLR_Meta",
                "Combined_StackMixedOnly_CLR_Meta",
                "Combined_Stack_PA_Meta",
                "Combined_EqualLogit_CLR_Meta",
                "Combined_CLR_Concat_Meta",
            ]:
                if cname not in oof_dict:
                    continue
                p_comb_all = oof_dict[cname][idx]
                v = (~np.isnan(p_comb_all)) & (~np.isnan(p_meta_all))
                if v.sum() > 10 and len(np.unique(y_sub[v])) == 2:
                    nb = args.n_boot if cname == "Combined_Stack_CLR_Meta" else min(2000, args.n_boot)
                    d = stratified_product_bootstrap_delta(
                        y_sub[v], p_comb_all[v], p_meta_all[v],
                        df_sub.iloc[v]["prod_key"].to_numpy(),
                        studies=df_sub.iloc[v]["dataset_name"].to_numpy(),
                        metric=delta_metric, n_boot=nb, seed=seed_boot,
                    )
                    d["tier"] = tier_name
                    d["combined_model"] = cname
                    d["delta_metric"] = delta_metric
                    d["is_primary_confirmatory"] = bool(is_primary and cname == "Combined_Stack_CLR_Meta")
                    d["n"] = int(v.sum())
                    d["n_products"] = int(df_sub.iloc[v]["prod_key"].nunique())
                    delta_rows.append(d)

    def load_oof(tier_name, df_ref):
        oof_p = oof_dir / f"oof_{tier_name}.csv"
        df_o = pd.read_csv(oof_p)
        assert len(df_o) == len(df_ref), f"Row mismatch in {oof_p}: {len(df_o)} vs {len(df_ref)}"
        meta_cols = {
            "dataset_name", "sample_id", "prod_key", "lab_group", "pasteurization", "thermisation",
            "technology_of_production", "starter_culture", "tech_is_missing", "starter_is_missing", "y_raw"
        }
        return {c: df_o[c].to_numpy(dtype=np.float64) for c in df_o.columns if c not in meta_cols}

    # --- TIER 1A: Powered mixed studies & All6Mixed ---
    print("[Phase1 v4] Running Tier 1A...", flush=True)
    tier1a_per_study_oof = {}
    for ds in MIXED_STUDIES:
        if not _can_run_tier1a(ds):
            continue
        mask = (meta_strict["dataset_name"] == ds).to_numpy()
        df_s = meta_strict[mask].reset_index(drop=True)
        X_s = X_strict[mask]
        y_s = y_strict[mask]
        n_pk_min = min(int(df_s.loc[y_s == 1, "prod_key"].nunique()), int(df_s.loc[y_s == 0, "prod_key"].nunique()))
        n_sp = min(5, int(y_s.sum()), int((1 - y_s).sum()), n_pk_min)
        if args.resume_from_oof and (oof_dir / f"oof_Tier1A_Mixed_{ds}.csv").exists():
            oof_s = load_oof(f"Tier1A_Mixed_{ds}", df_s)
        else:
            oof_s = run_cv_experiment(df_s, X_s, y_s, starter_idx, inner_mode="prod", n_splits=n_sp)
            save_oof(f"Tier1A_Mixed_{ds}", df_s, y_s, oof_s)
        tier1a_per_study_oof[ds] = (df_s, y_s, oof_s)
        is_pow = ds in POWERED_MIXED_STUDIES
        record_eval(f"Tier1A_Mixed_{ds}", np.ones(len(df_s), dtype=bool), oof_s, df_s, y_s, is_primary=is_pow, delta_metric="pooled")
        unit_done(f"Tier1A_Mixed_{ds}", oof_brief(oof_s, df_s, y_s))

    mask_mix = meta_strict["dataset_name"].isin(MIXED_STUDIES).to_numpy()
    df_mix = meta_strict[mask_mix].reset_index(drop=True)
    if args.resume_from_oof and (oof_dir / "oof_Tier1A_All6Mixed_Pooled5Fold.csv").exists():
        oof_mix = load_oof("Tier1A_All6Mixed_Pooled5Fold", df_mix)
    else:
        oof_mix = run_cv_experiment(df_mix, X_strict[mask_mix], y_strict[mask_mix], starter_idx, inner_mode="prod", n_splits=5)
        save_oof("Tier1A_All6Mixed_Pooled5Fold", df_mix, y_strict[mask_mix], oof_mix)
    record_eval("Tier1A_All6Mixed_Pooled5Fold", np.ones(len(df_mix), dtype=bool), oof_mix, df_mix, y_strict[mask_mix], is_primary=False, delta_metric="pooled")
    record_eval("Tier1A_All6Mixed_WithinStudy5Fold", np.ones(len(df_mix), dtype=bool), oof_mix, df_mix, y_strict[mask_mix], is_primary=False, delta_metric="within_study")
    unit_done("Tier1A_All6Mixed_Pooled5Fold", oof_brief(oof_mix, df_mix, y_strict[mask_mix]))

    # --- TIER 1B: Bidirectional Cross-Lab Transfer ---
    print("[Phase1 v4] Running Tier 1B...", flush=True)
    unina_mask = (meta_strict["lab_group"] == "UNINA").to_numpy()
    non_unina_mixed_mask = ((meta_strict["lab_group"] != "UNINA") & meta_strict["dataset_name"].isin(MIXED_STUDIES)).to_numpy()
    unina_mixed_mask = ((meta_strict["lab_group"] == "UNINA") & meta_strict["dataset_name"].isin(MIXED_STUDIES)).to_numpy()

    df_nu_mix = meta_strict[non_unina_mixed_mask].reset_index(drop=True)
    if args.resume_from_oof and (oof_dir / "oof_Tier1B_UNINA_to_NonUNINA_Mixed.csv").exists():
        p_u2n = load_oof("Tier1B_UNINA_to_NonUNINA_Mixed", df_nu_mix)
    else:
        p_u2n = fit_predict_fold(
            meta_strict[unina_mask], X_strict[unina_mask], y_strict[unina_mask],
            meta_strict[non_unina_mixed_mask], X_strict[non_unina_mixed_mask],
            starter_idx, inner_mode="lab", compute_inner_oof=True,
        )
        save_oof("Tier1B_UNINA_to_NonUNINA_Mixed", df_nu_mix, y_strict[non_unina_mixed_mask], p_u2n)
    record_eval("Tier1B_UNINA_to_NonUNINA_WithinStudy", np.ones(non_unina_mixed_mask.sum(), dtype=bool), p_u2n, df_nu_mix, y_strict[non_unina_mixed_mask], is_primary=True, delta_metric="within_study")
    record_eval("Tier1B_UNINA_to_NonUNINA_Pooled", np.ones(non_unina_mixed_mask.sum(), dtype=bool), p_u2n, df_nu_mix, y_strict[non_unina_mixed_mask], is_primary=False, delta_metric="pooled")
    unit_done("Tier1B_UNINA_to_NonUNINA_Mixed", oof_brief(p_u2n, df_nu_mix, y_strict[non_unina_mixed_mask]))

    df_u_mix = meta_strict[unina_mixed_mask].reset_index(drop=True)
    if args.resume_from_oof and (oof_dir / "oof_Tier1B_NonUNINA_to_UNINA_Mixed.csv").exists():
        p_n2u = load_oof("Tier1B_NonUNINA_to_UNINA_Mixed", df_u_mix)
    else:
        p_n2u = fit_predict_fold(
            meta_strict[~unina_mask], X_strict[~unina_mask], y_strict[~unina_mask],
            meta_strict[unina_mixed_mask], X_strict[unina_mixed_mask],
            starter_idx, inner_mode="lab", compute_inner_oof=True,
        )
        save_oof("Tier1B_NonUNINA_to_UNINA_Mixed", df_u_mix, y_strict[unina_mixed_mask], p_n2u)
    record_eval("Tier1B_NonUNINA_to_UNINA_WithinStudy", np.ones(unina_mixed_mask.sum(), dtype=bool), p_n2u, df_u_mix, y_strict[unina_mixed_mask], is_primary=True, delta_metric="within_study")
    record_eval("Tier1B_NonUNINA_to_UNINA_Pooled", np.ones(unina_mixed_mask.sum(), dtype=bool), p_n2u, df_u_mix, y_strict[unina_mixed_mask], is_primary=False, delta_metric="pooled")
    unit_done("Tier1B_NonUNINA_to_UNINA_Mixed", oof_brief(p_n2u, df_u_mix, y_strict[unina_mixed_mask]))

    # --- TIER 2A: Confound-Controlled & Complete-Metadata Sensitivity ---
    print("[Phase1 v4] Running Tier 2A...", flush=True)
    # v4 Fix 4: strict filter Selected + {Uncooked, Semicooked}; v3 let unknown technology and pasta filata through
    stratum_mask = (
        (meta_strict["starter_culture"] == "Selected")
        & (meta_strict["technology_of_production"] != "__MISSING__")
        & (meta_strict["tech_is_missing"] == 0)
        & (meta_strict["technology_of_production"].isin(["Uncooked", "Semicooked"]))
    ).to_numpy()
    df_str = meta_strict[stratum_mask].reset_index(drop=True)
    _ct = pd.crosstab(df_str["technology_of_production"], df_str["pasteurization"])
    print(f"[Phase1 v4] Tier2A SelectedNonCooked subset N={len(df_str)} technology x label (pasteurization):\n{_ct.to_string()}", flush=True)
    if args.resume_from_oof and (oof_dir / "oof_Tier2A_SelectedNonCooked_5Fold.csv").exists():
        oof_str_cv = load_oof("Tier2A_SelectedNonCooked_5Fold", df_str)
    else:
        oof_str_cv = run_cv_experiment(df_str, X_strict[stratum_mask], y_strict[stratum_mask], starter_idx, inner_mode="prod", n_splits=5)
        save_oof("Tier2A_SelectedNonCooked_5Fold", df_str, y_strict[stratum_mask], oof_str_cv)
    record_eval("Tier2A_SelectedNonCooked_5Fold", np.ones(len(df_str), dtype=bool), oof_str_cv, df_str, y_strict[stratum_mask], is_primary=False, delta_metric="within_study")
    unit_done("Tier2A_SelectedNonCooked_5Fold", oof_brief(oof_str_cv, df_str, y_strict[stratum_mask]))

    if args.resume_from_oof and (oof_dir / "oof_Tier2A_SelectedNonCooked_LeaveLabOut.csv").exists():
        oof_str_lab = load_oof("Tier2A_SelectedNonCooked_LeaveLabOut", df_str)
    else:
        oof_str_lab = run_group_leaveout(df_str, X_strict[stratum_mask], y_strict[stratum_mask], starter_idx, "lab_group", inner_mode="lab")
        save_oof("Tier2A_SelectedNonCooked_LeaveLabOut", df_str, y_strict[stratum_mask], oof_str_lab)
    record_eval("Tier2A_SelectedNonCooked_LeaveLabOut", np.ones(len(df_str), dtype=bool), oof_str_lab, df_str, y_strict[stratum_mask], is_primary=False, delta_metric="within_study")
    unit_done("Tier2A_SelectedNonCooked_LeaveLabOut", oof_brief(oof_str_lab, df_str, y_strict[stratum_mask]))

    comp_mask = ((meta_strict["tech_is_missing"] == 0) & (meta_strict["starter_is_missing"] == 0)).to_numpy()
    df_comp = meta_strict[comp_mask].reset_index(drop=True)
    if args.resume_from_oof and (oof_dir / "oof_Tier2A_CompleteMetadata_5Fold.csv").exists():
        oof_comp_cv = load_oof("Tier2A_CompleteMetadata_5Fold", df_comp)
    else:
        oof_comp_cv = run_cv_experiment(df_comp, X_strict[comp_mask], y_strict[comp_mask], starter_idx, inner_mode="prod", n_splits=5)
        save_oof("Tier2A_CompleteMetadata_5Fold", df_comp, y_strict[comp_mask], oof_comp_cv)
    record_eval("Tier2A_CompleteMetadata_5Fold", np.ones(len(df_comp), dtype=bool), oof_comp_cv, df_comp, y_strict[comp_mask], is_primary=False, delta_metric="within_study")
    unit_done("Tier2A_CompleteMetadata_5Fold", oof_brief(oof_comp_cv, df_comp, y_strict[comp_mask]))

    if args.resume_from_oof and (oof_dir / "oof_Tier2A_CompleteMetadata_LeaveLabOut.csv").exists():
        oof_comp_lab = load_oof("Tier2A_CompleteMetadata_LeaveLabOut", df_comp)
    else:
        oof_comp_lab = run_group_leaveout(df_comp, X_strict[comp_mask], y_strict[comp_mask], starter_idx, "lab_group", inner_mode="lab")
        save_oof("Tier2A_CompleteMetadata_LeaveLabOut", df_comp, y_strict[comp_mask], oof_comp_lab)
    record_eval("Tier2A_CompleteMetadata_LeaveLabOut", np.ones(len(df_comp), dtype=bool), oof_comp_lab, df_comp, y_strict[comp_mask], is_primary=False, delta_metric="within_study")
    unit_done("Tier2A_CompleteMetadata_LeaveLabOut", oof_brief(oof_comp_lab, df_comp, y_strict[comp_mask]))

    # --- TIER 2B: Leave-Lab-Group-Out & leave-one-study-out ---
    print(f"[Phase1 v4] Running Tier 2B LGO ({meta_strict['lab_group'].nunique()} groups) & LOSO-{meta_strict['dataset_name'].nunique()}...", flush=True)
    if args.resume_from_oof and (oof_dir / "oof_Tier2B_LGO.csv").exists():
        oof_lgo = load_oof("Tier2B_LGO", meta_strict)
        _, lgo_infos = run_group_leaveout(
            meta_strict, X_strict, y_strict, starter_idx, "lab_group", inner_mode="lab", only_primary_stack=True, collect_fold_coefs=True
        )
    else:
        oof_lgo, lgo_infos = run_group_leaveout(
            meta_strict, X_strict, y_strict, starter_idx, "lab_group", inner_mode="lab", collect_fold_coefs=True
        )
        save_oof("Tier2B_LGO", meta_strict, y_strict, oof_lgo)
    # Primary confirmatory contrast #4: within-study 6-mixed LGO delta!
    record_eval("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", np.ones(len(meta_strict), dtype=bool), oof_lgo, meta_strict, y_strict, is_primary=True, delta_metric="within_study")
    # Exploratory pooled contrast across the full strict cohort
    record_eval("Tier2B_LeaveLabGroupOut_Pooled", np.ones(len(meta_strict), dtype=bool), oof_lgo, meta_strict, y_strict, is_primary=False, delta_metric="pooled")
    # All 6 mixed studies under LGO (no missing CM_UNINA_FFOOD / MASTER_WP4_UNINA_1)
    for ds in MIXED_STUDIES:
        record_eval(f"Tier2B_LeaveLabOut_in_{ds}", (meta_strict["dataset_name"] == ds).to_numpy(), oof_lgo, meta_strict, y_strict, is_primary=False, delta_metric="pooled")
    for lg in MIXED_LABS:
        m_lg = (meta_strict["lab_group"] == lg).to_numpy()
        dm_lg = "within_study" if meta_strict.loc[m_lg, "dataset_name"].nunique() > 1 else "pooled"
        record_eval(f"Tier2B_LeaveLabOut_Lab_{lg}", m_lg, oof_lgo, meta_strict, y_strict, is_primary=False, delta_metric=dm_lg)
    unit_done("Tier2B_LGO", oof_brief(oof_lgo, meta_strict, y_strict))

    if args.resume_from_oof and (oof_dir / "oof_Tier2B_LOSO20.csv").exists():
        oof_loso = load_oof("Tier2B_LOSO20", meta_strict)
    else:
        oof_loso = run_group_leaveout(meta_strict, X_strict, y_strict, starter_idx, "dataset_name", inner_mode="lab")
        save_oof("Tier2B_LOSO20", meta_strict, y_strict, oof_loso)
    record_eval("Tier2B_LOSO20_WithinStudy6Mixed", np.ones(len(meta_strict), dtype=bool), oof_loso, meta_strict, y_strict, is_primary=False, delta_metric="within_study")
    record_eval("Tier2B_LOSO20_Pooled", np.ones(len(meta_strict), dtype=bool), oof_loso, meta_strict, y_strict, is_primary=False, delta_metric="pooled")
    # Evaluate ONLY UNINA mixed studies in LOSO (since WolfeBE & WalshAM are identical to LGO -> zero duplicate rows!)
    for ds in ["UNINA_SM_2025", "DeFilippisF_xxxx", "MASTER_WP4_UNINA_1", "CM_UNINA_FFOOD"]:
        record_eval(f"Tier2B_LOSO20_in_{ds}", (meta_strict["dataset_name"] == ds).to_numpy(), oof_loso, meta_strict, y_strict, is_primary=False, delta_metric="pooled")
    unit_done("Tier2B_LOSO", oof_brief(oof_loso, meta_strict, y_strict))

    # Sensitivity: exclude Thermisation == Facoltative
    ntf_mask = (meta_strict["thermisation"] != "Facoltative").to_numpy()
    df_ntf = meta_strict[ntf_mask].reset_index(drop=True)
    if args.resume_from_oof and (oof_dir / "oof_Tier2B_NoThermFac_LGO.csv").exists():
        oof_ntf = load_oof("Tier2B_NoThermFac_LGO", df_ntf)
    else:
        oof_ntf = run_group_leaveout(df_ntf, X_strict[ntf_mask], y_strict[ntf_mask], starter_idx, "lab_group", inner_mode="lab")
        save_oof("Tier2B_NoThermFac_LGO", df_ntf, y_strict[ntf_mask], oof_ntf)
    record_eval("Tier2B_NoThermFac_WithinStudy", np.ones(len(df_ntf), dtype=bool), oof_ntf, df_ntf, y_strict[ntf_mask], is_primary=False, delta_metric="within_study")
    record_eval("Tier2B_NoThermFac_Pooled", np.ones(len(df_ntf), dtype=bool), oof_ntf, df_ntf, y_strict[ntf_mask], is_primary=False, delta_metric="pooled")
    unit_done("Tier2B_NoThermFac_LGO", oof_brief(oof_ntf, df_ntf, y_strict[ntf_mask]))

    # --- TIER 3: Technology & Core<->Rind ---
    print("[Phase1 v4] Running Tier 3...", flush=True)
    for tech in ["Uncooked", "Semicooked", "Cooked_curd", "Pasta_filata"]:
        tmask = (meta_strict["technology_of_production"] == tech).to_numpy()
        record_eval(f"Tier3_LeaveLabOut_Tech_{tech}", tmask, oof_lgo, meta_strict, y_strict, is_primary=False, delta_metric="pooled")

    core_raw = meta_strict["part_of_cheese"].str.lower().str.contains("core", na=False).to_numpy()
    rind_raw = meta_strict["part_of_cheese"].str.lower().str.contains("rind", na=False).to_numpy()
    core_m = core_raw & (~rind_raw)
    rind_m = rind_raw & (~core_raw)
    if core_m.any() and rind_m.any() and len(np.unique(y_strict[core_m])) == 2 and len(np.unique(y_strict[rind_m])) == 2:
        df_rind = meta_strict[rind_m].reset_index(drop=True)
        if args.resume_from_oof and (oof_dir / "oof_Tier3_Core_to_Rind.csv").exists():
            p_c2r = load_oof("Tier3_Core_to_Rind", df_rind)
        else:
            p_c2r = fit_predict_fold(
                meta_strict[core_m], X_strict[core_m], y_strict[core_m],
                meta_strict[rind_m], X_strict[rind_m], starter_idx, inner_mode="lab", compute_inner_oof=True,
            )
            save_oof("Tier3_Core_to_Rind", df_rind, y_strict[rind_m], p_c2r)
        record_eval("Tier3_Core_to_Rind", np.ones(rind_m.sum(), dtype=bool), p_c2r, df_rind, y_strict[rind_m], is_primary=False, delta_metric="pooled")

        df_core = meta_strict[core_m].reset_index(drop=True)
        if args.resume_from_oof and (oof_dir / "oof_Tier3_Rind_to_Core.csv").exists():
            p_r2c = load_oof("Tier3_Rind_to_Core", df_core)
        else:
            p_r2c = fit_predict_fold(
                meta_strict[rind_m], X_strict[rind_m], y_strict[rind_m],
                meta_strict[core_m], X_strict[core_m], starter_idx, inner_mode="lab", compute_inner_oof=True,
            )
            save_oof("Tier3_Rind_to_Core", df_core, y_strict[core_m], p_r2c)
        record_eval("Tier3_Rind_to_Core", np.ones(core_m.sum(), dtype=bool), p_r2c, df_core, y_strict[core_m], is_primary=False, delta_metric="pooled")

    _t3 = []
    if "p_c2r" in locals():
        _t3.append("core_to_rind " + oof_brief(p_c2r, df_rind, y_strict[rind_m]))
    if "p_r2c" in locals():
        _t3.append("rind_to_core " + oof_brief(p_r2c, df_core, y_strict[core_m]))
    unit_done("Tier3", " | ".join(_t3) if _t3 else "skipped(no two-class core and rind)")

    # --- DerSimonian-Laird & HKSJ Random-Effects Meta-Analysis ---
    print("[Phase1 v4] Running Random-Effects Meta-Analysis...", flush=True)
    re_meta = {}
    delta_df_tmp = pd.DataFrame(delta_rows)
    for meta_name, subset_tiers in [
        ("RE_LGO_6Mixed", [f"Tier2B_LeaveLabOut_in_{ds}" for ds in MIXED_STUDIES]),
        ("RE_LGO_MixedLabs", [f"Tier2B_LeaveLabOut_Lab_{lg}" for lg in MIXED_LABS]),
        ("RE_Tier1A_3PoweredMixed", [f"Tier1A_Mixed_{ds}" for ds in POWERED_MIXED_STUDIES]),
        ("RE_Tier1A_AvailableMixed", [f"Tier1A_Mixed_{ds}" for ds in tier1a_per_study_oof.keys()]),
    ]:
        sub_d = delta_df_tmp[
            (delta_df_tmp["tier"].isin(subset_tiers)) & (delta_df_tmp["combined_model"] == "Combined_Stack_CLR_Meta")
        ].copy()
        sub_d = sub_d.dropna(subset=["delta_auroc", "boot_se"])
        re_meta[meta_name] = dersimonian_laird_re_meta(
            sub_d["delta_auroc"].to_numpy(), sub_d["boot_se"].to_numpy(), sub_d["tier"].tolist()
        )
        re_meta[meta_name]["bio_only_auroc_by_study"] = {
            t: float(
                next(r["auroc"] for r in summary_rows if r["tier"] == t and r["model"] == "Bio_CLR_LogReg")
            ) for t in sub_d["tier"].tolist()
        }
        re_meta[meta_name]["meta_only_auroc_by_study"] = {
            t: float(
                next(r["auroc"] for r in summary_rows if r["tier"] == t and r["model"] == "Gauge_Metadata")
            ) for t in sub_d["tier"].tolist()
        }

    # --- Frozen 6-Test Primary Confirmatory Holm Family ---
    delta_df = pd.DataFrame(delta_rows)
    delta_df["p_holm_primary"] = np.nan
    prim_idx = delta_df.index[delta_df["is_primary_confirmatory"]].tolist()
    assert len(prim_idx) == 6, f"Expected 6 primary confirmatory tests, got {len(prim_idx)}: {delta_df.loc[prim_idx, 'tier'].tolist()}"
    delta_df.loc[prim_idx, "p_holm_primary"] = holm_adjust(delta_df.loc[prim_idx, "p_boot"].to_numpy())
    assert (delta_df["p_boot"] > 0.0).all(), "Literal p_boot==0 found!"
    _re = re_meta.get("RE_LGO_6Mixed", {})
    unit_done("RE_meta_Holm", f"RE_LGO_6Mixed k={_re.get('k_studies')} re_est={_re.get('re_est', np.nan):+.4f} "
              f"p_hksj={_re.get('p_hksj', np.nan):.4f} p_wald={_re.get('p_wald', np.nan):.4f} "
              f"holm_min={np.nanmin(delta_df.loc[prim_idx, 'p_holm_primary'].to_numpy()):.4f}")

    # --- Permutation Within-Study Null (parallel CPU with outer cache) ---
    print(f"[Phase1 v4] Starting {args.n_perm}-permutation within-study null across CPU cores...", flush=True)
    perm_t0 = time.time()
    outer_cache = build_perm_outer_cache(meta_strict, X_strict)
    perm_res = Parallel(n_jobs=-1, backend="loky")(
        delayed(_run_one_perm_seed)(pseed, meta_strict, X_strict, y_strict, outer_cache)
        for pseed in range(args.n_perm)
    )
    perm_df = pd.DataFrame(perm_res)
    perm_df.to_csv(out_dir / f"phase1_perm_null_{args.n_perm}_v4.csv", index=False)
    # v4 item 1: observed values from the null's own fixed-C pipeline (matched comparison)
    obs_fixed = fixed_pipeline_eval(-1, meta_strict, X_strict, y_strict, outer_cache)

    obs_lgo_bio_ws, obs_lgo_bio_unw, _, _ = stratified_within_study_auroc(y_strict, oof_lgo["Bio_CLR_LogReg"], meta_strict["dataset_name"].to_numpy())
    obs_lgo_bio_pool = fast_auroc(y_strict, oof_lgo["Bio_CLR_LogReg"])
    obs_lgo_comb_ws, _, _, _ = stratified_within_study_auroc(y_strict, oof_lgo["Combined_Stack_CLR_Meta"], meta_strict["dataset_name"].to_numpy())
    obs_lgo_comb_pool = fast_auroc(y_strict, oof_lgo["Combined_Stack_CLR_Meta"])

    perm_summary = {
        "n_perm": int(len(perm_df)),
        "perm_unit": "product_cluster_within_study",
        "elapsed_sec": round(time.time() - perm_t0, 2),
        "Bio_CLR_within_study_obs": float(obs_lgo_bio_ws),
        "Bio_CLR_within_study_null_mean": float(perm_df["Bio_CLR_LogReg_within_study_auroc"].mean()),
        "Bio_CLR_within_study_null_sd": float(perm_df["Bio_CLR_LogReg_within_study_auroc"].std()),
        "Bio_CLR_within_study_p_perm": float(((perm_df["Bio_CLR_LogReg_within_study_auroc"] >= obs_lgo_bio_ws).sum() + 1) / (len(perm_df) + 1)),
        "Bio_CLR_within_study_unw_obs": float(obs_lgo_bio_unw),
        "Bio_CLR_within_study_unw_null_mean": float(perm_df["Bio_CLR_LogReg_within_study_auroc_unweighted"].mean()),
        "Bio_CLR_within_study_unw_null_sd": float(perm_df["Bio_CLR_LogReg_within_study_auroc_unweighted"].std()),
        "Bio_CLR_within_study_unw_p_perm": float(((perm_df["Bio_CLR_LogReg_within_study_auroc_unweighted"] >= obs_lgo_bio_unw).sum() + 1) / (len(perm_df) + 1)),
        "Bio_CLR_pooled_obs": float(obs_lgo_bio_pool),
        "Bio_CLR_pooled_null_mean": float(perm_df["Bio_CLR_LogReg_pooled_auroc"].mean()),
        "Bio_CLR_pooled_null_sd": float(perm_df["Bio_CLR_LogReg_pooled_auroc"].std()),
        "Bio_CLR_pooled_p_perm": float(((perm_df["Bio_CLR_LogReg_pooled_auroc"] >= obs_lgo_bio_pool).sum() + 1) / (len(perm_df) + 1)),
        "Combined_within_study_obs": float(obs_lgo_comb_ws),
        "Combined_within_study_null_mean": float(perm_df["Combined_Stack_CLR_Meta_within_study_auroc"].mean()),
        "Combined_within_study_p_perm": float(((perm_df["Combined_Stack_CLR_Meta_within_study_auroc"] >= obs_lgo_comb_ws).sum() + 1) / (len(perm_df) + 1)),
        "Combined_pooled_obs": float(obs_lgo_comb_pool),
        "Combined_pooled_null_mean": float(perm_df["Combined_Stack_CLR_Meta_pooled_auroc"].mean()),
        "note_v4": "*_obs keys above are tuned (nested C) observed values, unmatched to the fixed-C null; use *_matched keys for p-values.",
        "matched_pipeline": "LGO, recipe LogReg C=1.0, CLR LogReg C=0.05, max_iter 500, stacker on lab-grouped inner OOF",
        "p_formula": "(k+1)/(n+1), k = null >= observed",
    }
    _pp = lambda col, obs: float(((perm_df[col] >= obs).sum() + 1) / (len(perm_df) + 1))
    for _m, _lab in [("Bio_CLR_LogReg", "Bio_CLR"), ("Gauge_Metadata", "Gauge_Metadata"), ("Combined_Stack_CLR_Meta", "Combined")]:
        for _met in ["within_study_auroc", "pooled_auroc", "within_study_auroc_unweighted"]:
            _col = f"{_m}_{_met}"
            _o = float(obs_fixed[_col])
            perm_summary[f"{_lab}_{_met}_obs_matched_fixedC"] = _o
            perm_summary[f"{_lab}_{_met}_null_mean"] = float(perm_df[_col].mean())
            perm_summary[f"{_lab}_{_met}_null_sd"] = float(perm_df[_col].std())
            perm_summary[f"{_lab}_{_met}_p_perm_matched"] = _pp(_col, _o)
    unit_done("perm", f"n={len(perm_df)} clr_ws_obs_matched={perm_summary['Bio_CLR_within_study_auroc_obs_matched_fixedC']:.4f} "
              f"null={perm_summary['Bio_CLR_within_study_auroc_null_mean']:.4f}+-{perm_summary['Bio_CLR_within_study_auroc_null_sd']:.4f} "
              f"p={perm_summary['Bio_CLR_within_study_auroc_p_perm_matched']:.4f} | "
              f"clr_pool_obs_matched={perm_summary['Bio_CLR_pooled_auroc_obs_matched_fixedC']:.4f} "
              f"null={perm_summary['Bio_CLR_pooled_auroc_null_mean']:.4f} p={perm_summary['Bio_CLR_pooled_auroc_p_perm_matched']:.4f} | "
              f"tuned_ws={obs_lgo_bio_ws:.4f} p_unmatched={perm_summary['Bio_CLR_within_study_p_perm']:.4f} "
              f"tuned_pool={obs_lgo_bio_pool:.4f} p_unmatched={perm_summary['Bio_CLR_pooled_p_perm']:.4f}")
    print(f"[Phase1 v4] Permutation null done in {perm_summary['elapsed_sec']}s: "
          f"Bio_CLR within-study obs={obs_lgo_bio_ws:.4f} vs null={perm_summary['Bio_CLR_within_study_null_mean']:.4f} "
          f"(p_perm={perm_summary['Bio_CLR_within_study_p_perm']:.4f}) | pooled null={perm_summary['Bio_CLR_pooled_null_mean']:.4f}", flush=True)

    # --- Fixed-Model Conformal & Facoltative ---
    print("[Phase1 v4] Running fixed-model conformal + Facoltative probe...", flush=True)
    conf_df = run_fixed_model_conformal_suite(meta_strict, X_strict, y_strict, meta_fac, X_fac, starter_idx, out_dir)
    unit_done("conformal", f"rows={len(conf_df)}")

    # --- Biomarkers, Guilds & Ecological Co-Occurrence ---
    print("[Phase1 v4] Computing within-mixed-study biomarkers, guilds, and co-occurrence...", flush=True)
    top_df, guild_df = compute_biomarkers_guilds_and_cooccurrence(
        meta_strict, X_strict, y_strict, all_sgbs, starter_idx, lgo_infos, out_dir
    )
    _ef = top_df[top_df["species"] == "Enterococcus_faecalis"]
    unit_done("biomarkers", f"kept_sgbs={len(top_df)} " + (
        f"E_faecalis_raw={_ef['mixed_6study_mean_prod_prev_raw'].iloc[0]:.4f} past={_ef['mixed_6study_mean_prod_prev_past'].iloc[0]:.4f} "
        f"dir={int(_ef['mixed_studies_raw_gt_past'].iloc[0])}/{int(_ef['mixed_studies_past_gt_raw'].iloc[0])}" if len(_ef) else ""))
    n_nonzero, sgb_db_df, by_ver = cohort_sgb_db_diagnostics(meta_strict, X_strict, meta_fac, all_sgbs, data_dir, out_dir)
    unit_done("cohort_sgb_db", f"sgbs_union={len(all_sgbs)} sgbs_nonzero_strict={n_nonzero} " + " ".join(
        f"{r.metarefsgb_version}={r.n_studies}studies/{r.n_strict_profiles}profiles" for r in by_ver.itertuples()))

    sum_df = pd.DataFrame(summary_rows)
    sum_df.to_csv(out_dir / "phase1_v3_summary.csv", index=False)
    delta_df.to_csv(out_dir / "phase1_v3_deltas.csv", index=False)

    unina_off = next((fi.get("inner_oof_study_offsets", []) for fi in lgo_infos if fi.get("held_out_group") == "UNINA"), [])
    res_json = {
        "exclusion_log": exclusion_log,
        "n_strict": int(len(meta_strict)),
        "n_raw": int(y_strict.sum()),
        "n_past": int((1 - y_strict).sum()),
        "n_products": int(meta_strict["prod_key"].nunique()),
        "n_studies": int(meta_strict["dataset_name"].nunique()),
        "n_lab_groups": int(meta_strict["lab_group"].nunique()),
        "n_mixed_studies": int(len(MIXED_STUDIES)),
        "mixed_studies": MIXED_STUDIES,
        "n_mixed_labs": int(len(MIXED_LABS)),
        "mixed_labs": MIXED_LABS,
        "n_sgbs_total": int(len(all_sgbs)),
        "unmatched_strict": unmatched_strict,
        "unmatched_fac": unmatched_fac,
        "mmuphin_executed": False,
        "mmuphin_note": "R MMUPHin was not executed; asymmetric training-only study centering dropped in favor of symmetric label-free test-time centering sensitivity arm Sens_Bio_CLR_TestCentered.",
        "c_grid": list(C_GRID_DEFAULT),
        "stack_weights_lgo": [
            {
                "group": fi["held_out_group"],
                "w_meta": fi.get("stack_w_meta"),
                "w_clr": fi.get("stack_w_clr"),
                "w_mix_only_meta": fi.get("stack_mixed_only_w_meta"),
                "w_mix_only_clr": fi.get("stack_mixed_only_w_clr"),
                "inner_group": fi.get("inner_group_used"),
            }
            for fi in lgo_infos
        ],
        "stacker_offset_diagnostic_unina_fold": unina_off,
        "re_meta_analysis": re_meta,
        "permutation_summary": perm_summary,
        "folds_no_learned_stacker": int(sum(1 for a, _ in STACK_LEARNED_LOG if not a)),
        "folds_stack_left_nan": int(sum(1 for _, b in STACK_LEARNED_LOG if not b)),
        "folds_fitted_total": int(len(STACK_LEARNED_LOG)),
        "n_sgbs_nonzero_strict": int(n_nonzero),
        "metarefsgb_by_version": by_ver.to_dict(orient="records"),
        "units_done": units_done,
        "total_elapsed_sec": round(time.time() - t0, 2),
    }
    (out_dir / "phase1_v3_results.json").write_text(json.dumps(res_json, indent=2), encoding="utf-8")

    print("\n=== PRIMARY CONFIRMATORY HOLM FAMILY (m=6, Combined_Stack_CLR_Meta vs Gauge_Metadata) ===")
    cols_show = ["tier", "delta_metric", "auroc_b", "auroc_a", "delta_auroc", "ci_low", "ci_high", "p_boot", "p_holm_primary"]
    print(delta_df.loc[prim_idx, cols_show].to_string(index=False))
    print(f"\n=== RANDOM-EFFECTS META-ANALYSIS (LGO {len(MIXED_STUDIES)} Mixed Studies & {len(MIXED_LABS)} Mixed Labs) ===")
    print(json.dumps({"RE_LGO_AllMixed": re_meta["RE_LGO_6Mixed"], "RE_LGO_MixedLabs": re_meta["RE_LGO_MixedLabs"]}, indent=2))
    print(f"\n[Phase1 v4] Completed in {res_json['total_elapsed_sec']}s -> {out_dir}")
    print(f"[Phase1 v4] Folds with no learned stacker: {res_json['folds_no_learned_stacker']} of "
          f"{res_json['folds_fitted_total']} fitted folds ({res_json['folds_stack_left_nan']} left the stack score NaN, as in v3)", flush=True)
    problems = []
    if len(units_done) != expected_units:
        problems.append(f"units {len(units_done)}/{expected_units}")
    if len(perm_df) != args.n_perm:
        problems.append(f"perm rows {len(perm_df)}/{args.n_perm}")
    if problems:
        print(f"VERDICT FAIL {'; '.join(problems)}", flush=True)
    else:
        print(f"VERDICT PASS units={len(units_done)}/{expected_units} N={len(meta_strict)} "
              f"elapsed={res_json['total_elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except BaseException as _e:
        print(f"VERDICT FAIL exception {type(_e).__name__}: {_e}", flush=True)
        raise
