#!/usr/bin/env python3
"""Build and verify v5_label_overrides.csv for the expanded 7-mixed-lab cFMD v1.3.2 cohort."""

import io
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pandas as pd

CFMD_META = Path(r"H:\Amin_gouda\ai_discussion\metadata_samples\cFMD_metadata.tsv")
CFMD_ZIP = Path(r"H:\Amin_gouda\ai_discussion\metadata_samples\cFMD_v1.3.2.zip")
OUT_CSV = Path(r"H:\Amin_gouda\v5_expanded\v5_label_overrides.csv")

FRENCH_TECH_MAP = {
    "PPC": "Cooked_curd",
    "PPNC": "Uncooked",
    "PPS": "Uncooked",
    "PLCF": "Uncooked",
    "PLCL": "Uncooked",
    "PMCF": "Uncooked",
    "PMCL": "Uncooked",
}


def fetch_sra_metadata(bioproject: str) -> dict[str, dict]:
    u1 = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=sra&term={bioproject}[BioProject]&retmax=500&retmode=json"
    ids = json.loads(urllib.request.urlopen(u1, timeout=20).read().decode())["esearchresult"]["idlist"]
    out = {}
    for i in range(0, len(ids), 100):
        chunk = ids[i : i + 100]
        u2 = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={','.join(chunk)}&retmode=xml"
        xml_txt = urllib.request.urlopen(u2, timeout=30).read().decode("utf-8", errors="ignore")
        root = ET.fromstring(xml_txt)
        for pkg in root.findall(".//EXPERIMENT_PACKAGE"):
            strat = pkg.findtext(".//LIBRARY_STRATEGY") or ""
            stitle = (pkg.findtext(".//SAMPLE/TITLE") or "").strip()
            etitle = (pkg.findtext(".//EXPERIMENT/TITLE") or "").strip()
            attrs = {}
            for a in pkg.findall(".//SAMPLE_ATTRIBUTE"):
                k = (a.findtext("TAG") or "").strip()
                v = (a.findtext("VALUE") or "").strip()
                if k:
                    attrs[k] = v
            for run in pkg.findall(".//RUN"):
                racc = run.attrib.get("accession", "").strip()
                if racc:
                    out[racc] = {"strat": strat, "stitle": stitle, "etitle": etitle, "attrs": attrs}
    return out


def main():
    meta = pd.read_csv(CFMD_META, sep="\t", low_memory=False)
    zf = zipfile.ZipFile(CFMD_ZIP)
    tax_cols_by_ds = {}
    cdf_parts = []
    for n in zf.namelist():
        if n.endswith("_taxonomic_profiles.tsv"):
            ds = n.split("/")[-2]
            cols = pd.read_csv(io.BytesIO(zf.read(n)), sep="\t", nrows=0).columns.tolist()
            tax_cols_by_ds[ds] = set(cols[1:])
        elif n.endswith("_additional_cheese_metadata.tsv"):
            df = pd.read_csv(io.BytesIO(zf.read(n)), sep="\t", low_memory=False)
            df.columns = [c.strip().lower() for c in df.columns]
            cdf_parts.append(df)
    cdf = pd.concat(cdf_parts, ignore_index=True)

    rows = []

    # 1. FalardeauJ_2023 (PRJNA863305): relabel existing 56 cFMD rows
    f_cfmd = cdf[cdf["dataset_name"] == "FalardeauJ_2023"].copy()
    f_sra = fetch_sra_metadata("PRJNA863305")
    assert len(f_cfmd) == 56, f"Expected 56 FalardeauJ_2023 rows, got {len(f_cfmd)}"
    f_milk_diff = []
    for _, r in f_cfmd.iterrows():
        sid = str(r["sample_id"])
        info = f_sra[sid]
        mt = info["attrs"].get("milk_treatment", "")
        assert mt in ("Raw", "Pasteurized"), f"Unexpected milk_treatment {mt} for {sid}"
        past = "No" if mt == "Raw" else "Yes"
        ms_sra = info["attrs"].get("milk_source", "")
        if ms_sra and ms_sra.lower() != str(r["milk_source"]).lower():
            f_milk_diff.append((sid, info["stitle"], r["milk_source"], ms_sra))
        rows.append({
            "action": "relabel",
            "dataset_name": "FalardeauJ_2023",
            "sample_id": sid,
            "pasteurization": past,
            "commercial_name": info["stitle"],
            "technology_of_production": r["technology_of_production"],
            "starter_culture": r["starter_culture"],
            "milk_source": r["milk_source"],
            "part_of_cheese": r["part_of_cheese"],
            "thermisation": "No",
            "french_family": "",
            "label_source": f"PRJNA863305 BioSample milk_treatment={mt}",
        })
    print(f"FalardeauJ_2023: {len(f_cfmd)} rows, NCBI milk_source diffs vs cFMD Cow={len(f_milk_diff)}: {f_milk_diff[:5]}")

    # 2. SaakC_2023 (PRJNA778418): relabel existing 18 cFMD rows (A/B=Yes, C=No per Saak et al. 2023)
    s_cfmd = cdf[cdf["dataset_name"] == "SaakC_2023"].copy()
    s_sra = fetch_sra_metadata("PRJNA778418")
    assert len(s_cfmd) == 18, f"Expected 18 SaakC_2023 rows, got {len(s_cfmd)}"
    for _, r in s_cfmd.iterrows():
        sid = str(r["sample_id"])
        info = s_sra[sid]
        ch = info["attrs"].get("Cheese", "")
        assert ch in ("A", "B", "C"), f"Unexpected Cheese={ch} for {sid}"
        past = "No" if ch == "C" else "Yes"
        rows.append({
            "action": "relabel",
            "dataset_name": "SaakC_2023",
            "sample_id": sid,
            "pasteurization": past,
            "commercial_name": f"Cheese_{ch}",
            "technology_of_production": "",
            "starter_culture": "",
            "milk_source": r["milk_source"],
            "part_of_cheese": r["part_of_cheese"],
            "thermisation": "No",
            "french_family": "",
            "label_source": f"Saak et al. 2023 + PRJNA778418 Cheese={ch}",
        })

    # 3. SantAnnaMF_2025 (PRJNA1162899): append 32 new cheese rows from cFMD_metadata.tsv
    sa_meta = meta[meta["dataset_name"] == "SantAnnaMF_2025"].copy()
    assert len(sa_meta) == 32, f"Expected 32 SantAnnaMF_2025 rows, got {len(sa_meta)}"
    for _, r in sa_meta.iterrows():
        sid = str(r["sample_id"])
        sub = str(r["subtype"])
        if sub.startswith("raw_milk_"):
            past = "No"
            if sub.startswith("raw_milk_C"):
                cname = "Alpine_C"
            elif sub.startswith("raw_milk_W"):
                cname = "Alpine_W"
            else:
                raise ValueError(f"Unexpected subtype {sub}")
        elif sub.startswith("pasteurized_"):
            past = "Yes"
            cname = "Pasteurized_P"
        else:
            raise ValueError(f"Unexpected subtype {sub}")
        part = "Core" if "_core_" in sub else ("Rind" if "_rind_" in sub else "")
        assert part in ("Core", "Rind"), f"Cannot parse part from {sub}"
        rows.append({
            "action": "add",
            "dataset_name": "SantAnnaMF_2025",
            "sample_id": sid,
            "pasteurization": past,
            "commercial_name": cname,
            "technology_of_production": "",
            "starter_culture": "",
            "milk_source": "Cow",
            "part_of_cheese": part,
            "thermisation": "No",
            "french_family": "",
            "label_source": f"cFMD subtype={sub} + de Sant'Anna et al. 2025",
        })

    # 4. GardonH_2025 (PRJEB64630): append 132 binary cheese rows (excl. 9 milk, 2 thermized, 1 unspec)
    g_meta = meta[meta["dataset_name"] == "GardonH_2025"].copy()
    g_sra = fetch_sra_metadata("PRJEB64630")
    assert len(g_meta) == 144, f"Expected 144 GardonH_2025 rows, got {len(g_meta)}"
    g_excl = {"milk": 0, "thermized": 0, "unspecified": 0}
    for _, r in g_meta.iterrows():
        sid = str(r["sample_id"])
        sub = str(r["subtype"])
        info = g_sra[sid]
        st = info["stitle"]
        if sub == "milk" or "Cheese" not in st:
            g_excl["milk"] += 1
            continue
        low = st.lower()
        if "thermised" in low or "thermized" in low:
            g_excl["thermized"] += 1
            continue
        if "raw milk" in low:
            past = "No"
        elif "pasteurised milk" in low or "pasteurized milk" in low:
            past = "Yes"
        else:
            g_excl["unspecified"] += 1
            continue

        part = "Core" if sub == "cheese_core" else ("Rind" if sub == "cheese_rind" else "")
        assert part in ("Core", "Rind"), f"Unexpected subtype {sub} for {sid}"
        fam = st.split()[0]
        assert fam in FRENCH_TECH_MAP, f"Unknown French tech family {fam} in {st}"
        tech = FRENCH_TECH_MAP[fam]

        m_ms = re.search(r"with\s+(.+?)\s+(?:raw|pasteuris)", st, re.I)
        assert m_ms, f"Cannot parse milk_source from {st}"
        raw_ms = m_ms.group(1).strip().lower()
        if "and" in raw_ms or "mix" in raw_ms or "," in raw_ms:
            milk_src = "Mixed"
        elif "cow" in raw_ms:
            milk_src = "Cow"
        elif "goat" in raw_ms:
            milk_src = "Goat"
        elif "ewe" in raw_ms or "sheep" in raw_ms:
            milk_src = "Sheep"
        else:
            raise AssertionError(f"Unknown milk_source '{raw_ms}' in {st}")

        sub_id = info["attrs"].get("Submitter Id", "")
        assert sub_id, f"Missing Submitter Id for {sid}"
        cname = re.sub(r"_(?:a_)?(?:coeur|surf)$", "", sub_id)

        rows.append({
            "action": "add",
            "dataset_name": "GardonH_2025",
            "sample_id": sid,
            "pasteurization": past,
            "commercial_name": cname,
            "technology_of_production": tech,
            "starter_culture": "",
            "milk_source": milk_src,
            "part_of_cheese": part,
            "thermisation": "No",
            "french_family": fam,
            "label_source": f"PRJEB64630 SAMPLE/TITLE='{st}' | Submitter='{sub_id}'",
        })
    print(f"GardonH_2025 exclusions: {g_excl}")

    out_df = pd.DataFrame(rows)
    # Verify 100% MetaPhlAn taxonomic column presence in cFMD_v1.3.2.zip
    unmatched = []
    for _, r in out_df.iterrows():
        ds, sid = r["dataset_name"], r["sample_id"]
        cols = tax_cols_by_ds.get(ds, set())
        if f"{ds}__{sid}" not in cols and sid not in cols:
            unmatched.append((ds, sid))
    assert len(unmatched) == 0, f"Unmatched taxonomic columns: {unmatched[:10]}"

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(OUT_CSV, index=False)

    print("\n=== v5_label_overrides.csv SUMMARY (0 unmatched MetaPhlAn columns) ===")
    for ds, g in out_df.groupby("dataset_name"):
        nr = int((g["pasteurization"] == "No").sum())
        np_ = int((g["pasteurization"] == "Yes").sum())
        nk = int(g["commercial_name"].nunique())
        print(f"  {ds:18s} | action={g['action'].iloc[0]:7s} | total={len(g):3d} | raw={nr:3d} | past={np_:2d} | keys={nk:3d}")


if __name__ == "__main__":
    main()
