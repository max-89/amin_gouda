"""
Phase 2 GPU Self-Supervised Ecological Set-Transformer v2 (Local RTX 3060 GPU).

Fixes every Round 3 DL audit issue:
  1. Strict DAIRY-ONLY disjoint pretraining pool (N=1,523 profiles from cFMD_metadata
     category=='dairy', excluding ALL 790 strict and 201 Facoltative sample keys).
  2. Zero strict-cohort leakage in SGB vocabulary (obs >= 3 inside X_pretrain ONLY).
  3. Zero-download Kofam transfer: maps v1 results/kofam_sgb_emb.npy onto the new
     dairy-only vocabulary via deterministic v1 SGB index reconstruction.
  4. True masked-token-ID + abundance pretraining (masks 25% of token IDs to mask_token_id
     AND zeroes their abundance values, predicting both SGB identity via weight-tied CE
     loss and log1p abundance via MSE).
  5. Sagawa et al. (lab_group x y_label) GroupDRO domains on multi-lab tiers only
     (explicitly skips single-lab GroupDRO where it collapses to ERM).
  6. Lab-grouped inner OOF for stacking on cross-lab tiers + missing-indicator metadata.
  7. Honest B=10,000 study-stratified product-bootstrap Win-or-Concede comparisons vs
     Phase 1 v2 (results_v2/oof/oof_Tier2B_LGO.csv) on BOTH within-study and pooled AUROC,
     plus fixed-model finite-sample Mondrian conformal lab-shift checks.

Saves cleanly into h:/Amin_gouda/results_v2/.
"""

import argparse
import io
import json
import math
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, balanced_accuracy_score, brier_score_loss, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import OneHotEncoder

from run_phase1_v3 import (
    EXCLUDED_STUDIES,
    MIXED_STUDIES,
    POWERED_MIXED_STUDIES,
    UNINA_STUDIES,
    choose_inner_groups,
    clip_logit,
    fast_auroc,
    holm_adjust,
    make_meta_features,
    mondrian_conformal_exact,
    stratified_product_bootstrap_delta,
    stratified_product_split,
    stratified_within_study_auroc,
)


def set_seed(seed: int):
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def reconstruct_v1_kofam_lookup(zf: zipfile.ZipFile, v1_npy_path: Path):
    """Deterministically reconstruct v1's 4,369 kept_sgbs to build sgb_name -> 32-d Kofam vector."""
    if not v1_npy_path.exists():
        return {}
    kmat = np.load(v1_npy_path)
    meta_dfs, tax_files = [], {}
    for n in zf.namelist():
        if n.endswith("_additional_cheese_metadata.tsv"):
            df = pd.read_csv(io.BytesIO(zf.read(n)), sep="\t", low_memory=False)
            df.columns = [c.strip().lower() for c in df.columns]
            meta_dfs.append(df)
        elif n.endswith("_taxonomic_profiles.tsv"):
            tax_files[n.split("/")[-2]] = n
    cdf = pd.concat(meta_dfs, ignore_index=True)

    all_sgb_set = set()
    parsed = {}
    for ds, n in sorted(tax_files.items()):
        df_t = pd.read_csv(io.BytesIO(zf.read(n)), sep="\t", low_memory=False)
        col0 = df_t.columns[0]
        sgb_rows = df_t[df_t[col0].astype(str).str.contains(r"\|t__SGB", regex=True)].copy()
        if len(sgb_rows) == 0:
            continue
        sgb_rows[col0] = sgb_rows[col0].astype(str)
        parsed[ds] = sgb_rows.set_index(col0)
        all_sgb_set.update(parsed[ds].index.tolist())
    all_sgbs = sorted(all_sgb_set)

    def match_keys(sub_df):
        vecs, keys = [], set()
        for _, row in sub_df.iterrows():
            ds, sid = row["dataset_name"], str(row["sample_id"])
            tbl = parsed.get(ds)
            if tbl is None:
                continue
            cand1 = f"{ds}__{sid}"
            ck = cand1 if cand1 in tbl.columns else (sid if sid in tbl.columns else None)
            if ck is None:
                continue
            vecs.append(tbl[ck].reindex(all_sgbs).fillna(0.0).to_numpy(dtype=np.float32))
            keys.add((ds, ck))
        return (np.vstack(vecs) if vecs else np.zeros((0, len(all_sgbs)), dtype=np.float32)), keys

    X_st, k_st = match_keys(cdf[cdf["pasteurization"].isin(["Yes", "No"])])
    _, k_fc = match_keys(cdf[cdf["pasteurization"] == "Facoltative"])
    excl = k_st | k_fc

    pre_vecs = []
    for ds, tbl in parsed.items():
        kc = [c for c in tbl.columns if (ds, c) not in excl]
        if kc:
            pre_vecs.append(tbl[kc].reindex(all_sgbs).fillna(0.0).to_numpy(dtype=np.float32).T)
    X_pre_v1 = np.vstack(pre_vecs)
    vocab_v1 = ((X_pre_v1 > 0).sum(axis=0) + (X_st > 0).sum(axis=0)) >= 3
    v1_sgbs = [s for s, k in zip(all_sgbs, vocab_v1) if k]
    if len(v1_sgbs) != kmat.shape[0]:
        print(f"Warning: v1 vocab len {len(v1_sgbs)} != kofam shape {kmat.shape[0]}")
        return {}
    return {s: kmat[i] for i, s in enumerate(v1_sgbs)}


def load_dairy_cfmd_and_kofam(data_dir: Path, out_dir: Path, v1_results_dir: Path):
    zip_path = data_dir / "cFMD_v1.3.2.zip"
    zf = zipfile.ZipFile(zip_path)
    meta_all = pd.read_csv(data_dir / "cFMD_metadata.tsv", sep="\t", low_memory=False)
    dairy_meta = meta_all[meta_all["category"].astype(str).str.lower() == "dairy"]
    dairy_keys = set(zip(dairy_meta["dataset_name"].astype(str), dairy_meta["sample_id"].astype(str)))

    meta_dfs, tax_files = [], {}
    for n in zf.namelist():
        if n.endswith("_additional_cheese_metadata.tsv"):
            df = pd.read_csv(io.BytesIO(zf.read(n)), sep="\t", low_memory=False)
            df.columns = [c.strip().lower() for c in df.columns]
            meta_dfs.append(df)
        elif n.endswith("_taxonomic_profiles.tsv"):
            tax_files[n.split("/")[-2]] = n
    cdf = pd.concat(meta_dfs, ignore_index=True)

    all_sgb_set = set()
    parsed_tables = {}
    for ds, n in sorted(tax_files.items()):
        df_t = pd.read_csv(io.BytesIO(zf.read(n)), sep="\t", low_memory=False)
        col0 = df_t.columns[0]
        sgb_rows = df_t[df_t[col0].astype(str).str.contains(r"\|t__SGB", regex=True)].copy()
        if len(sgb_rows) == 0:
            continue
        sgb_rows[col0] = sgb_rows[col0].astype(str)
        parsed_tables[ds] = sgb_rows.set_index(col0)
        all_sgb_set.update(parsed_tables[ds].index.tolist())
    all_sgbs = sorted(all_sgb_set)

    # Exclude ALL original strict (incl. PfeferT & thermised) + 201 Facoltative sample keys from pretraining
    strict_raw_sub = cdf[cdf["pasteurization"].isin(["Yes", "No"])].copy()
    fac_sub = cdf[cdf["pasteurization"] == "Facoltative"].copy()
    excluded_raw_keys = set(zip(strict_raw_sub["dataset_name"].astype(str), strict_raw_sub["sample_id"].astype(str))) | \
                        set(zip(fac_sub["dataset_name"].astype(str), fac_sub["sample_id"].astype(str)))
    strict_sub = strict_raw_sub[~strict_raw_sub["dataset_name"].isin(EXCLUDED_STUDIES)].copy()
    if "thermisation" in strict_sub.columns:
        strict_sub = strict_sub[strict_sub["thermisation"] != "Yes"].copy()

    def match_rows(sub_df):
        rows, vecs = [], []
        for _, row in sub_df.iterrows():
            ds, sid = row["dataset_name"], str(row["sample_id"])
            tbl = parsed_tables.get(ds)
            if tbl is None:
                continue
            cand1 = f"{ds}__{sid}"
            ck = cand1 if cand1 in tbl.columns else (sid if sid in tbl.columns else None)
            if ck is None:
                continue
            rows.append(row)
            vecs.append(tbl[ck].reindex(all_sgbs).fillna(0.0).to_numpy(dtype=np.float32))
        m_out = pd.DataFrame(rows).reset_index(drop=True)
        X_out = np.vstack(vecs) if vecs else np.zeros((0, len(all_sgbs)), dtype=np.float32)
        return m_out, X_out

    meta_strict, X_strict = match_rows(strict_sub)
    meta_fac, X_fac = match_rows(fac_sub)
    for m in (meta_strict, meta_fac):
        m["prod_key"] = m["dataset_name"].astype(str) + "||" + m["commercial_name"].fillna(m["sample_id"]).astype(str)
        m["lab_group"] = np.where(m["dataset_name"].isin(UNINA_STUDIES), "UNINA", m["dataset_name"].astype(str))
        m["tech_is_missing"] = m["technology_of_production"].isna().astype(np.float32)
        m["starter_is_missing"] = m["starter_culture"].isna().astype(np.float32)
        for col in ["technology_of_production", "starter_culture", "milk_source", "part_of_cheese"]:
            m[col] = m[col].fillna("__MISSING__").astype(str)

    y_strict = (meta_strict["pasteurization"] == "No").astype(int).to_numpy()

    # Disjoint DAIRY-ONLY pretraining pool
    pre_vecs = []
    pre_studies = []
    for ds, tbl in sorted(parsed_tables.items()):
        keep_cols = []
        for c in tbl.columns:
            sid = c[len(ds) + 2:] if c.startswith(ds + "__") else c
            if (ds, sid) in excluded_raw_keys or (ds, c) in excluded_raw_keys:
                continue
            if (ds, sid) in dairy_keys:
                keep_cols.append(c)
        if not keep_cols:
            continue
        sub = tbl[keep_cols].reindex(all_sgbs).fillna(0.0).to_numpy(dtype=np.float32).T
        pre_vecs.append(sub)
        pre_studies.extend([ds] * len(keep_cols))
    X_pretrain = np.vstack(pre_vecs)
    assert len(X_pretrain) == 1523, f"Expected 1523 dairy pretrain profiles, got {len(X_pretrain)}"

    # ZERO strict-cohort leakage in SGB vocabulary selection: threshold strictly on X_pretrain!
    vocab_mask = (X_pretrain > 0).sum(axis=0) >= 3
    kept_sgbs = [s for s, k in zip(all_sgbs, vocab_mask) if k]
    X_pretrain = X_pretrain[:, vocab_mask]
    X_strict = X_strict[:, vocab_mask]
    X_fac = X_fac[:, vocab_mask]

    genera = [s.split("|g__")[-1].split("|")[0] if "|g__" in s else "Unknown" for s in kept_sgbs]
    uniq_genera = sorted(set(genera))
    gen_map = {g: i for i, g in enumerate(uniq_genera)}
    sgb_genus_ids = np.array([gen_map[g] for g in genera], dtype=np.int64)

    # Zero-download Kofam embedding transfer from v1 cache
    v1_lookup = reconstruct_v1_kofam_lookup(zf, v1_results_dir / "kofam_sgb_emb.npy")
    kofam_emb = np.zeros((len(kept_sgbs), 32), dtype=np.float32)
    n_kofam_matched = 0
    for i, s in enumerate(kept_sgbs):
        vec = v1_lookup.get(s)
        if vec is not None:
            kofam_emb[i] = vec
            if np.any(vec != 0):
                n_kofam_matched += 1

    kstats = {
        "n_pretrain_dairy": int(len(X_pretrain)),
        "n_pretrain_studies": int(len(set(pre_studies))),
        "n_kept_dairy_sgbs": int(len(kept_sgbs)),
        "kofam_matched_sgbs": int(n_kofam_matched),
        "kofam_source": "Transferred from verified v1 results/kofam_sgb_emb.npy",
    }
    (out_dir / "kofam_dairy_vocab_stats.json").write_text(json.dumps(kstats, indent=2), encoding="utf-8")
    print(f"[Phase2 v3] Dairy pretrain={X_pretrain.shape} ({len(set(pre_studies))} studies) | "
          f"Dairy vocab={len(kept_sgbs)} SGBs | Kofam non-zero matches={n_kofam_matched}/{len(kept_sgbs)}")
    return (
        meta_strict, X_strict, y_strict, meta_fac, X_fac, X_pretrain,
        kept_sgbs, sgb_genus_ids, len(uniq_genera), kofam_emb, kstats,
    )


def pack_set_tokens(X: np.ndarray, max_tokens: int = 128):
    N = X.shape[0]
    tok_ids = np.zeros((N, max_tokens), dtype=np.int64)
    tok_vals = np.zeros((N, max_tokens, 2), dtype=np.float32)
    tok_mask = np.ones((N, max_tokens), dtype=bool)
    for i in range(N):
        row = X[i]
        nz = np.where(row > 0)[0]
        if len(nz) == 0:
            tok_mask[i, 0] = False
            continue
        if len(nz) > max_tokens:
            nz = nz[np.argsort(-row[nz])[:max_tokens]]
        else:
            nz = nz[np.argsort(-row[nz])]
        L = len(nz)
        vals = row[nz]
        logv = np.log1p(vals)
        clr = np.log(vals + 1e-4)
        clr = clr - clr.mean()
        tok_ids[i, :L] = nz + 1
        tok_vals[i, :L, 0] = logv
        tok_vals[i, :L, 1] = clr
        tok_mask[i, :L] = False
    return tok_ids, tok_vals, tok_mask


class EcologicalSetTransformerV2(nn.Module):
    def __init__(self, n_sgbs: int, n_genera: int, kofam_mat: np.ndarray, d_model: int = 128):
        super().__init__()
        self.n_sgbs = n_sgbs
        self.d_model = d_model
        self.mask_token_id = n_sgbs + 1
        self.sgb_emb = nn.Embedding(n_sgbs + 2, d_model, padding_idx=0)
        self.genus_emb = nn.Embedding(n_genera + 1, d_model // 2, padding_idx=0)
        self.register_buffer("sgb_to_genus", torch.zeros(n_sgbs + 2, dtype=torch.long))
        kofam_pad = np.vstack([
            np.zeros((1, kofam_mat.shape[1]), dtype=np.float32),
            kofam_mat,
            np.zeros((1, kofam_mat.shape[1]), dtype=np.float32),
        ])
        self.register_buffer("kofam_buf", torch.from_numpy(kofam_pad))

        self.genus_proj = nn.Linear(d_model // 2, d_model)
        self.kofam_proj = nn.Linear(kofam_mat.shape[1], d_model)
        self.val_mlp = nn.Sequential(
            nn.Linear(2, d_model // 2),
            nn.GELU(),
            nn.Linear(d_model // 2, d_model),
        )
        self.in_norm = nn.LayerNorm(d_model)

        enc_layer = nn.TransformerEncoderLayer(
            d_model=d_model, nhead=4, dim_feedforward=256,
            dropout=0.2, activation="gelu", batch_first=True, norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(enc_layer, num_layers=3)
        self.attn_pool = nn.Sequential(nn.Linear(d_model, 64), nn.Tanh(), nn.Linear(64, 1))
        self.id_proj = nn.Linear(d_model, d_model)
        self.abund_head = nn.Linear(d_model, 1)
        self.cls_head = nn.Sequential(
            nn.LayerNorm(d_model),
            nn.Dropout(0.25),
            nn.Linear(d_model, 64),
            nn.GELU(),
            nn.Dropout(0.2),
            nn.Linear(64, 1),
        )

    def encode_tokens(self, tok_ids, tok_vals, pad_mask):
        g_ids = self.sgb_to_genus[tok_ids]
        h = (
            self.sgb_emb(tok_ids)
            + self.genus_proj(self.genus_emb(g_ids))
            + self.kofam_proj(self.kofam_buf[tok_ids])
            + self.val_mlp(tok_vals)
        )
        return self.encoder(self.in_norm(h), src_key_padding_mask=pad_mask)

    def pool(self, h_enc, pad_mask):
        scores = self.attn_pool(h_enc).squeeze(-1).masked_fill(pad_mask, -1e9)
        w = torch.softmax(scores, dim=1).unsqueeze(-1)
        return (h_enc * w).sum(dim=1)

    def forward(self, tok_ids, tok_vals, pad_mask):
        h_enc = self.encode_tokens(tok_ids, tok_vals, pad_mask)
        z = self.pool(h_enc, pad_mask)
        return self.cls_head(z).squeeze(-1), z


def pretrain_masked_id_dairy(
    pre_ids, pre_vals, pre_pad, n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device, epochs=60, seed=42
):
    set_seed(seed)
    t_ids = torch.from_numpy(pre_ids).to(device)
    t_vals = torch.from_numpy(pre_vals).to(device)
    t_pad = torch.from_numpy(pre_pad).to(device)
    N = len(pre_ids)
    bs = 128

    model = EcologicalSetTransformerV2(n_sgbs, n_genera, kofam_emb, d_model=128).to(device)
    g_pad = np.concatenate([[0], sgb_genus_ids + 1, [0]])
    model.sgb_to_genus.copy_(torch.from_numpy(g_pad).to(device))

    opt = torch.optim.AdamW(model.parameters(), lr=5e-4, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)

    model.train()
    scale = 1.0 / math.sqrt(model.d_model)
    for ep in range(epochs):
        perm = torch.randperm(N, device=device)
        tot_ce, tot_mse, steps = 0.0, 0.0, 0
        for start in range(0, N, bs):
            idx = perm[start:start + bs]
            b_ids, b_vals, b_pad = t_ids[idx], t_vals[idx], t_pad[idx]
            valid = (~b_pad) & (b_ids > 0)
            m_rand = (torch.rand(b_ids.shape, device=device) < 0.25) & valid
            if not m_rand.any():
                continue
            in_ids = b_ids.clone()
            in_vals = b_vals.clone()
            # Fix: mask BOTH token IDs AND abundance values!
            in_ids[m_rand] = model.mask_token_id
            in_vals[m_rand] = 0.0

            h_enc = model.encode_tokens(in_ids, in_vals, b_pad)
            h_m = h_enc[m_rand]
            # Weight-tied SGB identity prediction over 1..n_sgbs
            q = model.id_proj(h_m)
            logits_id = F.linear(q, model.sgb_emb.weight[1:n_sgbs + 1]) * scale
            targets_id = b_ids[m_rand] - 1
            loss_ce = F.cross_entropy(logits_id, targets_id)

            pred_abund = model.abund_head(h_m).squeeze(-1)
            loss_mse = F.mse_loss(pred_abund, b_vals[m_rand][:, 0])
            loss = loss_ce + 0.5 * loss_mse

            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
            opt.step()
            tot_ce += float(loss_ce.item())
            tot_mse += float(loss_mse.item())
            steps += 1
        sched.step()
        if (ep + 1) % 20 == 0 or ep == 0:
            print(f"  [Pretrain Masked-ID] Ep {ep+1}/{epochs} | CE={tot_ce/max(steps,1):.4f} | MSE={tot_mse/max(steps,1):.4f}")
    return {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}


def build_sagawa_domains(lab_groups_tr, y_tr, min_dom_n=3):
    """Build (lab_group x y_label) groups per Sagawa et al. (2020), merging rare groups < min_dom_n by class."""
    raw_doms = [f"{lg}__y{int(y)}" for lg, y in zip(lab_groups_tr, y_tr)]
    counts = pd.Series(raw_doms).value_counts().to_dict()
    doms = [d if counts[d] >= min_dom_n else f"small__y{int(y)}" for d, y in zip(raw_doms, y_tr)]
    return np.array(doms, dtype=object)


def train_eval_nn_v2(
    tr_ids, tr_vals, tr_pad, y_tr, lab_groups_tr,
    te_ids, te_vals, te_pad,
    n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device,
    pretrained_state=None, use_groupdro=False, seed=42, epochs=45
):
    set_seed(seed)
    t_tr_ids = torch.from_numpy(tr_ids).to(device)
    t_tr_vals = torch.from_numpy(tr_vals).to(device)
    t_tr_pad = torch.from_numpy(tr_pad).to(device)
    t_tr_y = torch.from_numpy(y_tr.astype(np.float32)).to(device)

    dom_strs = build_sagawa_domains(lab_groups_tr, y_tr, min_dom_n=3)
    uniq_doms = sorted(set(dom_strs))
    d_map = {d: i for i, d in enumerate(uniq_doms)}
    t_tr_dom = torch.tensor([d_map[d] for d in dom_strs], dtype=torch.long, device=device)

    model = EcologicalSetTransformerV2(n_sgbs, n_genera, kofam_emb, d_model=128).to(device)
    g_pad = np.concatenate([[0], sgb_genus_ids + 1, [0]])
    model.sgb_to_genus.copy_(torch.from_numpy(g_pad).to(device))
    if pretrained_state is not None:
        model.load_state_dict(pretrained_state, strict=False)

    pos_w = torch.tensor([max((y_tr == 0).sum() / max((y_tr == 1).sum(), 1), 0.1)], dtype=torch.float32, device=device)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=2e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)

    n_doms = len(uniq_doms)
    q_weights = torch.ones(n_doms, device=device) / n_doms
    eta_dro = 0.05
    N = len(tr_ids)
    bs = 64

    model.train()
    for _ in range(epochs):
        perm = torch.randperm(N, device=device)
        for start in range(0, N, bs):
            idx = perm[start:start + bs]
            b_ids, b_vals, b_pad = t_tr_ids[idx], t_tr_vals[idx], t_tr_pad[idx]
            b_y, b_dom = t_tr_y[idx], t_tr_dom[idx]
            logits, _ = model(b_ids, b_vals, b_pad)
            losses = F.binary_cross_entropy_with_logits(logits, b_y, pos_weight=pos_w, reduction="none")
            if use_groupdro and n_doms > 1:
                dom_losses = torch.zeros(n_doms, device=device)
                present_mask = torch.zeros(n_doms, dtype=torch.bool, device=device)
                for d in range(n_doms):
                    dm = b_dom == d
                    if dm.any():
                        dom_losses[d] = losses[dm].mean()
                        present_mask[d] = True
                with torch.no_grad():
                    q_weights[present_mask] = q_weights[present_mask] * torch.exp(eta_dro * dom_losses[present_mask])
                    q_weights = q_weights / q_weights.sum()
                loss = (q_weights * dom_losses).sum()
            else:
                loss = losses.mean()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
            opt.step()
        sched.step()

    model.eval()
    with torch.no_grad():
        logits, z_te = model(
            torch.from_numpy(te_ids).to(device),
            torch.from_numpy(te_vals).to(device),
            torch.from_numpy(te_pad).to(device),
        )
        return torch.sigmoid(logits).cpu().numpy(), z_te.cpu().numpy()


def fit_meta_probs_v2(df_tr, y_tr, df_te):
    M_tr, M_te, _ = make_meta_features(df_tr, df_te)
    clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000, random_state=42).fit(M_tr, y_tr)
    return clf.predict_proba(M_te)[:, 1]


def eval_fold_v2(
    tr_idx, te_idx, str_ids, str_vals, str_pad, meta_strict, y_strict,
    n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device, pretrained_state,
    seeds, epochs_ft, inner_mode="lab", run_groupdro=True
):
    df_tr = meta_strict.iloc[tr_idx]
    df_te = meta_strict.iloc[te_idx]
    p_m = fit_meta_probs_v2(df_tr, y_strict[tr_idx], df_te)

    # Lab- or Prod-grouped inner OOF for stacking
    groups_in, _ = choose_inner_groups(df_tr, y_strict[tr_idx], inner_mode=inner_mode)
    n_u = len(np.unique(groups_in))
    n_min_cls = int(min((y_strict[tr_idx] == 0).sum(), (y_strict[tr_idx] == 1).sum()))
    n_in = min(4, n_u, n_min_cls)
    oof_m_in = np.full(len(tr_idx), np.nan)
    oof_bio_in = np.full(len(tr_idx), np.nan)
    if n_in >= 2:
        sgkf_in = StratifiedGroupKFold(n_splits=n_in)
        for itr, iva in sgkf_in.split(str_ids[tr_idx], y_strict[tr_idx], groups_in):
            if len(np.unique(y_strict[tr_idx][itr])) < 2:
                continue
            g_itr, g_iva = tr_idx[itr], tr_idx[iva]
            oof_m_in[iva] = fit_meta_probs_v2(meta_strict.iloc[g_itr], y_strict[g_itr], meta_strict.iloc[g_iva])
            p_in, _ = train_eval_nn_v2(
                str_ids[g_itr], str_vals[g_itr], str_pad[g_itr], y_strict[g_itr],
                meta_strict.iloc[g_itr]["lab_group"].to_numpy(),
                str_ids[g_iva], str_vals[g_iva], str_pad[g_iva],
                n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device,
                pretrained_state=pretrained_state, use_groupdro=run_groupdro,
                seed=42, epochs=max(25, epochs_ft - 10),
            )
            oof_bio_in[iva] = p_in

    v_in = (~np.isnan(oof_m_in)) & (~np.isnan(oof_bio_in))
    labs_tr = df_tr["lab_group"].to_numpy()

    model_keys = ["SetTrans_Scratch", "SetTrans_DairyPre_ERM"]
    if run_groupdro:
        model_keys += ["SetTrans_DairyPre_GroupDRO", "Combined_SetTrans_DairyPre_GroupDRO_Meta"]
    else:
        model_keys += ["Combined_SetTrans_DairyPre_ERM_Meta"]

    fold_out = {m: [] for m in model_keys}
    z_e0, z_d0 = None, None
    for s_idx, seed in enumerate(seeds):
        p_scr, _ = train_eval_nn_v2(
            str_ids[tr_idx], str_vals[tr_idx], str_pad[tr_idx], y_strict[tr_idx], labs_tr,
            str_ids[te_idx], str_vals[te_idx], str_pad[te_idx],
            n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device,
            pretrained_state=None, use_groupdro=False, seed=seed, epochs=epochs_ft,
        )
        p_erm, z_e = train_eval_nn_v2(
            str_ids[tr_idx], str_vals[tr_idx], str_pad[tr_idx], y_strict[tr_idx], labs_tr,
            str_ids[te_idx], str_vals[te_idx], str_pad[te_idx],
            n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device,
            pretrained_state=pretrained_state, use_groupdro=False, seed=seed, epochs=epochs_ft,
        )
        fold_out["SetTrans_Scratch"].append(p_scr)
        fold_out["SetTrans_DairyPre_ERM"].append(p_erm)
        if s_idx == 0:
            z_e0 = z_e

        if run_groupdro:
            p_dro, z_d = train_eval_nn_v2(
                str_ids[tr_idx], str_vals[tr_idx], str_pad[tr_idx], y_strict[tr_idx], labs_tr,
                str_ids[te_idx], str_vals[te_idx], str_pad[te_idx],
                n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device,
                pretrained_state=pretrained_state, use_groupdro=True, seed=seed, epochs=epochs_ft,
            )
            fold_out["SetTrans_DairyPre_GroupDRO"].append(p_dro)
            if s_idx == 0:
                z_d0 = z_d
            p_bio_comb = p_dro
            comb_key = "Combined_SetTrans_DairyPre_GroupDRO_Meta"
        else:
            p_bio_comb = p_erm
            comb_key = "Combined_SetTrans_DairyPre_ERM_Meta"

        if v_in.sum() >= 10 and len(np.unique(y_strict[tr_idx][v_in])) == 2:
            S_tr = np.column_stack([clip_logit(oof_m_in[v_in]), clip_logit(oof_bio_in[v_in])])
            S_te = np.column_stack([clip_logit(p_m), clip_logit(p_bio_comb)])
            st_clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000, random_state=42).fit(S_tr, y_strict[tr_idx][v_in])
            fold_out[comb_key].append(st_clf.predict_proba(S_te)[:, 1])
        else:
            fold_out[comb_key].append(0.5 * p_m + 0.5 * p_bio_comb)

    return p_m, fold_out, z_e0, z_d0


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=r"h:\Amin_gouda\ai_discussion\metadata_samples")
    ap.add_argument("--out-dir", type=str, default=r"h:\Amin_gouda\results_v3")
    ap.add_argument("--p1-dir", type=str, default=None)
    ap.add_argument("--v1-results-dir", type=str, default=r"h:\Amin_gouda\results")
    ap.add_argument("--epochs-pretrain", type=int, default=60)
    ap.add_argument("--epochs-ft", type=int, default=45)
    ap.add_argument("--n-boot", type=int, default=10000)
    args = ap.parse_args()

    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[Phase2 v3] Running on device={device} | out_dir={out_dir}")

    (
        meta_strict, X_strict, y_strict, meta_fac, X_fac, X_pretrain,
        kept_sgbs, sgb_genus_ids, n_genera, kofam_emb, kstats,
    ) = load_dairy_cfmd_and_kofam(data_dir, out_dir, Path(args.v1_results_dir))
    n_sgbs = len(kept_sgbs)

    pre_ids, pre_vals, pre_pad = pack_set_tokens(X_pretrain, max_tokens=128)
    str_ids, str_vals, str_pad = pack_set_tokens(X_strict, max_tokens=128)

    print("[Phase2 v3] Self-supervised masked-token-ID + abundance dairy-only pretraining...", flush=True)
    pretrained_state = pretrain_masked_id_dairy(
        pre_ids, pre_vals, pre_pad, n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device,
        epochs=args.epochs_pretrain, seed=42,
    )
    torch.save(pretrained_state, out_dir / "set_transformer_dairy_v3.pt")

    seeds = [42, 123, 456]
    summary_rows = []
    delta_rows = []

    def record_tier(tier_name, mask, df_ref, y_ref, meta_probs, seed_preds_dict, delta_metric="pooled", is_multi_lab=True):
        idx = np.where(mask)[0]
        if len(idx) == 0:
            return
        df_sub = df_ref.iloc[idx].reset_index(drop=True)
        y_sub = y_ref[idx]
        if len(np.unique(y_sub)) < 2:
            return
        ens_map = {}
        for mname, seed_arrs in seed_preds_dict.items():
            mean_p = np.mean(np.vstack(seed_arrs), axis=0)
            ens_map[mname] = mean_p
            p_sub = mean_p[idx]
            v = ~np.isnan(p_sub)
            if v.sum() > 5 and len(np.unique(y_sub[v])) == 2:
                aucs = [fast_auroc(y_sub[v], sp[idx][v]) for sp in seed_arrs]
                ws_ens, _, n_mix, _ = stratified_within_study_auroc(y_sub[v], p_sub[v], df_sub.iloc[v]["dataset_name"].to_numpy())
                summary_rows.append({
                    "tier": tier_name,
                    "model": mname,
                    "n": int(v.sum()),
                    "n_products": int(df_sub.iloc[v]["prod_key"].nunique()),
                    "auroc_ens": float(fast_auroc(y_sub[v], p_sub[v])),
                    "within_study_auroc_ens": ws_ens,
                    "n_mixed_studies": n_mix,
                    "auroc_mean_seed": float(np.mean(aucs)),
                    "auroc_std_seed": float(np.std(aucs)),
                    "auprc_ens": float(average_precision_score(y_sub[v], p_sub[v])),
                    "bal_acc_ens": float(balanced_accuracy_score(y_sub[v], (p_sub[v] >= 0.5).astype(int))),
                    "brier_ens": float(brier_score_loss(y_sub[v], p_sub[v])),
                    "meta_only_auroc": float(fast_auroc(y_sub[v], meta_probs[idx][v])),
                })

        bio_main = "SetTrans_DairyPre_GroupDRO" if is_multi_lab and "SetTrans_DairyPre_GroupDRO" in ens_map else "SetTrans_DairyPre_ERM"
        comb_main = "Combined_SetTrans_DairyPre_GroupDRO_Meta" if is_multi_lab and "Combined_SetTrans_DairyPre_GroupDRO_Meta" in ens_map else "Combined_SetTrans_DairyPre_ERM_Meta"
        pairs = [
            (f"{comb_main}_vs_Meta", comb_main, "__META__"),
            (f"{bio_main}_vs_Scratch", bio_main, "SetTrans_Scratch"),
            ("DairyPreERM_vs_Scratch", "SetTrans_DairyPre_ERM", "SetTrans_Scratch"),
        ]
        for cmp_name, ma, mb in pairs:
            if ma not in ens_map:
                continue
            pa_f = ens_map[ma][idx]
            pb_f = meta_probs[idx] if mb == "__META__" else ens_map[mb][idx]
            v = (~np.isnan(pa_f)) & (~np.isnan(pb_f))
            if v.sum() > 10 and len(np.unique(y_sub[v])) == 2:
                d = stratified_product_bootstrap_delta(
                    y_sub[v], pa_f[v], pb_f[v],
                    df_sub.iloc[v]["prod_key"].to_numpy(),
                    studies=df_sub.iloc[v]["dataset_name"].to_numpy(),
                    metric=delta_metric, n_boot=args.n_boot, seed=42,
                )
                d["tier"] = tier_name
                d["comparison"] = cmp_name
                d["delta_metric"] = delta_metric
                delta_rows.append(d)

    # --- 1. TIER 2B: Leave-Lab-Group-Out (17 clusters) ---
    print("[Phase2 v3] Running Tier 2B Leave-Lab-Group-Out (17 groups x 3 seeds)...", flush=True)
    lab_groups = sorted(meta_strict["lab_group"].unique())
    lgo_keys = ["SetTrans_Scratch", "SetTrans_DairyPre_ERM", "SetTrans_DairyPre_GroupDRO", "Combined_SetTrans_DairyPre_GroupDRO_Meta"]
    lgo_probs = {m: [np.full(len(y_strict), np.nan) for _ in seeds] for m in lgo_keys}
    lgo_meta = np.full(len(y_strict), np.nan)
    emb_erm = np.zeros((len(y_strict), 128), dtype=np.float32)
    emb_dro = np.zeros((len(y_strict), 128), dtype=np.float32)

    for gi, g in enumerate(lab_groups):
        te = np.where(meta_strict["lab_group"].to_numpy() == g)[0]
        tr = np.where(meta_strict["lab_group"].to_numpy() != g)[0]
        if len(np.unique(y_strict[tr])) < 2:
            continue
        p_m, fold_out, ze, zd = eval_fold_v2(
            tr, te, str_ids, str_vals, str_pad, meta_strict, y_strict,
            n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device, pretrained_state,
            seeds, args.epochs_ft, inner_mode="lab", run_groupdro=True,
        )
        lgo_meta[te] = p_m
        emb_erm[te] = ze
        emb_dro[te] = zd
        for m in lgo_keys:
            for si in range(len(seeds)):
                lgo_probs[m][si][te] = fold_out[m][si]
        print(f"  LGO [{gi+1}/{len(lab_groups)}] finished {g} (n_te={len(te)})", flush=True)

    record_tier("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", np.ones(len(y_strict), dtype=bool), meta_strict, y_strict, lgo_meta, lgo_probs, delta_metric="within_study", is_multi_lab=True)
    record_tier("Tier2B_LeaveLabGroupOut_Pooled", np.ones(len(y_strict), dtype=bool), meta_strict, y_strict, lgo_meta, lgo_probs, delta_metric="pooled", is_multi_lab=True)
    for ds in MIXED_STUDIES:
        record_tier(f"Tier2B_LeaveLabOut_in_{ds}", (meta_strict["dataset_name"] == ds).to_numpy(), meta_strict, y_strict, lgo_meta, lgo_probs, delta_metric="pooled", is_multi_lab=True)
    for tech in ["Uncooked", "Semicooked", "Cooked_curd", "Pasta_filata"]:
        record_tier(f"Tier3_LeaveLabOut_Tech_{tech}", (meta_strict["technology_of_production"] == tech).to_numpy(), meta_strict, y_strict, lgo_meta, lgo_probs, delta_metric="pooled", is_multi_lab=True)

    # --- 2. TIER 1A: Powered Mixed Studies (Single-Lab: skip redundant GroupDRO, run ERM & Scratch) ---
    print("[Phase2 v3] Running Tier 1A powered mixed studies (ERM vs Scratch)...", flush=True)
    for ds in POWERED_MIXED_STUDIES:
        ds_idx = np.where((meta_strict["dataset_name"] == ds).to_numpy())[0]
        y_s = y_strict[ds_idx]
        sgkf = StratifiedGroupKFold(n_splits=min(5, int(min(y_s.sum(), (1 - y_s).sum()))))
        t1_keys = ["SetTrans_Scratch", "SetTrans_DairyPre_ERM", "Combined_SetTrans_DairyPre_ERM_Meta"]
        sp_dict = {m: [np.full(len(ds_idx), np.nan) for _ in seeds] for m in t1_keys}
        m_oof = np.full(len(ds_idx), np.nan)
        for tr_l, te_l in sgkf.split(str_ids[ds_idx], y_s, meta_strict.iloc[ds_idx]["prod_key"]):
            if len(np.unique(y_s[tr_l])) < 2:
                continue
            p_m, fold_out, _, _ = eval_fold_v2(
                ds_idx[tr_l], ds_idx[te_l], str_ids, str_vals, str_pad, meta_strict, y_strict,
                n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device, pretrained_state,
                seeds, args.epochs_ft, inner_mode="prod", run_groupdro=False,
            )
            m_oof[te_l] = p_m
            for m in t1_keys:
                for si in range(len(seeds)):
                    sp_dict[m][si][te_l] = fold_out[m][si]
        record_tier(f"Tier1A_Mixed_{ds}", np.ones(len(ds_idx), dtype=bool), meta_strict.iloc[ds_idx].reset_index(drop=True), y_s, m_oof, sp_dict, delta_metric="pooled", is_multi_lab=False)

    # --- 3. TIER 1B: Bidirectional Cross-Lab Transfer ---
    print("[Phase2 v3] Running Tier 1B cross-lab transfer...", flush=True)
    unina_mask = (meta_strict["lab_group"] == "UNINA").to_numpy()
    non_unina_mixed = meta_strict["dataset_name"].isin(["WalshAM_2020", "WolfeBE_2014"]).to_numpy()
    unina_mixed = meta_strict["dataset_name"].isin(["UNINA_SM_2025", "DeFilippisF_xxxx", "MASTER_WP4_UNINA_1", "CM_UNINA_FFOOD"]).to_numpy()
    for tname, tr_m, te_m in [
        ("Tier1B_UNINA_to_NonUNINA_WithinStudy", unina_mask, non_unina_mixed),
        ("Tier1B_NonUNINA_to_UNINA_WithinStudy", ~unina_mask, unina_mixed),
    ]:
        tr_i, te_i = np.where(tr_m)[0], np.where(te_m)[0]
        p_m, fold_out, _, _ = eval_fold_v2(
            tr_i, te_i, str_ids, str_vals, str_pad, meta_strict, y_strict,
            n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device, pretrained_state,
            seeds, args.epochs_ft, inner_mode="lab", run_groupdro=True,
        )
        record_tier(tname, np.ones(len(te_i), dtype=bool), meta_strict.iloc[te_i].reset_index(drop=True), y_strict[te_i], p_m, fold_out, delta_metric="within_study", is_multi_lab=True)

    # --- 4. TIER 2A: Confound-Controlled Stratum ---
    print("[Phase2 v3] Running Tier 2A Selected Non-Cooked...", flush=True)
    str_mask = ((meta_strict["starter_culture"] == "Selected") & (meta_strict["technology_of_production"] != "Cooked_curd")).to_numpy()
    str_idx = np.where(str_mask)[0]
    y_str = y_strict[str_idx]
    for mode, inner_m in [("5Fold", "prod"), ("LeaveLabOut", "lab")]:
        sp_dict = {m: [np.full(len(str_idx), np.nan) for _ in seeds] for m in lgo_keys}
        m_oof = np.full(len(str_idx), np.nan)
        if mode == "5Fold":
            splits = StratifiedGroupKFold(n_splits=5).split(str_ids[str_idx], y_str, meta_strict.iloc[str_idx]["prod_key"])
        else:
            lgs = sorted(meta_strict.iloc[str_idx]["lab_group"].unique())
            lab_vals = meta_strict.iloc[str_idx]["lab_group"].to_numpy()
            splits = [(np.where(lab_vals != g)[0], np.where(lab_vals == g)[0]) for g in lgs]
        for tr_l, te_l in splits:
            if len(np.unique(y_str[tr_l])) < 2:
                continue
            p_m, fold_out, _, _ = eval_fold_v2(
                str_idx[tr_l], str_idx[te_l], str_ids, str_vals, str_pad, meta_strict, y_strict,
                n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device, pretrained_state,
                seeds, args.epochs_ft, inner_mode=inner_m, run_groupdro=True,
            )
            m_oof[te_l] = p_m
            for m in lgo_keys:
                for si in range(len(seeds)):
                    sp_dict[m][si][te_l] = fold_out[m][si]
        record_tier(f"Tier2A_SelectedNonCooked_{mode}", np.ones(len(str_idx), dtype=bool), meta_strict.iloc[str_idx].reset_index(drop=True), y_str, m_oof, sp_dict, delta_metric="within_study", is_multi_lab=True)

    # --- 5. Save LGO OOF & Paired Win-or-Concede vs Phase 1 v2 ---
    p2_oof = meta_strict[["dataset_name", "sample_id", "prod_key", "lab_group", "pasteurization"]].copy()
    p2_oof["y_raw"] = y_strict
    p2_oof["lgo_Gauge_Metadata"] = lgo_meta
    for m in lgo_keys:
        p2_oof[f"lgo_{m}"] = np.mean(np.vstack(lgo_probs[m]), axis=0)
    p2_oof.to_csv(out_dir / "phase2_v3_oof_lgo.csv", index=False)

    p1_root = Path(args.p1_dir) if args.p1_dir else out_dir
    p1_lgo_path = p1_root / "oof" / "oof_Tier2B_LGO.csv"
    if p1_lgo_path.exists():
        p1_df = pd.read_csv(p1_lgo_path)
        merged = p2_oof.merge(
            p1_df[["dataset_name", "sample_id", "Bio_CLR_LogReg", "Combined_Stack_CLR_Meta", "Combined_EqualLogit_CLR_Meta"]],
            on=["dataset_name", "sample_id"], how="inner",
        )
        assert len(merged) == len(p2_oof), f"Merge mismatch: {len(merged)} vs {len(p2_oof)}"
        for tname, metric_m in [
            ("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "within_study"),
            ("Tier2B_LeaveLabGroupOut_Pooled", "pooled"),
        ]:
            for cmp_name, col_a, col_b in [
                ("WinOrConcede_Bio_DairyPreGroupDRO_vs_Phase1CLR", "lgo_SetTrans_DairyPre_GroupDRO", "Bio_CLR_LogReg"),
                ("WinOrConcede_Bio_DairyPreERM_vs_Phase1CLR", "lgo_SetTrans_DairyPre_ERM", "Bio_CLR_LogReg"),
                ("WinOrConcede_Comb_DairyPreGroupDRO_vs_Phase1StackCLR", "lgo_Combined_SetTrans_DairyPre_GroupDRO_Meta", "Combined_Stack_CLR_Meta"),
                ("WinOrConcede_Comb_DairyPreGroupDRO_vs_Phase1EqualLogit", "lgo_Combined_SetTrans_DairyPre_GroupDRO_Meta", "Combined_EqualLogit_CLR_Meta"),
            ]:
                va, vb = merged[col_a].to_numpy(), merged[col_b].to_numpy()
                v = (~np.isnan(va)) & (~np.isnan(vb))
                d = stratified_product_bootstrap_delta(
                    merged["y_raw"].to_numpy()[v], va[v], vb[v],
                    merged["prod_key"].to_numpy()[v],
                    studies=merged["dataset_name"].to_numpy()[v],
                    metric=metric_m, n_boot=args.n_boot, seed=42,
                )
                d["tier"] = tname
                d["comparison"] = cmp_name
                d["delta_metric"] = metric_m
                delta_rows.append(d)

    # --- 6. Study-ID Leakage Probe on LGO Embeddings ---
    sgkf_probe = StratifiedGroupKFold(n_splits=5)
    st_labels = meta_strict["dataset_name"].to_numpy()
    st_counts = pd.Series(st_labels).value_counts()
    probe_n_classes = int(len(st_counts))
    probe_majority = float(st_counts.iloc[0] / len(st_labels))
    probe_acc_erm, probe_acc_dro = [], []
    probe_f1_erm, probe_f1_dro = [], []
    probe_bacc_erm, probe_bacc_dro = [], []
    uniq_st = sorted(st_counts.index.tolist())
    for itr, ite in sgkf_probe.split(emb_erm, st_labels, meta_strict["prod_key"]):
        if len(np.unique(st_labels[itr])) < 2:
            continue
        c1 = LogisticRegression(C=1.0, max_iter=1000).fit(emb_erm[itr], st_labels[itr])
        c2 = LogisticRegression(C=1.0, max_iter=1000).fit(emb_dro[itr], st_labels[itr])
        pr1 = c1.predict(emb_erm[ite])
        pr2 = c2.predict(emb_dro[ite])
        probe_acc_erm.append(float((pr1 == st_labels[ite]).mean()))
        probe_acc_dro.append(float((pr2 == st_labels[ite]).mean()))
        probe_f1_erm.append(float(f1_score(st_labels[ite], pr1, labels=uniq_st, average="macro", zero_division=0)))
        probe_f1_dro.append(float(f1_score(st_labels[ite], pr2, labels=uniq_st, average="macro", zero_division=0)))
        probe_bacc_erm.append(float(balanced_accuracy_score(st_labels[ite], pr1)))
        probe_bacc_dro.append(float(balanced_accuracy_score(st_labels[ite], pr2)))

    # --- 7. Fixed-Model Finite-Sample Split-Conformal Lab-Shift Check ---
    print("[Phase2 v3] Running fixed-model split-conformal lab-shift checks...", flush=True)
    conf_rows = []
    for sname, tr_cal_m, te_m, run_dro_c in [
        ("LabShift_UNINA_to_NonUNINA_All", unina_mask, ~unina_mask, True),
        ("LabShift_NonUNINA_to_UNINA_All", ~unina_mask, unina_mask, True),
    ]:
        tr_cal_df = meta_strict[tr_cal_m].copy()
        per_ma = {}
        for seed in [42, 43, 44]:
            tr_l, cal_l = stratified_product_split(tr_cal_df, y_strict[tr_cal_m], cal_frac=0.35, seed=seed)
            test_i = np.where(te_m)[0]
            eval_cat = np.concatenate([cal_l, test_i])
            p_m, fold_out, _, _ = eval_fold_v2(
                tr_l, eval_cat, str_ids, str_vals, str_pad, meta_strict, y_strict,
                n_sgbs, sgb_genus_ids, kofam_emb, n_genera, device, pretrained_state,
                [seed], args.epochs_ft, inner_mode="lab", run_groupdro=run_dro_c,
            )
            nc = len(cal_l)
            for mname in ["SetTrans_DairyPre_GroupDRO", "Combined_SetTrans_DairyPre_GroupDRO_Meta"]:
                p_arr = fold_out[mname][0]
                for alpha in [0.05, 0.10]:
                    rc = mondrian_conformal_exact(y_strict[cal_l], p_arr[:nc], y_strict[test_i], p_arr[nc:], alpha=alpha)
                    if rc:
                        per_ma.setdefault((mname, alpha), []).append(rc)
        for (mname, alpha), rlist in per_ma.items():
            agg = {"split": sname, "model": mname, "alpha": alpha, "nominal_cov": 1.0 - alpha, "n_seeds": len(rlist)}
            for k in ["n_cal_raw", "n_cal_past", "n_test", "cov_overall", "cov_raw", "cov_past", "mean_set_size", "abstain_rate", "singleton_rate", "empty_rate", "singleton_acc", "q1", "q0"]:
                vals = [r[k] for r in rlist if r[k] is not None and not np.isnan(r[k])]
                agg[k] = float(np.mean(vals)) if vals else np.nan
            agg["is_trivial_abstain"] = bool(agg["abstain_rate"] >= 0.95)
            conf_rows.append(agg)

    delta_df = pd.DataFrame(delta_rows)
    if len(delta_df) > 0:
        assert (delta_df["p_boot"] > 0.0).all()
        woc_idx = delta_df.index[delta_df["comparison"].str.startswith("WinOrConcede_") & (delta_df["delta_metric"] == "within_study")].tolist()
        delta_df["p_holm_winorconcede_ws"] = np.nan
        if woc_idx:
            delta_df.loc[woc_idx, "p_holm_winorconcede_ws"] = holm_adjust(delta_df.loc[woc_idx, "p_boot"].to_numpy())

    res_df = pd.DataFrame(summary_rows)
    conf_df = pd.DataFrame(conf_rows)
    res_df.to_csv(out_dir / "phase2_v3_summary.csv", index=False)
    conf_df.to_csv(out_dir / "phase2_v3_conformal.csv", index=False)
    delta_df.to_csv(out_dir / "phase2_v3_deltas.csv", index=False)

    out_json = {
        "device": str(device),
        "n_pretrain": int(len(X_pretrain)),
        "pretrain_pool": "dairy_only_disjoint",
        "vocab_selection": "strictly_X_pretrain_obs_ge_3_zero_strict_leakage",
        "n_kept_sgbs": int(len(kept_sgbs)),
        "kofam_matched_sgbs": int(kstats["kofam_matched_sgbs"]),
        "n_strict": int(len(y_strict)),
        "study_id_probe_n_classes": probe_n_classes,
        "study_id_probe_majority_baseline": probe_majority,
        "study_id_probe_acc_erm_mean": float(np.mean(probe_acc_erm)),
        "study_id_probe_acc_groupdro_mean": float(np.mean(probe_acc_dro)),
        "study_id_probe_macro_f1_erm_mean": float(np.mean(probe_f1_erm)),
        "study_id_probe_macro_f1_groupdro_mean": float(np.mean(probe_f1_dro)),
        "study_id_probe_bal_acc_erm_mean": float(np.mean(probe_bacc_erm)),
        "study_id_probe_bal_acc_groupdro_mean": float(np.mean(probe_bacc_dro)),
        "total_elapsed_sec": round(time.time() - t0, 2),
    }
    (out_dir / "phase2_v3_results.json").write_text(json.dumps(out_json, indent=2), encoding="utf-8")

    print("\n=== PHASE 2 v3 PAIRED WIN-OR-CONCEDE & ABLATIONS ===")
    if len(delta_df) > 0:
        print(delta_df[["tier", "comparison", "delta_metric", "auroc_b", "auroc_a", "delta_auroc", "ci_low", "ci_high", "p_boot"]].to_string(index=False))
    print(f"\n[Phase2 v3] Completed in {out_json['total_elapsed_sec']}s -> {out_dir}")


if __name__ == "__main__":
    main()
