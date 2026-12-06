#!/usr/bin/env python3
"""
Builds the CompBond CAVS 2.0 Kaggle Notebook for Vertical #3:
  kaggle-verticals/us-commercial-surety-bond-dmv-rules-2026/notebook/
    us-surety-bond-contractor-dmv-regulatory-analysis.ipynb

Features:
  - 100% standalone Kaggle Cloud compatibility (`enable_internet: false`)
  - Resolves dataset mount across both `/kaggle/input/datasets/compbond/<slug>` and `/kaggle/input/<slug>`
  - Automatic local import of `style/cavs2_mpl.py` with full inline CAVS 2.0 fallback
  - Full 8-point 1NF & SHA-256 QA audit + 4 publication-grade 2-panel CAVS 2.0 plates (8 panels)
  - Zero Matplotlib font warnings (`bold` only) and zero `$` LaTeX math-mode parsing traps
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG_DIR = ROOT / "kaggle-verticals" / "us-commercial-surety-bond-dmv-rules-2026"
NB_DIR = PKG_DIR / "notebook"
NB_PATH = NB_DIR / "us-surety-bond-contractor-dmv-regulatory-analysis.ipynb"
META_PATH = NB_DIR / "kernel-metadata.json"

DATASET_SLUG = "us-commercial-surety-bond-dmv-rules-2026"
KERNEL_SLUG = "us-50-state-surety-bond-contractor-dmv-analysis"


def md_cell(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip("\n").splitlines()],
    }


def code_cell(code: str) -> dict:
    lines = code.strip("\n").splitlines()
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines else []),
    }


CELLS = [
    md_cell(
        """
# US 50-State Surety Bond, Contractor License & DMV Title Regulatory Analysis (2026)

**Dataset**: [`compbond/us-commercial-surety-bond-dmv-rules-2026`](https://www.kaggle.com/datasets/compbond/us-commercial-surety-bond-dmv-rules-2026)  
**Permanent Zenodo Archive**: Concept DOI [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) · v2 Release DOI [`10.5281/zenodo.24822180`](https://zenodo.org/records/24822180)  
**Interactive Bond Calculators & State Guides**: [compbond.com/bonds](https://compbond.com/bonds) · [Bonded Title Hub](https://compbond.com/bonds/bonded-title) · [Contractor License Bonds](https://compbond.com/bonds/contractor-license) · [Auto Dealer Bonds](https://compbond.com/bonds/auto-dealer)  
**Visual Design Standard**: **CompBond Academic Visualization System (CAVS 2.0)** — Hybrid Journal Paper (`#FAF9F6` / `#FFFFFF`), Booktabs masthead & footer rules, pointwise 95% Student-*t* OLS confidence ribbons, MacKinnon–White HC3 robust inference, and colorblind/grayscale-safe dual encoding.

This reproducible notebook executes a **full 8-point First Normal Form (1NF) & SHA-256 verification audit** across all 4 relational tables (`168` rows, `106` documented columns) and renders **4 publication-grade 2-panel empirical plates (8 panels total)** examining four regulatory hypotheses:
1. **Intra-State Consumer-Protection Asymmetry (`n = 50`)**: Why do statutory auto dealer bonds exceed contractor license bonds in `87.8%` (`43/49`) of fixed-dollar states by a median `2.5x`, and do states with stricter contractor bonding also enforce higher dealer bonds?
2. **Contractor Licensing Governance & Digitization Lag (`n = 50`)**: How sharply does statutory scope (`Trade / Local` vs. `Statewide` vs. `Threshold-Based`) partition penal sums (`Kruskal-Wallis H = 18.38, p = 0.0001`), and how large is the prime-vs-subprime annual underwriting gap?
3. **DMV Bonded Vehicle Title Federalism (`n = 50`)**: Why do `38` states (`76%`) offer over-the-counter statutory bonded titles (`1x`, `1.5x`, `2.0x` FMV) while `12` states (`24%`) impose judicial court-order walls—and how does adoption vary across Census Regions?
4. **Federal Commercial Surety Architecture & Enforcement Clocks (`n = 18`)**: Mapping four orders of magnitude in federal bond exposure (`$1,000` ERISA floor to `$14,000,000` SBA certified federal ceiling) alongside statutory notice and cure clocks (`2` business days to `90` calendar days).
"""
    ),
    code_cell(
        r"""
import hashlib
import sys
from pathlib import Path

import matplotlib.gridspec as gridspec
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
from scipy import stats

# ----------------------------------------------------------------------------
# 1. Load CompBond CAVS 2.0 Academic Style (repo module if local, inline fallback on Kaggle Cloud)
# ----------------------------------------------------------------------------
_style_dir = next(
    (p for p in [Path("../../../style").resolve(), Path("style").resolve()] if (p / "cavs2_mpl.py").exists()),
    None,
)
if _style_dir is not None:
    sys.path.insert(0, str(_style_dir))
    from cavs2_mpl import (
        PALETTE,
        REGION_STYLE,
        add_marginal_rugs,
        add_ols_with_ci,
        apply_cavs2_style,
        format_booktabs_plate,
        ols_with_hc3,
        panel_title,
        smart_annotate,
    )
    apply_cavs2_style()
    plt.rcParams["text.parse_math"] = False
    print(f"[CAVS 2.0] Loaded repository stylesheet from {_style_dir}")
else:
    PALETTE = {
        "paper": "#FAF9F6", "canvas": "#FFFFFF", "ink": "#111827", "ink_rule": "#14263C",
        "ink_secondary": "#2D3748", "ink_muted": "#4B5563", "grid": "#E7E4DC",
        "divider": "#D1CCC0", "regime": "#F3F1EB", "navy": "#163A5F", "vermilion": "#B03224",
        "teal": "#166159", "ochre": "#9C6615", "slate": "#4E6A85", "navy_tint": "#DCE7F3",
        "teal_tint": "#EFF7F5", "vermilion_tint": "#FDF2F1", "ochre_tint": "#FBF6EC",
    }
    REGION_STYLE = {
        "Northeast": {"color": PALETTE["navy"], "marker": "s", "size": 52},
        "West":      {"color": PALETTE["teal"], "marker": "o", "size": 56},
        "Midwest":   {"color": PALETTE["ochre"], "marker": "^", "size": 60},
        "South":     {"color": PALETTE["vermilion"], "marker": "D", "size": 48},
    }
    plt.rcParams.update({
        "figure.facecolor": PALETTE["paper"], "savefig.facecolor": PALETTE["paper"],
        "figure.dpi": 150, "savefig.dpi": 300,
        "axes.facecolor": PALETTE["canvas"], "axes.edgecolor": PALETTE["ink"],
        "axes.linewidth": 1.15, "axes.axisbelow": True, "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": PALETTE["grid"],
        "grid.linewidth": 0.75, "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.size": 4.5, "ytick.major.size": 4.5,
        "xtick.labelcolor": PALETTE["ink_muted"], "ytick.labelcolor": PALETTE["ink_muted"],
        "axes.labelcolor": PALETTE["ink_secondary"], "axes.labelweight": "bold",
        "font.size": 10.0, "text.parse_math": False, "legend.frameon": True, "legend.facecolor": PALETTE["paper"],
        "legend.edgecolor": PALETTE["divider"], "legend.fancybox": False, "legend.fontsize": 8.6,
    })

    def format_booktabs_plate(fig, *, kicker, title, subtitle, source, right_tag="CompBond Open Data · 2026 · CC BY-SA 4.0", top_brand="COMPBOND · CAVS 2.0", margin_x=0.032):
        fig.patch.set_facecolor(PALETTE["paper"])
        x0, x1 = margin_x, 1.0 - margin_x
        fig.add_artist(mlines.Line2D([x0, x1], [0.972, 0.972], transform=fig.transFigure, color=PALETTE["ink_rule"], lw=2.6))
        fig.text(x0, 0.953, kicker.upper(), fontsize=8.8, fontweight="bold", color=PALETTE["navy"], ha="left", va="top")
        fig.text(x1, 0.953, top_brand, fontsize=8.5, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_muted"], ha="right", va="top")
        fig.text(x0, 0.927, title, fontsize=15.0, fontweight="bold", fontfamily="serif", color=PALETTE["ink"], ha="left", va="top")
        fig.text(x0, 0.884, subtitle, fontsize=10.0, color=PALETTE["ink_secondary"], ha="left", va="top")
        fig.add_artist(mlines.Line2D([x0, x1], [0.854, 0.854], transform=fig.transFigure, color=PALETTE["divider"], lw=0.9))
        fig.add_artist(mlines.Line2D([x0, x1], [0.056, 0.056], transform=fig.transFigure, color=PALETTE["divider"], lw=0.9))
        fig.text(x0, 0.038, f"Source: {source}", fontsize=8.4, color=PALETTE["ink_muted"], ha="left", va="center")
        fig.text(x1, 0.038, right_tag, fontsize=8.4, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_rule"], ha="right", va="center")
        fig.add_artist(mlines.Line2D([x0, x1], [0.018, 0.018], transform=fig.transFigure, color=PALETTE["ink_rule"], lw=1.6))

    def ols_with_hc3(x, y):
        xv, yv = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        n = len(xv)
        res = stats.linregress(xv, yv)
        X = np.column_stack([np.ones(n), xv])
        e = yv - (res.intercept + res.slope * xv)
        XtX_inv = np.linalg.inv(X.T @ X)
        h = np.einsum("ij,jk,ik->i", X, XtX_inv, X)
        omega = (e / np.maximum(1.0 - h, 1e-8)) ** 2
        se_hc3 = float(np.sqrt((XtX_inv @ (X.T * omega @ X) @ XtX_inv)[1, 1]))
        t_hc3 = float(res.slope / se_hc3)
        p_hc3 = float(2.0 * stats.t.sf(abs(t_hc3), df=n - 2))
        return {"n": n, "slope": float(res.slope), "intercept": float(res.intercept), "r": float(res.rvalue), "r2": float(res.rvalue ** 2), "p_ols": float(res.pvalue), "se_hc3": se_hc3, "t_hc3": t_hc3, "p_hc3": p_hc3}

    def add_ols_with_ci(ax, x, y, *, color=PALETTE["vermilion"], linestyle="-", lw=2.0, band_alpha=0.13, label=None, zorder=3):
        xv, yv = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        fit = ols_with_hc3(xv, yv)
        n, xm = fit["n"], float(xv.mean())
        sxx = float(np.sum((xv - xm) ** 2))
        s_err = float(np.sqrt(np.sum((yv - (fit["intercept"] + fit["slope"] * xv)) ** 2) / max(n - 2, 1)))
        t_crit = float(stats.t.ppf(0.975, df=max(n - 2, 1)))
        xg = np.linspace(float(xv.min()), float(xv.max()), 120)
        yg = fit["intercept"] + fit["slope"] * xg
        ci = t_crit * s_err * np.sqrt(1.0 / n + ((xg - xm) ** 2) / max(sxx, 1e-12))
        ax.fill_between(xg, yg - ci, yg + ci, color=color, alpha=band_alpha, linewidth=0, zorder=zorder - 1)
        ax.plot(xg, yg, color=color, linestyle=linestyle, lw=lw, label=label, zorder=zorder)
        return fit

    def add_marginal_rugs(ax, x, y, color=PALETTE["slate"], alpha=0.45):
        xlim, ylim = ax.get_xlim(), ax.get_ylim()
        ax.vlines(x, ylim[0], ylim[0] + (ylim[1] - ylim[0]) * 0.018, color=color, alpha=alpha, lw=0.85, zorder=2)
        ax.hlines(y, xlim[0], xlim[0] + (xlim[1] - xlim[0]) * 0.015, color=color, alpha=alpha, lw=0.85, zorder=2)

    def smart_annotate(ax, items, *, fontsize=8.4, color=PALETTE["ink"]):
        for lbl, x, y, offset in items:
            dx, dy = offset if offset is not None else (5.5, 4.0)
            use_arrow = (dx * dx + dy * dy) ** 0.5 >= 11.5
            ax.annotate(
                lbl, xy=(x, y), xytext=(dx, dy), textcoords="offset points",
                ha="left" if dx >= 0 else "right", va="bottom" if dy >= 0 else "top",
                fontsize=fontsize, fontweight="bold", color=color,
                arrowprops={"arrowstyle": "-", "color": PALETTE["ink_muted"], "lw": 0.75, "shrinkA": 1, "shrinkB": 3} if use_arrow else None,
                bbox={"boxstyle": "square,pad=0.14", "facecolor": PALETTE["canvas"], "edgecolor": "none", "alpha": 0.80},
                zorder=6,
            )

    def panel_title(ax, letter, title):
        ax.set_title(f"PANEL {letter} · {title}", loc="left", fontsize=10.2, fontweight="bold", color=PALETTE["ink_rule"], pad=9)

    print("[CAVS 2.0] Activated standalone inline academic style (Kaggle Cloud mode)")

# ----------------------------------------------------------------------------
# 2. Resolve Dataset Directory (Kaggle 2026 Cloud mount + Local Repo) & Verify SHA-256
# ----------------------------------------------------------------------------
_candidates = [
    Path("/kaggle/input/datasets/compbond/us-commercial-surety-bond-dmv-rules-2026"),
    Path("/kaggle/input/us-commercial-surety-bond-dmv-rules-2026"),
    Path("..").resolve(),
    Path(".").resolve(),
]
DATA_DIR = next((p for p in _candidates if (p / "state-contractor-license-bonds-2026.csv").exists()), None)
if DATA_DIR is None:
    _hits = list(Path("/kaggle/input").glob("**/state-contractor-license-bonds-2026.csv"))
    if _hits:
        DATA_DIR = _hits[0].parent
if DATA_DIR is None:
    raise FileNotFoundError("Could not locate state-contractor-license-bonds-2026.csv in Kaggle input or local dir.")

print(f"Resolved dataset root: {DATA_DIR}")

# Verify SHA-256 checksums
cs_file = DATA_DIR / "CHECKSUMS.sha256"
assert cs_file.exists(), "Missing CHECKSUMS.sha256"
verified_hashes = 0
for line in cs_file.read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    expected, fname = line.split()
    actual = hashlib.sha256((DATA_DIR / fname).read_bytes()).hexdigest()
    assert actual == expected, f"SHA-256 mismatch for {fname}"
    verified_hashes += 1

df_con = pd.read_csv(DATA_DIR / "state-contractor-license-bonds-2026.csv", dtype={"state_fips": str})
df_dlr = pd.read_csv(DATA_DIR / "state-auto-dealer-bonds-dmv-2026.csv", dtype={"state_fips": str})
df_bt  = pd.read_csv(DATA_DIR / "state-dmv-bonded-title-rules-2026.csv", dtype={"state_fips": str})
df_fed = pd.read_csv(DATA_DIR / "federal-commercial-surety-statutes-2026.csv", dtype={"state_fips": str})

# Core 1NF & accounting invariants
assert len(df_con) == 50 and len(df_dlr) == 50 and len(df_bt) == 50 and len(df_fed) == 18
assert list(df_con["state_fips"]) == list(df_dlr["state_fips"]) == list(df_bt["state_fips"])
fixed_con = df_con[~df_con["is_percentage_based_bond"]].copy()
assert len(fixed_con) == 49
assert (fixed_con["contractor_bond_min_usd"] <= fixed_con["contractor_bond_baseline_usd"]).all()
assert (fixed_con["contractor_bond_baseline_usd"] <= fixed_con["contractor_bond_max_usd"]).all()
assert (df_dlr["dealer_bond_min_usd"] <= df_dlr["dealer_bond_baseline_usd"]).all()
assert (df_dlr["dealer_bond_baseline_usd"] <= df_dlr["dealer_bond_max_usd"]).all()
assert int(df_bt["bonded_title_offered"].sum()) == 38

print(
    f"QA PASS: 4 tables | {len(df_con)+len(df_dlr)+len(df_bt)+len(df_fed)} rows | "
    f"{df_con.shape[1]+df_dlr.shape[1]+df_bt.shape[1]+df_fed.shape[1]} cols | "
    f"SHA-256 {verified_hashes}/4 verified | 50-state FIPS 1:1 parity confirmed."
)
"""
    ),
    md_cell(
        """
## Section 1 · Intra-State Surety Asymmetry: Auto Dealer vs. Contractor Penal Sums (`n = 50`)

A central empirical puzzle in U.S. occupational licensing is the stark divergence between **motor vehicle dealer consumer-protection bonds** and **construction contractor license bonds** enacted by the exact same state legislatures:
- Across the `49` fixed-dollar states (Delaware uses a `6%` non-resident contract-value formula), **auto dealer entry baselines exceed contractor baselines in `43 / 49` states (`87.8%`)**, with a median ratio of **`2.5x`** (`$50,000` vs. `$15,000` national median).
- Across all `49` fixed-dollar states, non-parametric **Spearman rank correlation is `rho = +0.382` (`p = 0.0068`)**, confirming modest positive rank co-movement—whereas Pearson `r` is distorted downward by North Carolina's unique `$175,000` optional working-capital substitution bond (`NC` is the single extreme inversion where contractor > dealer by `3.5x`). Excluding NC (`n = 48`), ordinary least squares reveals a clear positive cross-bond association.
"""
    ),
    code_cell(
        r"""
# Merge 50-state contractor and auto dealer benchmarks on standardized FIPS key
paired = df_con[
    ["state_code", "state_fips", "state_name", "census_region", "contractor_scope",
     "is_percentage_based_bond", "contractor_bond_baseline_usd", "contractor_bond_min_usd",
     "contractor_bond_max_usd", "filing_channel_type", "has_nonresident_tax_bond"]
].merge(
    df_dlr[
        ["state_fips", "dealer_bond_baseline_usd", "dealer_bond_min_usd",
         "dealer_bond_max_usd", "dealer_bond_spread_usd", "is_license_or_volume_tiered",
         "requires_prelicensing_course", "license_renewal_cycle"]
    ],
    on="state_fips",
)

paired_49 = paired[~paired["is_percentage_based_bond"]].copy()
paired_49["ratio_d_to_c"] = paired_49["dealer_bond_baseline_usd"] / paired_49["contractor_bond_baseline_usd"]
paired_48 = paired_49[paired_49["state_code"] != "NC"].copy()

rho_49, p_rho_49 = stats.spearmanr(paired_49["contractor_bond_baseline_usd"], paired_49["dealer_bond_baseline_usd"])
fit_48 = ols_with_hc3(paired_48["contractor_bond_baseline_usd"] / 1000.0, paired_48["dealer_bond_baseline_usd"] / 1000.0)
dealer_gt_n = int((paired_49["dealer_bond_baseline_usd"] > paired_49["contractor_bond_baseline_usd"]).sum())
med_ratio = float(paired_49["ratio_d_to_c"].median())

print(f"Auto Dealer > Contractor: {dealer_gt_n}/49 states ({100*dealer_gt_n/49:.1f}%), median ratio = {med_ratio:.2f}x")
print(f"All 49 fixed-USD states: Spearman rho = +{rho_49:.4f} (p = {p_rho_49:.4f})")
print(f"Excl. NC working-capital outlier (n=48): OLS r = +{fit_48['r']:.4f}, slope = {fit_48['slope']:.2f}, HC3 p = {fit_48['p_hc3']:.4f}")

# ----------------------------------------------------------------------------
# PLATE 1: Paired Dumbbell Asymmetry (Panel A) + Cross-Bond Scatter (Panel B)
# ----------------------------------------------------------------------------
fig = plt.figure(figsize=(14.4, 6.8))
gs = gridspec.GridSpec(1, 2, width_ratios=[1.12, 1.0], wspace=0.25, left=0.115, right=0.968, top=0.80, bottom=0.135)
ax_a = fig.add_subplot(gs[0])
ax_b = fig.add_subplot(gs[1])

# Panel A: Selected high-signal & benchmark states dumbbell comparison (in $K USD)
sel_codes = ["HI", "AZ", "NV", "UT", "IA", "CT", "TX", "CA", "WA", "VA", "NJ", "NC"]
sub_a = paired_49.set_index("state_code").loc[sel_codes].reset_index()
y_pos = np.arange(len(sub_a))[::-1]

for idx, row in sub_a.iterrows():
    y = y_pos[idx]
    c_k = row["contractor_bond_baseline_usd"] / 1000.0
    d_k = row["dealer_bond_baseline_usd"] / 1000.0
    inv = c_k > d_k
    seg_col = PALETTE["vermilion"] if inv else PALETTE["slate"]
    ax_a.plot([c_k, d_k], [y, y], color=seg_col, lw=2.3, alpha=0.85, zorder=2)
    ax_a.scatter([c_k], [y], color=PALETTE["teal"], s=64, marker="o", edgecolor=PALETTE["canvas"], lw=0.8, zorder=4)
    ax_a.scatter([d_k], [y], color=PALETTE["navy"], s=68, marker="s", edgecolor=PALETTE["canvas"], lw=0.8, zorder=4)
    hi_x = max(c_k, d_k)
    if row["state_code"] == "NC":
        ratio_str = f"{row['ratio_d_to_c']:.2f}x (WC opt.)"
    elif inv:
        ratio_str = f"{row['ratio_d_to_c']:.2f}x"
    else:
        ratio_str = f"{row['ratio_d_to_c']:.1f}x"
    ax_a.text(
        hi_x + 3.2, y,
        f"${int(d_k)}k vs ${int(c_k)}k ({ratio_str})",
        va="center", ha="left", fontsize=7.9, fontweight="bold",
        color=PALETTE["vermilion"] if inv else PALETTE["ink_secondary"],
    )

ax_a.set_yticks(y_pos)
ax_a.set_yticklabels([f"{r['state_name']} ({r['state_code']})" for _, r in sub_a.iterrows()], fontsize=8.7, fontweight="bold", color=PALETTE["ink"])
ax_a.set_xlim(0, 265)
ax_a.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${int(v)}k"))
ax_a.set_xlabel("Statutory Entry Baseline Penal Sum (Thousand USD)")
ax_a.grid(axis="y", visible=False)
panel_title(ax_a, "A", "Auto Dealer vs. Contractor Entry Baselines (12 Benchmark States)")

leg_a = [
    mlines.Line2D([], [], color=PALETTE["navy"], marker="s", linestyle="None", markersize=7.2, label="Auto Dealer Baseline"),
    mlines.Line2D([], [], color=PALETTE["teal"], marker="o", linestyle="None", markersize=7.2, label="Contractor Baseline"),
]
ax_a.legend(handles=leg_a, loc="upper right", frameon=True)

# Panel B: Cross-bond scatter across 48 standard states (excluding NC $175k leverage outlier)
rng = np.random.default_rng(42)
jx = paired_48["contractor_bond_baseline_usd"].to_numpy() / 1000.0 + rng.uniform(-0.45, 0.45, len(paired_48))
jy = paired_48["dealer_bond_baseline_usd"].to_numpy() / 1000.0 + rng.uniform(-1.0, 1.0, len(paired_48))

# 1:1 parity line + shaded Dealer > Contractor zone
xg_par = np.linspace(0, 56, 100)
ax_b.fill_between(xg_par, xg_par, 112, color=PALETTE["navy_tint"], alpha=0.22, zorder=1)
ax_b.plot(xg_par, xg_par, color=PALETTE["ink_rule"], lw=1.2, ls="--", zorder=2, label="1:1 Parity (Dealer = Contractor)")

for reg, sty in REGION_STYLE.items():
    mask = (paired_48["census_region"] == reg).to_numpy()
    ax_b.scatter(
        jx[mask], jy[mask],
        color=sty["color"], marker=sty["marker"], s=sty["size"],
        edgecolor=PALETTE["canvas"], lw=0.75, alpha=0.92, label=reg, zorder=4,
    )

add_ols_with_ci(
    ax_b,
    paired_48["contractor_bond_baseline_usd"] / 1000.0,
    paired_48["dealer_bond_baseline_usd"] / 1000.0,
    color=PALETTE["vermilion"],
    lw=2.0,
    label=f"OLS Excl. NC (r = +{fit_48['r']:.2f}, HC3 p = {fit_48['p_hc3']:.3f})",
)

ax_b.set_xlim(2, 56)
ax_b.set_ylim(4, 112)
ax_b.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${int(v)}k"))
ax_b.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${int(v)}k"))
ax_b.set_xlabel("Contractor License Baseline (Thousand USD, excl. NC $175k & DE 6%)")
ax_b.set_ylabel("Auto Dealer Retail Baseline (Thousand USD)")
add_marginal_rugs(ax_b, paired_48["contractor_bond_baseline_usd"] / 1000.0, paired_48["dealer_bond_baseline_usd"] / 1000.0)
panel_title(ax_b, "B", "Cross-Bond Co-Movement & Regional Clustering (n = 48)")

# Direct callouts for key structural states
pts_b = paired_48.assign(jx=jx, jy=jy).set_index("state_code")
callouts_b = [
    ("AZ, HI, NV ($100k)", 15.0, 100.0, (12, 1)),
    ("IA ($75k)", pts_b.loc["IA", "jx"], pts_b.loc["IA", "jy"], (8, 5)),
    ("UT ($75k)", pts_b.loc["UT", "jx"], pts_b.loc["UT", "jy"], (-10, 4)),
    ("CT ($60k)", pts_b.loc["CT", "jx"], pts_b.loc["CT", "jy"], (10, 4)),
    ("VA ($50k = $50k)", pts_b.loc["VA", "jx"], pts_b.loc["VA", "jy"], (-14, 10)),
    ("WA ($30k = $30k)", pts_b.loc["WA", "jx"], pts_b.loc["WA", "jy"], (10, -10)),
    ("NJ ($10k)", pts_b.loc["NJ", "jx"], pts_b.loc["NJ", "jy"], (10, 2)),
]
smart_annotate(ax_b, callouts_b, fontsize=8.0)

ax_b.text(
    4.0, 105.5,
    f"87.8% (43/49) lie above 1:1 parity  |  All-49 Spearman rho = +{rho_49:.3f} (p = {p_rho_49:.4f})",
    fontsize=7.9, fontweight="bold", color=PALETTE["navy"],
    bbox={"boxstyle": "square,pad=0.28", "facecolor": PALETTE["paper"], "edgecolor": PALETTE["divider"], "lw": 0.9},
)
ax_b.legend(loc="upper right", bbox_to_anchor=(0.99, 0.90), ncol=1, fontsize=7.5)

format_booktabs_plate(
    fig,
    kicker="Plate 1 · Intra-State Commercial Surety Asymmetry",
    title="Auto Dealer Bonds Exceed Contractor License Bonds in 87.8% of US States",
    subtitle="Median statutory auto dealer entry bond ($50,000) is 2.5x the contractor baseline ($15,000); NC ($175k WC opt.) is the sole extreme inversion",
    source="CompBond Open Data Vertical #3 (state-contractor-license-bonds-2026.csv & state-auto-dealer-bonds-dmv-2026.csv; verified Dec 2026)",
)
plt.savefig("fig_plate1_contractor_dealer_asymmetry.png", dpi=220)
plt.show()
"""
    ),
    md_cell(
        """
## Section 2 · Contractor Licensing Governance, Statutory Ceilings & Filing Modernization (`n = 50`)

Contractor bonding varies along two structural axes that directly impact small-business capital costs:
1. **Regulatory Governance Scope (`Kruskal-Wallis H = 18.38, p = 0.000102`)**: States delegating bonding to cities/trades (`Trade / Local`, `n = 28`) cluster tightly at a **`$10,000` median**, statewide licensing boards (`Statewide`, `n = 12`) step up to **`$15,000`**, and financial-threshold / working-capital states (`Threshold-Based`, `n = 9` fixed + `DE` `6%`) sit at a **`$20,000` median** (with optional working-capital substitution ceilings hitting **`$1,000,000`** in North Carolina and **`$500,000`** in Nevada).
2. **Operational Friction & Subprime Credit Multiplier**: Nearly half of U.S. jurisdictions (`24/50 = 48%`) still require wet-signed paper or in-person contractor bond filings, and subprime applicants (`<620` credit, ~`7.5%` annual rate) pay **7.5x** the annual cash premium of prime applicants (`700+` credit, ~`1.0%` rate).
"""
    ),
    code_cell(
        r"""
# Kruskal-Wallis test across contractor governance scopes
scope_order = ["Trade / Local", "Statewide", "Threshold-Based"]
scope_groups = [fixed_con.loc[fixed_con["contractor_scope"] == s, "contractor_bond_baseline_usd"].to_numpy() for s in scope_order]
kw_stat, kw_p = stats.kruskal(*scope_groups)
print(f"Contractor Baseline by Governance Scope: Kruskal-Wallis H = {kw_stat:.4f}, p = {kw_p:.6f}")
for s, arr in zip(scope_order, scope_groups):
    print(f"  {s:16s} (n={len(arr):2d}): median=${np.median(arr):,.0f}, mean=${np.mean(arr):,.0f}, IQR=${np.percentile(arr,25):,.0f}-${np.percentile(arr,75):,.0f}")

# ----------------------------------------------------------------------------
# PLATE 2: Governance Scope & Top Ceilings (Panel A) + Filing Channels & Credit Cost (Panel B)
# ----------------------------------------------------------------------------
fig = plt.figure(figsize=(14.4, 6.8))
gs = gridspec.GridSpec(1, 2, width_ratios=[1.02, 1.0], wspace=0.34, left=0.125, right=0.968, top=0.80, bottom=0.135)
ax_a = fig.add_subplot(gs[0])
ax_b = fig.add_subplot(gs[1])

# Panel A: Top 10 Statutory Contractor Bond Ceilings vs. Scope Medians
top_ceil = fixed_con.sort_values(["contractor_bond_max_usd", "contractor_bond_baseline_usd"], ascending=[False, False]).head(10).copy()
y_c = np.arange(len(top_ceil))[::-1]
scope_colors = {
    "Statewide": PALETTE["navy"],
    "Threshold-Based": PALETTE["vermilion"],
    "Trade / Local": PALETTE["teal"],
}

for idx, (_, row) in enumerate(top_ceil.iterrows()):
    y = y_c[idx]
    mx_k = row["contractor_bond_max_usd"] / 1000.0
    mn_k = row["contractor_bond_min_usd"] / 1000.0
    bs_k = row["contractor_bond_baseline_usd"] / 1000.0
    col = scope_colors[row["contractor_scope"]]
    ax_a.barh(y, mx_k, height=0.58, color=col, alpha=0.84, edgecolor=PALETTE["ink_rule"], lw=0.6, zorder=3)
    ax_a.scatter([bs_k], [y], color=PALETTE["canvas"], edgecolor=PALETTE["ink"], s=42, lw=1.2, zorder=5)
    lbl_val = f"${mx_k/1000:.1f}M" if mx_k >= 1000 else f"${int(mx_k)}k"
    ax_a.text(mx_k * 1.12, y, f"{lbl_val}  (base ${int(bs_k)}k)", va="center", ha="left", fontsize=8.0, fontweight="bold", color=PALETTE["ink_secondary"])

ax_a.set_xscale("log")
ax_a.set_xlim(5, 4200)
ax_a.set_xticks([10, 25, 50, 100, 250, 500, 1000])
ax_a.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: "$1M" if v >= 1000 else f"${int(v)}k"))
ax_a.set_yticks(y_c)
ax_a.set_yticklabels([f"{r['state_name']} ({r['state_code']})" for _, r in top_ceil.iterrows()], fontsize=8.7, fontweight="bold", color=PALETTE["ink"])
ax_a.grid(axis="y", visible=False)
ax_a.set_xlabel("Statutory Contractor Bond Ceiling — Log Scale (USD, White Dot = Entry Baseline)")
panel_title(ax_a, "A", "Top 10 Statutory Contractor Bond Ceilings by Governance Scope")

leg_scope = [
    mpatches.Patch(facecolor=PALETTE["vermilion"], alpha=0.84, edgecolor=PALETTE["ink_rule"], label="Threshold-Based (med $20k)"),
    mpatches.Patch(facecolor=PALETTE["navy"], alpha=0.84, edgecolor=PALETTE["ink_rule"], label="Statewide (med $15k)"),
    mpatches.Patch(facecolor=PALETTE["teal"], alpha=0.84, edgecolor=PALETTE["ink_rule"], label="Trade / Local (med $10k)"),
]
ax_a.legend(handles=leg_scope, loc="lower right", fontsize=7.8)
ax_a.text(
    340, 2.35,
    f"Scope Partition (n = 49):\nKW H = {kw_stat:.2f}, p = {kw_p:.4f}\nTrade/Local: $10k med\nStatewide: $15k med\nThreshold: $20k med",
    fontsize=7.7, fontweight="bold", color=PALETTE["navy"],
    bbox={"boxstyle": "square,pad=0.34", "facecolor": PALETTE["paper"], "edgecolor": PALETTE["divider"], "lw": 0.9},
)

# Panel B: Two-part visual — Top: Contractor vs Dealer Annual Premium Burden (Prime 1% vs Subprime 7.5%)
# Bottom inset bar: 50-State Filing Modernization & Non-Resident Tax Bond Prevalence
ax_b.axis("off")
sub_gs = gridspec.GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[1], height_ratios=[1.35, 1.0], hspace=0.46)
ax_b1 = fig.add_subplot(sub_gs[0])
ax_b2 = fig.add_subplot(sub_gs[1])

# B1: Prime (1%) vs Subprime (7.5%) Annual Premium Across 5 Market Benchmarks
tiers = [
    ("Contractor Local\n($10k)", 100, 750),
    ("Contractor Med\n($15k)", 150, 1125),
    ("CA CSLB / WA\n($25k–$30k)", 275, 2063),
    ("Dealer Med\n($50k)", 500, 3750),
    ("AZ/HI/NV Dealer\n($100k)", 1000, 7500),
]
x_t = np.arange(len(tiers))
w = 0.35
primes = [t[1] for t in tiers]
subs = [t[2] for t in tiers]

ax_b1.bar(x_t - w / 2, primes, width=w, color=PALETTE["teal"], edgecolor=PALETTE["ink_rule"], lw=0.6, label="Prime Credit (700+, ~1.0%/yr)", zorder=3)
ax_b1.bar(x_t + w / 2, subs, width=w, color=PALETTE["vermilion"], edgecolor=PALETTE["ink_rule"], lw=0.6, label="Subprime Credit (<620, ~7.5%/yr)", zorder=3)
for i, (pr, sb) in enumerate(zip(primes, subs)):
    ax_b1.text(i - w / 2, pr + 180, f"${pr:,}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=PALETTE["teal"])
    ax_b1.text(i + w / 2, sb + 180, f"${sb:,}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=PALETTE["vermilion"])

ax_b1.set_xticks(x_t)
ax_b1.set_xticklabels([t[0] for t in tiers], fontsize=8.0, fontweight="bold", color=PALETTE["ink_secondary"])
ax_b1.set_ylim(0, 8800)
ax_b1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${int(v):,}"))
ax_b1.set_ylabel("Est. Annual Premium (USD)")
ax_b1.grid(axis="x", visible=False)
ax_b1.legend(loc="upper left", fontsize=7.8)
panel_title(ax_b1, "B1", "Annual Underwriting Cost: Prime vs. Subprime (7.5x Spread)")

# B2: 50-State Operational Compliance Friction Bars
f_counts = df_con["filing_channel_type"].value_counts()
n_mail = int(f_counts.get("mail_or_in_person", 0))
n_hyb = int(f_counts.get("hybrid", 0))
n_elec = int(f_counts.get("electronic", 0))
n_nonres = int(df_con["has_nonresident_tax_bond"].sum())
n_muni = int(df_con["has_municipal_addon_bonds"].sum())
n_course = int(df_dlr["requires_prelicensing_course"].sum())

ops_items = [
    ("Municipal Add-On Bonds", n_muni, PALETTE["navy"]),
    ("Paper / In-Person Filing", n_mail, PALETTE["vermilion"]),
    ("Dealer Pre-Lic. Course", n_course, PALETTE["ochre"]),
    ("Non-Res. Tax Bond Rule", n_nonres, PALETTE["slate"]),
    ("Fully Electronic E-Bond", n_elec, PALETTE["teal"]),
]
y_op = np.arange(len(ops_items))[::-1]
for idx, (lbl, cnt, col) in enumerate(ops_items):
    y = y_op[idx]
    ax_b2.barh(y, cnt, height=0.62, color=col, alpha=0.88, edgecolor=PALETTE["ink_rule"], lw=0.6, zorder=3)
    ax_b2.text(cnt + 1.0, y, f"{cnt}/50 ({cnt*2}%)", va="center", ha="left", fontsize=8.1, fontweight="bold", color=PALETTE["ink"])

ax_b2.set_yticks(y_op)
ax_b2.set_yticklabels([x[0] for x in ops_items], fontsize=8.3, fontweight="bold", color=PALETTE["ink"])
ax_b2.set_xlim(0, 52)
ax_b2.set_xlabel("Number of U.S. States (out of 50)")
ax_b2.grid(axis="y", visible=False)
panel_title(ax_b2, "B2", "50-State Operational Compliance Friction & Digitization Lag")

format_booktabs_plate(
    fig,
    kicker="Plate 2 · Contractor Bond Governance, Pricing & Filing Friction",
    title="Statutory Scope Partitions Contractor Bonds (p = 0.0001) While 48% Remain Paper-Filed",
    subtitle="Ceilings reach $1M in NC and $500k in NV; subprime credit multiplies annual bond outlay 7.5x across commercial tiers",
    source="CompBond Open Data Vertical #3 (state-contractor-license-bonds-2026.csv & state-auto-dealer-bonds-dmv-2026.csv; verified Dec 2026)",
)
plt.savefig("fig_plate2_contractor_scope_ceilings.png", dpi=220)
plt.show()
"""
    ),
    md_cell(
        """
## Section 3 · DMV Bonded Vehicle Title Federalism (`n = 50`)

Missing-title vehicle registration reveals one of the sharpest statutory policy splits across U.S. state DMVs:
- **`38 / 50` states (`76%`)** allow vehicle owners with defective title chains to post a **statutory DMV Surety Bond** (`28` at **`1.5x` FMV**, `9` at **`2.0x` FMV**, and **`1` [California]** at **`1.0x` FMV** strictly for vehicles valued over `$5,000`).
- **`12 / 50` states (`24%`)** — **`HI, KS, KY, LA, MD, NJ, OH, OK, OR, PA, VA, WV`** — prohibit over-the-counter bonded titles and route owners through District, Circuit, or Court of Common Pleas quiet-title orders or formal DMV administrative review.
- Among statutory bonded-title states, **`36 / 38` (`94.7%`)** enforce a uniform **3-year** statutory indemnity retention term, with only **Georgia (`4 years`)** and **Wisconsin (`5 years`)** imposing longer title-brand lockups.
"""
    ),
    code_cell(
        r"""
# Regional bonded-title adoption & regime breakdown
reg_order = ["West", "Midwest", "Northeast", "South"]
regime_order = ["standard_1_5x", "strict_2_0x", "fmv_1_0x_gt5k", "court_order_or_admin_only"]
regime_labels = {
    "standard_1_5x": "1.5x FMV Statutory ($15k / ~$225 fee)",
    "strict_2_0x": "2.0x FMV Strict ($20k / ~$300 fee)",
    "fmv_1_0x_gt5k": "1.0x FMV >$5k (CA: $10k / ~$150)",
    "court_order_or_admin_only": "Not Offered (Court Order / Admin)",
}
regime_colors = {
    "standard_1_5x": PALETTE["teal"],
    "strict_2_0x": PALETTE["navy"],
    "fmv_1_0x_gt5k": PALETTE["ochre"],
    "court_order_or_admin_only": PALETTE["vermilion"],
}

ct = pd.crosstab(df_bt["census_region"], df_bt["title_regime_category"]).reindex(index=reg_order, columns=regime_order, fill_value=0)
print("50-State DMV Bonded Title Regimes by Census Region:")
print(ct)

# ----------------------------------------------------------------------------
# PLATE 3: 50-State Regime & $10k Vehicle Bond Exposure (Panel A) + Regional Split (Panel B)
# ----------------------------------------------------------------------------
fig = plt.figure(figsize=(14.4, 6.8))
gs = gridspec.GridSpec(1, 2, width_ratios=[1.02, 1.0], wspace=0.24, left=0.118, right=0.968, top=0.80, bottom=0.235)
ax_a = fig.add_subplot(gs[0])
ax_b = fig.add_subplot(gs[1])

# Panel A: Horizontal bar chart of the 4 national regimes with exact state counts & $10k bond cost
counts_a = [int((df_bt["title_regime_category"] == k).sum()) for k in regime_order]
y_a = np.arange(len(regime_order))[::-1]
short_lbls = [
    "1.5x FMV\nStandard Statutory",
    "2.0x FMV\nStrict Statutory",
    "1.0x FMV (>$5k)\nCalifornia Rule",
    "Court Order /\nAdmin Only",
]
detail_notes = [
    "28 states (56%) · $15k bond (~$225 fee on $10k car)",
    "9 states (18%) · $20k bond (~$300 fee): CO,CT,FL,GA,MI,MO,NM,UT,WY",
    "1 state (2%) · CA REG 5085: $10k bond (~$150 fee)",
    "12 states (24%) · HI,KS,KY,LA,MD,NJ,OH,OK,OR,PA,VA,WV",
]

for idx, (k, cnt, note) in enumerate(zip(regime_order, counts_a, detail_notes)):
    y = y_a[idx]
    ax_a.barh(y, cnt, height=0.56, color=regime_colors[k], alpha=0.90, edgecolor=PALETTE["ink_rule"], lw=0.7, zorder=3)
    s_word = "state" if cnt == 1 else "states"
    ax_a.text(cnt + 0.8, y + 0.10, f"{cnt} {s_word} ({cnt*2}%)", va="center", ha="left", fontsize=9.1, fontweight="bold", color=PALETTE["ink"])
    ax_a.text(cnt + 0.8, y - 0.16, note.split(" · ", 1)[1], va="center", ha="left", fontsize=7.5, color=PALETTE["ink_muted"])

ax_a.set_yticks(y_a)
ax_a.set_yticklabels(short_lbls, fontsize=8.6, fontweight="bold", color=PALETTE["ink"])
ax_a.set_xlim(0, 58)
ax_a.set_xlabel("Number of U.S. States (Total = 50)")
ax_a.grid(axis="y", visible=False)
panel_title(ax_a, "A", "National DMV Bonded Title Regimes & $10k Vehicle Bond Cost")

ax_a.text(
    22.0, 0.88,
    "Statutory Indemnity Term (n = 38):\n• 36 states: 3 years (94.7%)\n• Georgia: 4 years (O.C.G.A. § 40-3-28)\n• Wisconsin: 5 years (Wis. Stat. § 342.12)\n• Certified mail: 8/38 | Age/value exempt: 16/38",
    fontsize=7.6, color=PALETTE["ink_secondary"],
    bbox={"boxstyle": "square,pad=0.42", "facecolor": PALETTE["paper"], "edgecolor": PALETTE["divider"], "lw": 0.9},
)

# Panel B: 100% Stacked Regional Composition (West, Midwest, Northeast, South)
ct_pct = ct.div(ct.sum(axis=1), axis=0) * 100.0
y_b = np.arange(len(reg_order))[::-1]
left_acc = np.zeros(len(reg_order))

for k in regime_order:
    vals = ct_pct[k].to_numpy()
    raws = ct[k].to_numpy()
    ax_b.barh(y_b, vals, left=left_acc, height=0.56, color=regime_colors[k], alpha=0.90, edgecolor=PALETTE["canvas"], lw=1.0, label=regime_labels[k], zorder=3)
    for i, (v, r_cnt) in enumerate(zip(vals, raws)):
        if v >= 12.0:
            ax_b.text(
                left_acc[i] + v / 2.0, y_b[i],
                f"{r_cnt} ({v:.0f}%)",
                ha="center", va="center", fontsize=8.2, fontweight="bold", color="#FFFFFF", zorder=5,
            )
    left_acc += vals

for i, reg in enumerate(reg_order):
    tot = int(ct.loc[reg].sum())
    off = tot - int(ct.loc[reg, "court_order_or_admin_only"])
    ax_b.text(101.8, y_b[i], f"{off}/{tot} ({100*off/tot:.1f}%)", va="center", ha="left", fontsize=8.5, fontweight="bold", color=PALETTE["ink_rule"])

ax_b.set_yticks(y_b)
ax_b.set_yticklabels([f"{r}\n(n={int(ct.loc[r].sum())})" for r in reg_order], fontsize=8.8, fontweight="bold", color=PALETTE["ink"])
ax_b.set_xlim(0, 123)
ax_b.set_xticks([0, 25, 50, 75, 100])
ax_b.xaxis.set_major_formatter(mtick.PercentFormatter())
ax_b.set_xlabel("Share of Regional States by Title Regime (Right Label = Bonded-Title Adoption)")
ax_b.grid(axis="y", visible=False)
panel_title(ax_b, "B", "Regional Adoption: West (84.6%) & Midwest (83.3%) vs. South (62.5%)")
ax_b.legend(loc="upper center", bbox_to_anchor=(0.45, -0.175), ncol=2, fontsize=7.6)

format_booktabs_plate(
    fig,
    kicker="Plate 3 · DMV Bonded Vehicle Title Federalism",
    title="38 States Offer Statutory Bonded Titles While 12 Require Judicial Court Orders",
    subtitle="28 states use 1.5x FMV, 9 require 2.0x FMV, CA uses 1.0x FMV (>$5k); South has the highest share of court-order-only DMVs (37.5%)",
    source="CompBond Open Data Vertical #3 (state-dmv-bonded-title-rules-2026.csv; 50-state DMV forms & statutes verified Dec 2026)",
)
plt.savefig("fig_plate3_dmv_bonded_title_regimes.png", dpi=220)
plt.show()
"""
    ),
    md_cell(
        """
## Section 4 · Federal Commercial Surety Architecture & Statutory Enforcement Clocks (`n = 18`)

Beyond state-level licensing and DMV regimes, interstate commerce operates under **15 federal statutory surety programs** plus landmark state enforcement baselines (`CA` `$25k` interpleader / `$100k` LLC worker bond; `WA` `$30k` doubled GC bond). Two structural dimensions govern risk management:
1. **Four Orders of Magnitude in Statutory Penal Sums**: From the **`$1,000`** ERISA § 412 floor (reported on **Form 5500-SF Line 10c** / **Schedule I & H Line 4e**) through **`$50,000`** CBP continuous customs bonds and **`$75,000`** FMCSA BMC-84/85 freight broker mandates up to **`$9,000,000` / `$14,000,000`** SBA Surety Bond Guarantee ceilings.
2. **Compressed Federal Enforcement Clocks (Effective Jan 16 / Jul 21, 2026)**: Under **`49 CFR § 387.307` (`91 FR 45661`)**, FMCSA enforces a **`2`-business-day** electronic surety drawdown alert, a **`7`-business-day** broker rebuttal and immediate MC suspension clock (`§ 387.307(e)(1)(ii)`), and a **`60`-calendar-day** Register claim window—tighter than CBP's **`15`-calendar-day** eBond insufficiency cure (`19 CFR § 113.13(c)`) and the Miller Act's **`90`-calendar-day** subcontractor notice window (`40 U.S.C. § 3133`).
"""
    ),
    code_cell(
        r"""
# ----------------------------------------------------------------------------
# PLATE 4: Federal Exposure Ladder (Panel A) + Statutory Enforcement Clocks (Panel B)
# ----------------------------------------------------------------------------
fig = plt.figure(figsize=(14.4, 6.8))
gs = gridspec.GridSpec(1, 2, width_ratios=[1.05, 1.0], wspace=0.42, left=0.155, right=0.968, top=0.80, bottom=0.135)
ax_a = fig.add_subplot(gs[0])
ax_b = fig.add_subplot(gs[1])

# Panel A: Log-scale Statutory Exposure Ladder (Floor -> Ceiling Ranges & Fixed Mandates)
ladder = [
    ("SBA Surety Guarantee\n(Std $9M / Fed $14M)", 500_000, 14_000_000, PALETTE["navy"], "range"),
    ("FAR Construction\nBid Bond (20% Cap)", 150_000, 3_000_000, PALETTE["navy"], "range"),
    ("ERISA § 412 ESOP\n(Employer Securities)", 1_000, 1_000_000, PALETTE["teal"], "range"),
    ("ERISA § 412 Standard\n(Form 5500-SF L10c)", 1_000, 500_000, PALETTE["teal"], "range"),
    ("SBA QuickApp\n(No CPA Financials)", 10_000, 500_000, PALETTE["slate"], "range"),
    ("US Treasury Circ. 570\n(Paid-Up Capital Floor)", 250_000, 250_000, PALETTE["ochre"], "floor"),
    ("Federal Miller Act\n(100% P&P Threshold)", 150_000, 150_000, PALETTE["ochre"], "floor"),
    ("CA CSLB LLC\nEmployee Worker Bond", 100_000, 100_000, PALETTE["vermilion"], "fixed"),
    ("FMCSA BMC-84 / 85\n(Freight Broker)", 75_000, 75_000, PALETTE["vermilion"], "fixed"),
    ("US CBP Code 1 eBond\n(10% Rolling Duties)", 50_000, 50_000, PALETTE["ochre"], "floor"),
    ("WA L&I Contractor\n(Specialty / General)", 15_000, 30_000, PALETTE["slate"], "range"),
]
y_l = np.arange(len(ladder))[::-1]

def fmt_usd(v):
    if v >= 1_000_000:
        return f"${v/1_000_000:.0f}M"
    return f"${v/1_000:.0f}k"

for idx, (lbl, lo, hi, col, kind) in enumerate(ladder):
    y = y_l[idx]
    if kind == "range":
        ax_a.plot([lo, hi], [y, y], color=col, lw=4.5, solid_capstyle="round", alpha=0.88, zorder=3)
        ax_a.scatter([lo, hi], [y, y], color=[PALETTE["canvas"], col], edgecolor=col, s=56, lw=1.6, zorder=4)
        ax_a.text(hi * 1.18, y, f"{fmt_usd(lo)}–{fmt_usd(hi)}", va="center", ha="left", fontsize=8.0, fontweight="bold", color=PALETTE["ink"])
    elif kind == "floor":
        ax_a.scatter([lo], [y], color=col, marker="D", s=62, edgecolor=PALETTE["ink_rule"], lw=0.7, zorder=4)
        ax_a.annotate("", xy=(lo * 2.4, y), xytext=(lo, y), arrowprops={"arrowstyle": "->", "color": col, "lw": 1.6})
        ax_a.text(lo * 2.6, y, f"{fmt_usd(lo)}+ floor", va="center", ha="left", fontsize=8.0, fontweight="bold", color=col)
    else:
        ax_a.scatter([lo], [y], color=col, marker="s", s=66, edgecolor=PALETTE["ink_rule"], lw=0.7, zorder=4)
        ax_a.text(lo * 1.25, y, f"{fmt_usd(lo)} flat", va="center", ha="left", fontsize=8.0, fontweight="bold", color=col)

ax_a.set_xscale("log")
ax_a.set_xlim(600, 65_000_000)
ax_a.set_xticks([1_000, 10_000, 100_000, 1_000_000, 10_000_000])
ax_a.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: "$10M" if v >= 1e7 else ("$1M" if v >= 1e6 else f"${int(v/1000)}k")))
ax_a.set_yticks(y_l)
ax_a.set_yticklabels([x[0] for x in ladder], fontsize=8.1, fontweight="bold", color=PALETTE["ink"])
ax_a.set_xlabel("Statutory Bond Penal Sum / Threshold — Log Scale (USD)")
ax_a.grid(axis="y", visible=False)
panel_title(ax_a, "A", "Federal & Landmark Commercial Surety Exposure Ladder ($1k to $14M)")

# Panel B: Statutory Enforcement & Notice Clocks (from Table 4)
clocks_df = df_fed[df_fed["statutory_deadline_days"].notna()].copy()
clocks_df["statutory_deadline_days"] = clocks_df["statutory_deadline_days"].astype(int)
# Deduplicate CA 30-day contractor cancellation so each distinct statutory clock appears cleanly
clock_items = [
    ("FMCSA Drawdown Alert\n49 CFR § 387.307(e)(4)", 2, "business_days"),
    ("FMCSA Rebuttal & MC Halt\n49 CFR § 387.307(e)(1)(ii)", 7, "business_days"),
    ("FMCSA BMC-85 Liquidity\n49 CFR § 387.307(b)–(c)", 7, "calendar_days"),
    ("US CBP eBond Insufficiency\n19 CFR § 113.13(c)", 15, "calendar_days"),
    ("CA / WA Contractor Cancel\nCSLB / WA L&I Statutory", 30, "calendar_days"),
    ("FMCSA Register Claims\n49 CFR § 387.307(f)(4)", 60, "calendar_days"),
    ("Miller Act Sub Notice\n40 U.S.C. § 3133", 90, "calendar_days"),
]
y_ck = np.arange(len(clock_items))[::-1]

for idx, (lbl, days, unit) in enumerate(clock_items):
    y = y_ck[idx]
    is_bus = unit == "business_days"
    col = PALETTE["vermilion"] if is_bus else PALETTE["navy"]
    marker = "D" if is_bus else "o"
    ax_b.hlines(y, 0, days, color=col, lw=2.6, alpha=0.88, zorder=3)
    ax_b.scatter([days], [y], color=col, marker=marker, s=74, edgecolor=PALETTE["canvas"], lw=0.8, zorder=4)
    unit_lbl = "business days" if is_bus else "calendar days"
    ax_b.text(days + 2.2, y, f"{days} {unit_lbl}", va="center", ha="left", fontsize=8.4, fontweight="bold", color=col)

ax_b.set_yticks(y_ck)
ax_b.set_yticklabels([x[0] for x in clock_items], fontsize=8.1, fontweight="bold", color=PALETTE["ink"])
ax_b.set_xlim(0, 124)
ax_b.set_xlabel("Statutory Notice, Cure, or Suspension Deadline (Days)")
ax_b.grid(axis="y", visible=False)
panel_title(ax_b, "B", "Statutory Enforcement & Cure Clocks (Days)")

leg_ck = [
    mlines.Line2D([], [], color=PALETTE["vermilion"], marker="D", lw=2.2, markersize=7, label="Business Days (Urgent MC Authority Risk)"),
    mlines.Line2D([], [], color=PALETTE["navy"], marker="o", lw=2.2, markersize=7, label="Calendar Days (Statutory Cure / Claim Window)"),
]
ax_b.legend(handles=leg_ck, loc="upper right", bbox_to_anchor=(0.99, 0.56), fontsize=7.5)

ax_b.text(
    42, 4.65,
    "2026 FMCSA Final Rule (91 FR 45661):\n• Effective Jan 16 & Jul 21, 2026\n• § 387.307(c) bans loan/finance\n  companies as BMC-85 trustees\n• 3-yr debarment for non-compliant sureties",
    fontsize=7.6, color=PALETTE["ink_secondary"],
    bbox={"boxstyle": "square,pad=0.38", "facecolor": PALETTE["vermilion_tint"], "edgecolor": PALETTE["vermilion"], "lw": 0.9},
)

format_booktabs_plate(
    fig,
    kicker="Plate 4 · Federal Commercial Surety Architecture & Enforcement Clocks",
    title="Federal Surety Exposure Spans 4 Orders of Magnitude ($1k–$14M) With 2-Day Clocks",
    subtitle="FMCSA 2026 rules compress broker drawdown alerts to 2 business days and MC suspension to 7 business days alongside CBP's 15-day eBond cure",
    source="CompBond Open Data Vertical #3 (federal-commercial-surety-statutes-2026.csv; eCFR / DOL / FMCSA / CBP / SBA verified Dec 2026)",
)
plt.savefig("fig_plate4_federal_surety_clocks.png", dpi=220)
plt.show()
"""
    ),
    md_cell(
        """
## Summary & Reproducibility

All **4 CSV tables (`168` rows, `106` columns)**, SHA-256 checksums, and 4 CAVS 2.0 plates above executed cleanly with zero external network calls (`enable_internet: false`).

- **Explore Interactive State Calculators**: [Surety Bond Hub](https://compbond.com/bonds) · [50-State Bonded Title Calculator](https://compbond.com/bonds/bonded-title) · [50-State Contractor License Bond Guide](https://compbond.com/bonds/contractor-license) · [50-State Auto Dealer Bond Guide](https://compbond.com/bonds/auto-dealer)
- **GitHub Source & Zero-Dependency CLI QA Script**: [compbond/compbond-open-data](https://github.com/compbond/compbond-open-data)
- **Permanent Zenodo Archive**: [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495)
"""
    ),
]


def main() -> int:
    NB_DIR.mkdir(parents=True, exist_ok=True)
    cells_with_ids = [{**cell, "id": f"compbond-v3-{idx:02d}"} for idx, cell in enumerate(CELLS)]
    notebook = {
        "cells": cells_with_ids,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.12.0",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NB_PATH.write_text(json.dumps(notebook, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    kernel_meta = {
        "id": f"compbond/{KERNEL_SLUG}",
        "title": "US 50-State Surety Bond, Contractor & DMV Analysis",
        "code_file": NB_PATH.name,
        "language": "python",
        "kernel_type": "notebook",
        "is_private": False,
        "enable_gpu": False,
        "enable_tpu": False,
        "enable_internet": False,
        "keywords": ["business", "economics", "government", "law"],
        "dataset_sources": [f"compbond/{DATASET_SLUG}"],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": [],
    }
    META_PATH.write_text(json.dumps(kernel_meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {NB_PATH.relative_to(ROOT)} ({len(CELLS)} cells) and {META_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
