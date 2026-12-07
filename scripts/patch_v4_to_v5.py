#!/usr/bin/env python3
"""Generate H:/Amin_gouda/v5_expanded/run_phase1_v5.py from verified run_phase1_v4.py via explicit asserted diffs."""

from pathlib import Path

SRC = Path(r"H:\Amin_gouda\PAPER_v6\scripts\run_phase1_v4.py")
DST = Path(r"H:\Amin_gouda\v5_expanded\run_phase1_v5.py")


def must_replace(txt: str, old: str, new: str, label: str, expected: int = 1) -> str:
    n = txt.count(old)
    assert n == expected, f"[{label}] Expected {expected} match(es), got {n}"
    return txt.replace(old, new)


def main():
    txt = SRC.read_text(encoding="utf-8")

    # 1. Remove Thermus from KIT_CONTAMINANT_GENERA (audit fix carried forward)
    txt = must_replace(
        txt,
        'KIT_CONTAMINANT_GENERA = (\n    "|g__Thermus|",\n',
        'KIT_CONTAMINANT_GENERA = (\n',
        "thermus_flag",
    )

    # 2. Update load_cfmd_cohort signature & apply overrides_csv
    old_loader = '''def load_cfmd_cohort(zip_path: Path):
    zf = zipfile.ZipFile(zip_path)
    names = zf.namelist()
    meta_dfs = []
    tax_files = {}
    for n in names:
        if n.endswith("_additional_cheese_metadata.tsv"):
            df = pd.read_csv(io.BytesIO(zf.read(n)), sep="\\t", low_memory=False)
            df.columns = [c.strip().lower() for c in df.columns]
            meta_dfs.append(df)
        elif n.endswith("_taxonomic_profiles.tsv"):
            ds = n.split("/")[-2]
            tax_files[ds] = n

    cdf = pd.concat(meta_dfs, ignore_index=True)'''

    new_loader = '''def load_cfmd_cohort(zip_path: Path, data_dir: Path | None = None, overrides_csv: Path | None = None):
    zf = zipfile.ZipFile(zip_path)
    names = zf.namelist()
    meta_dfs = []
    tax_files = {}
    for n in names:
        if n.endswith("_additional_cheese_metadata.tsv"):
            df = pd.read_csv(io.BytesIO(zf.read(n)), sep="\\t", low_memory=False)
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
            meta_all = pd.read_csv(Path(data_dir) / "cFMD_metadata.tsv", sep="\\t", low_memory=False)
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
        }'''
    txt = must_replace(txt, old_loader, new_loader, "load_cfmd_cohort_overrides")

    txt = must_replace(
        txt,
        '    exclusion_log = {\n        "n_strict_raw_pasteurization_yes_no": int(len(strict_raw_df)),\n        "n_excluded_pfefer_spiked_enriched": n_pfefer_excluded,\n        "n_excluded_thermisation_yes": n_thermised_excluded,\n    }',
        '    exclusion_log = {\n        "n_strict_raw_pasteurization_yes_no": int(len(strict_raw_df)),\n        "n_excluded_pfefer_spiked_enriched": n_pfefer_excluded,\n        "n_excluded_thermisation_yes": n_thermised_excluded,\n        "v5_override_log": v5_override_log,\n    }',
        "exclusion_log_v5",
    )

    # 3. Dynamic non_unina_mixed_mask inside BOTH conformal suite and main()
    txt = must_replace(
        txt,
        '    non_unina_mixed_mask = meta_strict["dataset_name"].isin(["WalshAM_2020", "WolfeBE_2014"]).to_numpy()\n    unina_mixed_mask = meta_strict["dataset_name"].isin(["UNINA_SM_2025", "DeFilippisF_xxxx", "MASTER_WP4_UNINA_1", "CM_UNINA_FFOOD"]).to_numpy()',
        '    non_unina_mixed_mask = ((meta_strict["lab_group"] != "UNINA") & meta_strict["dataset_name"].isin(MIXED_STUDIES)).to_numpy()\n    unina_mixed_mask = ((meta_strict["lab_group"] == "UNINA") & meta_strict["dataset_name"].isin(MIXED_STUDIES)).to_numpy()',
        "conformal_and_main_masks_dynamic",
        expected=2,
    )

    # 4. Dynamic args + dynamic MIXED_STUDIES + Tier1A key check + Lab-level LGO & RE meta-analysis
    txt = must_replace(
        txt,
        '    ap.add_argument("--data-dir", type=str, default="/content/data")\n    ap.add_argument("--out-dir", type=str, default="/content/results_v4")',
        '    ap.add_argument("--data-dir", type=str, default="/content/data")\n    ap.add_argument("--overrides-csv", type=str, default="")\n    ap.add_argument("--out-dir", type=str, default="/content/results_v5")',
        "argparse_overrides",
    )

    old_load_call = '''    zip_path = data_dir / "cFMD_v1.3.2.zip"
    meta_strict, X_strict, y_strict, unmatched_strict, meta_fac, X_fac, unmatched_fac, all_sgbs, exclusion_log = load_cfmd_cohort(zip_path)'''

    new_load_call = '''    zip_path = data_dir / "cFMD_v1.3.2.zip"
    ov_path = Path(args.overrides_csv) if args.overrides_csv else (data_dir / "v5_label_overrides.csv")
    meta_strict, X_strict, y_strict, unmatched_strict, meta_fac, X_fac, unmatched_fac, all_sgbs, exclusion_log = load_cfmd_cohort(
        zip_path, data_dir=data_dir, overrides_csv=(ov_path if ov_path.exists() else None)
    )'''
    txt = must_replace(txt, old_load_call, new_load_call, "call_load_cfmd_cohort")

    old_excl_and_units = '''    n_tier1a_units = 0
    for ds in MIXED_STUDIES:
        y_s = y_strict[(meta_strict["dataset_name"] == ds).to_numpy()]
        n_pk = int(meta_strict.loc[meta_strict["dataset_name"] == ds, "prod_key"].nunique())
        if min(5, int(min(y_s.sum(), (1 - y_s).sum())), n_pk) >= 2:
            n_tier1a_units += 1
    # Tier1A per study + All6Mixed + 2 Tier1B + 4 Tier2A + LGO + LOSO + NoThermFac + Tier3 + RE/Holm'''

    new_excl_and_units = '''    global MIXED_STUDIES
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
    # Tier1A per eligible study + AllMixed + 2 Tier1B + 4 Tier2A + LGO + LOSO + NoThermFac + Tier3 + RE/Holm'''
    txt = must_replace(txt, old_excl_and_units, new_excl_and_units, "dynamic_mixed_studies")

    # Apply same _can_run_tier1a check in Tier 1A loop
    txt = must_replace(
        txt,
        '    for ds in MIXED_STUDIES:\n        mask = (meta_strict["dataset_name"] == ds).to_numpy()\n        df_s = meta_strict[mask].reset_index(drop=True)\n        X_s = X_strict[mask]\n        y_s = y_strict[mask]\n        min_cls = int(min(y_s.sum(), (1 - y_s).sum()))\n        n_sp = min(5, min_cls, int(df_s["prod_key"].nunique()))\n        if n_sp < 2:\n            continue',
        '    for ds in MIXED_STUDIES:\n        if not _can_run_tier1a(ds):\n            continue\n        mask = (meta_strict["dataset_name"] == ds).to_numpy()\n        df_s = meta_strict[mask].reset_index(drop=True)\n        X_s = X_strict[mask]\n        y_s = y_strict[mask]\n        n_pk_min = min(int(df_s.loc[y_s == 1, "prod_key"].nunique()), int(df_s.loc[y_s == 0, "prod_key"].nunique()))\n        n_sp = min(5, int(y_s.sum()), int((1 - y_s).sum()), n_pk_min)',
        "tier1a_loop_guard",
    )

    # Dynamic Tier 1B masks already replaced above in both conformal suite and main()

    # Add per-lab LGO evaluation + RE_LGO_AllMixed + RE_LGO_7MixedLabs
    txt = must_replace(
        txt,
        '    for ds in MIXED_STUDIES:\n        record_eval(f"Tier2B_LeaveLabOut_in_{ds}", (meta_strict["dataset_name"] == ds).to_numpy(), oof_lgo, meta_strict, y_strict, is_primary=False, delta_metric="pooled")',
        '    for ds in MIXED_STUDIES:\n        record_eval(f"Tier2B_LeaveLabOut_in_{ds}", (meta_strict["dataset_name"] == ds).to_numpy(), oof_lgo, meta_strict, y_strict, is_primary=False, delta_metric="pooled")\n    for lg in MIXED_LABS:\n        m_lg = (meta_strict["lab_group"] == lg).to_numpy()\n        dm_lg = "within_study" if meta_strict.loc[m_lg, "dataset_name"].nunique() > 1 else "pooled"\n        record_eval(f"Tier2B_LeaveLabOut_Lab_{lg}", m_lg, oof_lgo, meta_strict, y_strict, is_primary=False, delta_metric=dm_lg)',
        "lgo_per_lab_eval",
    )

    txt = must_replace(
        txt,
        '    for meta_name, subset_tiers in [\n        ("RE_LGO_6Mixed", [f"Tier2B_LeaveLabOut_in_{ds}" for ds in MIXED_STUDIES]),\n        ("RE_Tier1A_3PoweredMixed", [f"Tier1A_Mixed_{ds}" for ds in POWERED_MIXED_STUDIES]),\n        ("RE_Tier1A_AvailableMixed", [f"Tier1A_Mixed_{ds}" for ds in tier1a_per_study_oof.keys()]),\n    ]:',
        '    for meta_name, subset_tiers in [\n        ("RE_LGO_6Mixed", [f"Tier2B_LeaveLabOut_in_{ds}" for ds in MIXED_STUDIES]),\n        ("RE_LGO_MixedLabs", [f"Tier2B_LeaveLabOut_Lab_{lg}" for lg in MIXED_LABS]),\n        ("RE_Tier1A_3PoweredMixed", [f"Tier1A_Mixed_{ds}" for ds in POWERED_MIXED_STUDIES]),\n        ("RE_Tier1A_AvailableMixed", [f"Tier1A_Mixed_{ds}" for ds in tier1a_per_study_oof.keys()]),\n    ]:',
        "re_meta_subsets",
    )

    # Log mixed studies/labs in JSON + dynamic RE print
    txt = must_replace(
        txt,
        '        "n_lab_groups": int(meta_strict["lab_group"].nunique()),',
        '        "n_lab_groups": int(meta_strict["lab_group"].nunique()),\n        "n_mixed_studies": int(len(MIXED_STUDIES)),\n        "mixed_studies": MIXED_STUDIES,\n        "n_mixed_labs": int(len(MIXED_LABS)),\n        "mixed_labs": MIXED_LABS,',
        "json_mixed_meta",
    )

    txt = must_replace(
        txt,
        '    print("\\n=== RANDOM-EFFECTS META-ANALYSIS (LGO 6 Mixed Studies) ===")\n    print(json.dumps(re_meta["RE_LGO_6Mixed"], indent=2))',
        '    print(f"\\n=== RANDOM-EFFECTS META-ANALYSIS (LGO {len(MIXED_STUDIES)} Mixed Studies & {len(MIXED_LABS)} Mixed Labs) ===")\n    print(json.dumps({"RE_LGO_AllMixed": re_meta["RE_LGO_6Mixed"], "RE_LGO_MixedLabs": re_meta["RE_LGO_MixedLabs"]}, indent=2))',
        "print_re_both",
    )

    # Also update main() so it accepts --overrides-csv in perm/summary cleanly (done)
    DST.write_text(txt, encoding="utf-8", newline="\n")
    print(f"Generated {DST} ({len(txt.splitlines())} lines)")


if __name__ == "__main__":
    main()
