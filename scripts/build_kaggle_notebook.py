#!/usr/bin/env python3
"""
Builds the CompBond CAVS 2.0 Kaggle Econometrics Notebook:
  kaggle-verticals/us-workplace-safety-wages-osha-panel/notebook/us-workplace-safety-wages-osha-econometrics.ipynb

Ensures clean JSON structure, zero syntax drift, 100% standalone Kaggle Cloud
compatibility (`enable_internet: false`), and automatic local import of `style/cavs2_mpl.py`.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NB_PATH = (
    ROOT
    / "kaggle-verticals"
    / "us-workplace-safety-wages-osha-panel"
    / "notebook"
    / "us-workplace-safety-wages-osha-econometrics.ipynb"
)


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
# US Workplace Safety, Wages & OSHA Panel (2019–2026): Academic QA & Econometric Replication

**Dataset**: [`compbond/us-workplace-safety-wages-osha-panel`](https://www.kaggle.com/datasets/compbond/us-workplace-safety-wages-osha-panel)  
**Permanent Zenodo Archive**: Concept DOI [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) · v2 Release DOI [`10.5281/zenodo.24822180`](https://zenodo.org/records/24822180)  
**Companion Portal & Interactive Benchmarks**: [compbond.com/open-data](https://compbond.com/open-data)  
**Visual Design Standard**: **CompBond Academic Visualization System (CAVS 2.0)** — Hybrid Journal Paper (`#FAF9F6` / `#FFFFFF`), Booktabs masthead & footer rules, pointwise 95% Student-*t* OLS confidence ribbons, MacKinnon–White HC3 robust inference, and colorblind/grayscale-safe dual encoding (`style/compbond_academic.mplstyle`).

This reproducible research notebook executes a **7-point First Normal Form (1NF) & cryptographic SHA-256 audit** across all 4 tables (`791` observations, `91` documented columns) and produces **4 publication-grade 2-panel econometric plates (8 panels total)** testing five empirical hypotheses:
1. **Frequency–Severity Coupling (`46 NAICS`, 2021–2025 BLS SOII)**: Do higher-injury industries also experience a higher share of disabling (`DART`) cases, and what is the within-industry panel FE secular trend?
2. **Inter-State Wage β-Convergence (`51 Jurisdictions`, 2019–2025 BLS QCEW)**: Did lower-wage states catch up with higher-wage states after 2019?
3. **Construction Wage Premium (`51 Jurisdictions`, CY 2024)**: How does the NAICS 23 Construction wage premium scale inversely with statewide wage levels?
4. **Longitudinal Trajectory & Q1 Bonus Seasonality (`2019–2026 Q2`)**: How severely do Wall Street / Q1 bonus spikes distort quarterly SAWW benchmarks relative to bonus-free `2026 Q2`?
5. **Institutions vs. Macroeconomics in Workers' Comp Benefit Adequacy (`50 States`)**: Do statutory rating regimes (`Monopolistic State Fund`, `NCCI`, `Independent Bureau`) and wage-base formulas explain 2026 TTD adequacy better than wage inflation or premium costs?
"""
    ),
    code_cell(
        r"""
import hashlib
import sys
from pathlib import Path

import matplotlib.gridspec as gridspec
import matplotlib.lines as mlines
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
        BUREAU_STYLE,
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
    BUREAU_STYLE = {
        "Monopolistic State Fund": {"color": PALETTE["teal"], "marker": "D", "size": 62},
        "NCCI":                    {"color": PALETTE["navy"], "marker": "o", "size": 54},
        "Independent Bureau":      {"color": PALETTE["vermilion"], "marker": "s", "size": 54},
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
        "font.size": 10.0, "legend.frameon": True, "legend.facecolor": PALETTE["paper"],
        "legend.edgecolor": PALETTE["divider"], "legend.fancybox": False, "legend.fontsize": 8.6,
    })

    def format_booktabs_plate(fig, *, kicker, title, subtitle, source, right_tag="CompBond Open Data · 2026 · CC BY 4.0", top_brand="COMPBOND · CAVS 2.0", margin_x=0.032):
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
                bbox={"boxstyle": "square,pad=0.14", "facecolor": PALETTE["canvas"], "edgecolor": "none", "alpha": 0.78},
                zorder=6,
            )

    def panel_title(ax, letter, title):
        ax.set_title(f"PANEL {letter} · {title}", loc="left", fontsize=10.2, fontweight="bold", color=PALETTE["ink_rule"], pad=9)

    print("[CAVS 2.0] Activated standalone inline academic style (Kaggle Cloud mode)")

# ----------------------------------------------------------------------------
# 2. Resolve Dataset Directory & Execute 7-Point Academic QA Audit
# ----------------------------------------------------------------------------
_candidates = [
    Path("/kaggle/input/datasets/compbond/us-workplace-safety-wages-osha-panel"),
    Path("/kaggle/input/us-workplace-safety-wages-osha-panel"),
    Path("..").resolve(),
]
BASE = next((p for p in _candidates if (p / "CHECKSUMS.sha256").exists()), None)
if BASE is None and Path("/kaggle/input").exists():
    _found = next(Path("/kaggle/input").rglob("bls-soii-46-naics-injury-panel-2021-2025.csv"), None)
    if _found is not None:
        BASE = _found.parent
assert BASE is not None and (BASE / "CHECKSUMS.sha256").exists(), "Dataset files not found!"
print("Data directory:", BASE)

# SHA-256 verification across all 4 CSV tables
verified = 0
for line in (BASE / "CHECKSUMS.sha256").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    expected, fname = line.split()
    actual = hashlib.sha256((BASE / fname).read_bytes()).hexdigest()
    assert actual == expected, f"SHA-256 mismatch for {fname}"
    verified += 1
print(f"[QA PASS] SHA-256 verified: {verified}/4 CSV files")

soii = pd.read_csv(BASE / "bls-soii-46-naics-injury-panel-2021-2025.csv", dtype={"naics_code": str, "bls_industry_code": str})
qcew = pd.read_csv(BASE / "bls-qcew-51-jurisdiction-panel-2019-2026.csv", dtype={"state_fips": str})
cs   = pd.read_csv(BASE / "state-wage-inflation-and-wc-adequacy-2019-2026.csv", dtype={"state_fips": str})
dcbs = pd.read_csv(BASE / "oregon-dcbs-wc-rate-ranking-2024.csv", dtype={"state_fips": str})

assert soii.shape == (230, 20)
assert int(soii["is_leaf_industry"].sum()) == 215  # 43 non-overlapping leaves x 5 yrs
assert qcew.shape == (459, 25)
assert cs.shape == (51, 30)
assert dcbs.shape == (51, 16)
assert set(qcew["state_fips"]) == set(cs["state_fips"]) == set(dcbs["state_fips"])
assert len(set(cs["state_fips"])) == 51
assert (soii["dart_rate_per_100_fte"] <= soii["trc_rate_per_100_fte"] + 1e-9).all()
valid_dafw = soii.dropna(subset=["dafw_rate_per_100_fte"])
assert (valid_dafw["dafw_rate_per_100_fte"] <= valid_dafw["dart_rate_per_100_fte"] + 1e-9).all()
cipsea_n = int(qcew["construction_disclosure_suppressed"].sum())
assert cipsea_n == 40
assert qcew.loc[qcew["construction_disclosure_suppressed"], "construction_avg_weekly_wage_usd"].isna().all()
assert cs["construction_saww_2024_usd"].notna().all()

print(f"[QA PASS] Dimensions: {len(soii)+len(qcew)+len(cs)+len(dcbs)} rows x {soii.shape[1]+qcew.shape[1]+cs.shape[1]+dcbs.shape[1]} columns | 51-FIPS parity OK")
print(f"[QA PASS] OSHA monotonicity 100% OK | BLS SOII RSE suppressions: {int(soii['dafw_rate_per_100_fte'].isna().sum())} | QCEW CIPSEA suppressions: {cipsea_n}/459")
"""
    ),
    md_cell(
        """
## Module A — 46-NAICS Occupational Injury Frequency vs. Disabling Severity (`2021–2025 BLS SOII`)

Using official **BLS SOII Public API v1** data across 45 private-sector NAICS industries plus the U.S. All-Private benchmark (`000000`), we separate strictly non-overlapping leaf industries (`n = 43`, excluding nested parent aggregates `238` and `2381`), test **frequency–severity coupling (`TRC` vs. `DART / TRC`)** with MacKinnon–White HC3 robust standard errors, and estimate the **within-industry panel fixed-effects secular trend** (`N = 215`, `G = 43` clusters).
"""
    ),
    code_cell(
        r"""
s25_all = soii[soii["year"] == 2025].copy()
bench = s25_all[s25_all["naics_code"] == "000000"].iloc[0]
s25 = s25_all[s25_all["naics_code"] != "000000"].copy()
s25_leaf = s25[s25["is_leaf_industry"]].copy()
s25_parent = s25[~s25["is_leaf_industry"]].copy()

fit_all = ols_with_hc3(s25["trc_rate_per_100_fte"], s25["severity_share_dart_of_trc_pct"])
fit_leaf = ols_with_hc3(s25_leaf["trc_rate_per_100_fte"], s25_leaf["severity_share_dart_of_trc_pct"])
rho_sev, p_rho_sev = stats.spearmanr(s25["trc_rate_per_100_fte"], s25["severity_share_dart_of_trc_pct"])

leaf_panel = soii[soii["is_leaf_industry"]].copy()
fe_slopes_trc = [
    ((g["year"] - 2023.0) * (g["trc_rate_per_100_fte"] - g["trc_rate_per_100_fte"].mean())).sum() / 10.0
    for _, g in leaf_panel.groupby("naics_code")
]
b_fe = float(np.mean(fe_slopes_trc))
se_fe = float(np.std(fe_slopes_trc, ddof=1) / np.sqrt(len(fe_slopes_trc)))
t_fe = b_fe / se_fe
p_fe = float(2 * stats.t.sf(abs(t_fe), df=len(fe_slopes_trc) - 1))

n_imp = int((s25["trc_2021_to_2025_pct_change"] < 0).sum())
n_flat = int((s25["trc_2021_to_2025_pct_change"] == 0).sum())
n_wors = int((s25["trc_2021_to_2025_pct_change"] > 0).sum())

print(f"U.S. All Private (2025): TRC={bench['trc_rate_per_100_fte']}, DART={bench['dart_rate_per_100_fte']}, DART/TRC={bench['severity_share_dart_of_trc_pct']}%, 5-yr={bench['trc_2021_to_2025_pct_change']:+.1f}%")
print(f"5-Year Direction (n=45): {n_imp} improved | {n_flat} flat | {n_wors} worsened")
print(f"Frequency-Severity (n=45):   r={fit_all['r']:+.4f}, OLS p={fit_all['p_ols']:.4f}, HC3 p={fit_all['p_hc3']:.4f}, Spearman rho={rho_sev:+.4f}")
print(f"De-Nested Leaves (n=43):     r={fit_leaf['r']:+.4f}, HC3 t={fit_leaf['t_hc3']:+.3f}, HC3 p={fit_leaf['p_hc3']:.4f}")
print(f"Within-Industry Panel FE:    beta={b_fe:+.4f} TRC/yr (cluster SE={se_fe:.4f}, t={t_fe:+.3f}, p={p_fe:.2e})")

display(
    s25.nlargest(8, "trc_rate_per_100_fte")[[
        "naics_code", "industry_name", "trc_rate_per_100_fte", "dart_rate_per_100_fte",
        "severity_share_dart_of_trc_pct", "trc_2021_to_2025_pct_change",
    ]].reset_index(drop=True)
)

# --- FIGURE 1: CAVS 2.0 2-Panel OSHA Occupational Safety Plate ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 6.8), gridspec_kw={"width_ratios": [1.22, 1.0], "wspace": 0.24})
fig.subplots_adjust(left=0.22, right=0.968, top=0.805, bottom=0.135)

# Panel A: Top 15 Layered Horizontal Bar Chart (TRC vs. Disabling DART)
top15 = s25.nlargest(15, "trc_rate_per_100_fte").iloc[::-1].copy()
short_names = {
    "Couriers and Messengers": "Couriers & Messengers",
    "Air Transportation": "Air Transportation",
    "Nursing Care Facilities (Skilled Nursing)": "Skilled Nursing Facilities",
    "General Medical and Surgical Hospitals": "General Hospitals",
    "Warehousing and Storage": "Warehousing & Storage",
    "Continuing Care Retirement Communities and Assisted Living": "Assisted Living / CCRC",
    "Accommodation (Hotels and Motels)": "Hotels & Motels",
    "Wood Product Manufacturing": "Wood Product Mfg.",
    "Crop Production (Agriculture)": "Crop Production (Ag.)",
    "Food Manufacturing": "Food Manufacturing",
    "Transit and Ground Passenger Transportation": "Transit & Ground Pass.",
    "Building Material and Garden Equipment Dealers": "Building Mat. Dealers",
    "Grocery and Convenience Retailers": "Grocery & Convenience",
    "Primary Metal Manufacturing": "Primary Metal Mfg.",
    "Truck Transportation": "Truck Transportation",
    "Waste Management and Remediation Services": "Waste Management",
    "Transportation Equipment Manufacturing": "Transport Equip. Mfg.",
    "Roofing Contractors": "Roofing Contractors",
    "Plastics and Rubber Products Manufacturing": "Plastics & Rubber Mfg.",
    "Fabricated Metal Product Manufacturing": "Fabricated Metal Mfg.",
}
labels = [f"{r.naics_code} · {short_names.get(r.industry_name, r.industry_name[:26])}" for r in top15.itertuples()]
y_pos = np.arange(len(top15))

ax1.barh(y_pos, top15["trc_rate_per_100_fte"], height=0.66, color=PALETTE["navy_tint"], edgecolor=PALETTE["navy"], linewidth=0.9, label="Total Recordable Cases (TRC)")
ax1.barh(y_pos, top15["dart_rate_per_100_fte"], height=0.66, color=PALETTE["vermilion"], edgecolor=PALETTE["vermilion"], linewidth=0.5, label="Disabling Cases (DART)")
ax1.axvline(bench["trc_rate_per_100_fte"], color=PALETTE["ink_rule"], linestyle="--", lw=1.35, label=f"U.S. Private Avg ({bench['trc_rate_per_100_fte']:.1f})")
for idx, row in enumerate(top15.itertuples()):
    ax1.text(row.trc_rate_per_100_fte + 0.14, idx, f"{row.trc_rate_per_100_fte:.1f}  ({row.severity_share_dart_of_trc_pct:.0f}%)", va="center", fontsize=8.3, fontfamily="monospace", color=PALETTE["ink_secondary"])
ax1.set_yticks(y_pos)
ax1.set_yticklabels(labels, fontsize=8.6, color=PALETTE["ink"])
ax1.set_xlim(0, 10.6)
ax1.grid(axis="y", visible=False)
ax1.set_xlabel("2025 Incidence Rate per 100 Full-Time Equivalent (FTE) Workers")
panel_title(ax1, "A", "TOP 15 HIGHEST-INJURY PRIVATE NAICS (TRC & DART SHARE)")
ax1.legend(loc="lower right", fontsize=8.3)

# Panel B: Frequency-Severity Coupling with 95% Student-t CI Ribbon & Leaf/Aggregate Dual Encoding
ax2.scatter(
    s25_leaf["trc_rate_per_100_fte"], s25_leaf["severity_share_dart_of_trc_pct"],
    s=52, color=PALETTE["navy"], marker="o", alpha=0.88, edgecolor="white", linewidth=0.8,
    label=f"Non-Overlapping Leaves (n = {len(s25_leaf)})", zorder=4,
)
ax2.scatter(
    s25_parent["trc_rate_per_100_fte"], s25_parent["severity_share_dart_of_trc_pct"],
    s=58, facecolors="white", edgecolors=PALETTE["ochre"], marker="s", linewidth=1.6,
    label="Nested Parent Aggregates (238, 2381)", zorder=4,
)
add_ols_with_ci(
    ax2, s25_leaf["trc_rate_per_100_fte"], s25_leaf["severity_share_dart_of_trc_pct"],
    color=PALETTE["vermilion"], lw=2.0, band_alpha=0.13,
    label=f"OLS + 95% CI (r = {fit_leaf['r']:+.3f}, HC3 p = {fit_leaf['p_hc3']:.4f})",
)
ax2.set_xlim(0.2, 9.4)
ax2.set_ylim(28, 99)
ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
add_marginal_rugs(ax2, s25_leaf["trc_rate_per_100_fte"], s25_leaf["severity_share_dart_of_trc_pct"])

ann_a = [
    ("492 Couriers",     "492",    (-12, -16)),
    ("481 Air",          "481",    (-10, 7)),
    ("493 Warehousing",  "493",    (-10, -13)),
    ("6231 Nursing",     "6231",   (9, -12)),
    ("6221 Hospitals",   "6221",   (-8, 7)),
    ("238140 Masonry",   "238140", (10, -10)),
    ("541 Prof. Svcs",   "541",    (8, 6)),
]
smart_annotate(
    ax2,
    [(lbl, float(s25.loc[s25["naics_code"] == c, "trc_rate_per_100_fte"].iloc[0]),
      float(s25.loc[s25["naics_code"] == c, "severity_share_dart_of_trc_pct"].iloc[0]), off)
     for lbl, c, off in ann_a],
)
ax2.text(
    0.03, 0.965,
    f"43-Leaf Panel FE Trend (2021–2025):\nβ = {b_fe:+.3f} TRC/yr (cluster SE = {se_fe:.3f}, p = {p_fe:.2e})",
    transform=ax2.transAxes, fontsize=8.0, fontfamily="monospace", color=PALETTE["ink_rule"],
    bbox={"boxstyle": "square,pad=0.4", "facecolor": PALETTE["paper"], "edgecolor": PALETTE["divider"], "linewidth": 0.9},
    va="top", ha="left", zorder=5,
)
ax2.set_xlabel("2025 Total Recordable Cases (TRC per 100 FTE)")
ax2.set_ylabel("Disabling Severity Share: DART / TRC (%)")
panel_title(ax2, "B", "FREQUENCY–SEVERITY COUPLING (95% CI + HC3 SE)")
ax2.legend(loc="lower right", fontsize=7.9)

format_booktabs_plate(
    fig,
    kicker="Figure 1 · BLS SOII Occupational Injury Incidence Panel (2021–2025)",
    title="Logistics & Aviation Combine Peak Injury Rates with 85%+ Disabling Severity",
    subtitle="Comparing 2025 Total Recordable Cases (TRC) and DART severity shares across 45 private NAICS industries (43 non-overlapping leaves).",
    source="U.S. Bureau of Labor Statistics SOII Public API v1 (46 NAICS × 5 yrs = 230 obs). Hospitals (6221) post high TRC (4.9) but low severity (38.8%).",
)
plt.show()
"""
    ),
    md_cell(
        """
## Modules B & C — Inter-State Wage β-Convergence (`2019–2025`) & Inverse Construction Wage Premium (`CY 2024`)

We test neoclassical inter-state wage **β-convergence** (`6-year nominal SAWW growth %` regressed on `ln(SAWW_2019)`) across all 50 states + DC (`n = 51`), and quantify the steep **inverse 2024 NAICS 23 Construction Wage Premium** (`construction_saww_2024 / all_industry_saww_2024`), verifying robustness both with and without District of Columbia leverage (`n = 50`).
"""
    ),
    code_cell(
        r"""
fit_beta = ols_with_hc3(np.log(cs["saww_2019_annual_usd"]), cs["saww_6yr_cum_growth_pct"])
rho_beta, _ = stats.spearmanr(np.log(cs["saww_2019_annual_usd"]), cs["saww_6yr_cum_growth_pct"])

fit_con = ols_with_hc3(cs["saww_2025_annual_usd"], cs["construction_wage_premium_ratio_2024"])
rho_con, _ = stats.spearmanr(cs["saww_2025_annual_usd"], cs["construction_wage_premium_ratio_2024"])

cs_50 = cs[cs["state_code"] != "DC"]
fit_con50 = ols_with_hc3(cs_50["saww_2025_annual_usd"], cs_50["construction_wage_premium_ratio_2024"])

print(f"51-Jurisdiction Mean SAWW: ${cs['saww_2019_annual_usd'].mean():.1f} (2019) -> ${cs['saww_2025_annual_usd'].mean():.1f} (2025) | +{cs['saww_6yr_cum_growth_pct'].mean():.2f}% (+{cs['saww_6yr_cagr_pct'].mean():.2f}% CAGR)")
print(f"Beta-Convergence (n=51): r={fit_beta['r']:+.4f}, rho={rho_beta:+.4f}, OLS p={fit_beta['p_ols']:.4f}, HC3 p={fit_beta['p_hc3']:.4f} (No catch-up convergence)")
print(f"Construction Premium (n=51): median={cs['construction_wage_premium_ratio_2024'].median():.3f}x | r={fit_con['r']:+.4f}, HC3 t={fit_con['t_hc3']:+.3f}, HC3 p={fit_con['p_hc3']:.2e}")
print(f"Robustness excl. DC  (n=50): r={fit_con50['r']:+.4f}, HC3 t={fit_con50['t_hc3']:+.3f}, HC3 p={fit_con50['p_hc3']:.2e}")

reg_tbl = cs.groupby("census_region").agg(
    n=("state_code", "count"),
    saww_2019=("saww_2019_annual_usd", "mean"),
    saww_2025=("saww_2025_annual_usd", "mean"),
    growth_6yr_pct=("saww_6yr_cum_growth_pct", "mean"),
    cagr_pct=("saww_6yr_cagr_pct", "mean"),
    dcbs_2024=("oregon_dcbs_2024_index_usd", "mean"),
    ttd_adeq_2025=("ttd_to_saww_2025_annual_pct", "mean"),
).round(2)
display(reg_tbl)

# --- FIGURE 2: CAVS 2.0 2-Panel Wage Convergence & Construction Premium Plate ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 6.5), gridspec_kw={"wspace": 0.22})
fig.subplots_adjust(left=0.068, right=0.968, top=0.80, bottom=0.14)

# Panel A: Inter-State Wage Beta-Convergence (Dual Shape + Color by Census Region)
for reg in ["Northeast", "West", "Midwest", "South"]:
    grp = cs[cs["census_region"] == reg]
    st_cfg = REGION_STYLE[reg]
    ax1.scatter(
        np.log(grp["saww_2019_annual_usd"]), grp["saww_6yr_cum_growth_pct"],
        color=st_cfg["color"], marker=st_cfg["marker"], s=st_cfg["size"],
        alpha=0.88, edgecolor="white", linewidth=0.8, label=reg, zorder=4,
    )
add_ols_with_ci(
    ax1, np.log(cs["saww_2019_annual_usd"]), cs["saww_6yr_cum_growth_pct"],
    color=PALETTE["ink_rule"], linestyle="--", lw=1.8, band_alpha=0.10,
    label=f"OLS + 95% CI: r = {fit_beta['r']:+.3f} (p = {fit_beta['p_ols']:.3f})",
)
ax1.set_xlim(6.62, 7.62)
ax1.set_ylim(22.5, 46.0)
ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
add_marginal_rugs(ax1, np.log(cs["saww_2019_annual_usd"]), cs["saww_6yr_cum_growth_pct"])

ann_b = [
    ("WA", (-11, -2)), ("ID", (6, 4)), ("FL", (6, -9)), ("MT", (-10, 5)), ("ME", (6, 4)),
    ("CA", (6, 4)), ("MA", (-10, 5)), ("DC", (-14, 6)), ("ND", (6, -9)), ("OK", (-10, -10)), ("WY", (6, -10)),
]
smart_annotate(
    ax1,
    [(st, float(np.log(cs.loc[cs["state_code"] == st, "saww_2019_annual_usd"].iloc[0])),
      float(cs.loc[cs["state_code"] == st, "saww_6yr_cum_growth_pct"].iloc[0]), off)
     for st, off in ann_b],
)
ax1.set_xlabel("Log 2019 Annual SAWW  [ln($/week)]")
ax1.set_ylabel("6-Year Cumulative Nominal SAWW Growth (2019–2025)")
panel_title(ax1, "A", "INTER-STATE WAGE β-CONVERGENCE TEST (n = 51)")
ax1.legend(loc="upper right", fontsize=8.1, ncol=1)

# Panel B: Inverse Construction Wage Premium (CY 2024)
ax2.axhspan(0.70, 1.00, color=PALETTE["regime"], alpha=0.75, zorder=0)
ax2.axhline(1.0, color=PALETTE["ink_rule"], linestyle=":", lw=1.35, label="1.00× All-Industry Parity", zorder=2)
ax2.text(2390, 0.725, "Construction < All-Industry Avg (< 1.00×)", fontsize=8.0, fontfamily="monospace", color=PALETTE["ink_muted"], ha="right", va="bottom")

for reg in ["Northeast", "West", "Midwest", "South"]:
    grp = cs[cs["census_region"] == reg]
    st_cfg = REGION_STYLE[reg]
    ax2.scatter(
        grp["saww_2025_annual_usd"], grp["construction_wage_premium_ratio_2024"],
        color=st_cfg["color"], marker=st_cfg["marker"], s=st_cfg["size"],
        alpha=0.88, edgecolor="white", linewidth=0.8, label=reg, zorder=4,
    )
add_ols_with_ci(
    ax2, cs["saww_2025_annual_usd"], cs["construction_wage_premium_ratio_2024"],
    color=PALETTE["vermilion"], lw=2.0, band_alpha=0.13,
    label=f"OLS + 95% CI: r = {fit_con['r']:+.3f} (HC3 p = {fit_con['p_hc3']:.1e})",
)
ax2.set_xlim(970, max(2560, float(cs["saww_2025_annual_usd"].max()) + 90))
ax2.set_ylim(0.70, 1.56)
ax2.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:.2f}×"))
add_marginal_rugs(ax2, cs["saww_2025_annual_usd"], cs["construction_wage_premium_ratio_2024"])

ann_c = [
    ("AK", (6, 4)), ("HI", (-10, 4)), ("LA", (6, 4)), ("MS", (7, 4)),
    ("CT", (-10, -9)), ("WA", (-12, -10)), ("CA", (7, 5)), ("NY", (6, -9)), ("MA", (6, 5)), ("DC", (-14, 8)),
]
smart_annotate(
    ax2,
    [(st, float(cs.loc[cs["state_code"] == st, "saww_2025_annual_usd"].iloc[0]),
      float(cs.loc[cs["state_code"] == st, "construction_wage_premium_ratio_2024"].iloc[0]), off)
     for st, off in ann_c],
)
ax2.text(
    0.03, 0.04,
    f"Excl. DC Robustness (n = 50):\nr = {fit_con50['r']:+.3f}, HC3 p = {fit_con50['p_hc3']:.2e}",
    transform=ax2.transAxes, fontsize=8.2, fontfamily="monospace", color=PALETTE["ink_rule"],
    bbox={"boxstyle": "square,pad=0.4", "facecolor": PALETTE["paper"], "edgecolor": PALETTE["divider"], "linewidth": 0.9},
    va="bottom", ha="left", zorder=5,
)
ax2.set_xlabel("2025 All-Industry Annual SAWW ($ / week)")
ax2.set_ylabel("2024 Construction / All-Industry Wage Ratio")
panel_title(ax2, "B", "INVERSE CONSTRUCTION WAGE PREMIUM (CY 2024, n = 51)")
ax2.legend(loc="upper right", fontsize=8.0)

format_booktabs_plate(
    fig,
    kicker="Figure 2 · 51-Jurisdiction Wage Inflation & Construction Labor Markets (BLS QCEW)",
    title="Post-2019 Wage Growth Shows Zero β-Convergence—While Construction Premiums Invert in Tech Hubs",
    subtitle="Testing neoclassical catch-up convergence (2019–2025) and the NAICS 23 Construction-to-All-Industry wage ratio across 50 states + DC.",
    source="U.S. Bureau of Labor Statistics QCEW Open Data (2019–2025 finalized annual; 2024 NAICS 23 100% disclosed across 51 jurisdictions).",
)
plt.show()
"""
    ),
    md_cell(
        """
## Module B2 — Longitudinal Wage Trajectory (`2019–2026 Q2`) & Q1 Financial-Bonus Seasonality

Comparing all 9 periods in `bls-qcew-51-jurisdiction-panel-2019-2026.csv` reveals why relying on single-quarter **Q1 SAWW** distorts cross-state workers' compensation adequacy: Q1 financial-sector bonuses temporarily inflate New York (`+22.8%`), Connecticut (`+18.8%`), and Massachusetts (`+14.2%`), before bonus-free **`2026 Q2`** reverts cleanly toward the full-year trend.
"""
    ),
    code_cell(
        r"""
periods = ["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026 Q1", "2026 Q2"]
reg_ts = (
    qcew.groupby(["census_region", "period_label"])["total_covered_avg_weekly_wage_usd"]
    .mean()
    .unstack("period_label")[periods]
)

cs["q1_spike_pct"] = ((cs["saww_2026_q1_usd"] - cs["saww_2025_annual_usd"]) / cs["saww_2025_annual_usd"] * 100.0).round(2)
cs["q2_delta_pct"] = ((cs["saww_2026_q2_usd"] - cs["saww_2025_annual_usd"]) / cs["saww_2025_annual_usd"] * 100.0).round(2)
top8_bonus = cs.nlargest(8, "q1_spike_pct").iloc[::-1].copy()

print(f"Median 2026 Q1 vs 2025 Annual Jump: +{cs['q1_spike_pct'].median():.2f}% | Median 2026 Q2 vs 2025 Annual: {cs['q2_delta_pct'].median():+.2f}%")
display(top8_bonus.iloc[::-1][["state_code", "state_name", "saww_2025_annual_usd", "saww_2026_q1_usd", "saww_2026_q2_usd", "q1_spike_pct", "q2_delta_pct"]].reset_index(drop=True))

# --- FIGURE 3: CAVS 2.0 Longitudinal SAWW Trajectory (Cleveland Smart Non-Zero Y) + Q1 Bonus Shock ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 6.5), gridspec_kw={"width_ratios": [1.22, 1.0], "wspace": 0.24})
fig.subplots_adjust(left=0.072, right=0.968, top=0.80, bottom=0.14)

x_idx = np.arange(len(periods))
# Shaded Quarterly (13-wk) Regime Band spanning 2026 Q1 -> 2026 Q2
ax1.axvspan(6.55, 8.35, color=PALETTE["regime"], alpha=0.92, zorder=0)
ax1.axvline(6.55, color=PALETTE["divider"], linestyle="--", lw=1.0, zorder=1)
ax1.text(7.45, 1872, "QUARTERLY (13-WK)", fontsize=7.6, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_muted"], ha="center", va="top")

end_positions = []
for reg in ["Northeast", "West", "South", "Midwest"]:
    vals = reg_ts.loc[reg].to_numpy(dtype=float)
    cfg = REGION_STYLE[reg]
    ax1.plot(
        x_idx, vals, color=cfg["color"], marker=cfg["marker"], markersize=6.2,
        markerfacecolor="white", markeredgewidth=1.8, lw=2.3, label=reg, zorder=4,
    )
    end_positions.append((reg, float(vals[-1]), cfg["color"]))

# Smart non-overlapping right-side direct endpoint labels (sorted descending)
end_positions.sort(key=lambda t: t[1], reverse=True)
resolved_y = []
min_gap = 46.0
for reg, yv, col in end_positions:
    y_lbl = yv
    if resolved_y and (resolved_y[-1] - y_lbl) < min_gap:
        y_lbl = resolved_y[-1] - min_gap
    resolved_y.append(y_lbl)
    ax1.text(8.18, y_lbl, f"{reg}: ${yv:,.0f}", fontsize=8.3, fontweight="bold", fontfamily="monospace", color=col, va="center", ha="left")

# Cleveland smart non-zero Y-domain with explicit axis-break disclosure
ax1.set_ylim(920, 1900)
ax1.set_xlim(-0.25, 10.25)
ax1.set_xticks(x_idx)
ax1.set_xticklabels(["2019", "2020", "2021", "2022", "2023", "2024", "2025", "26 Q1", "26 Q2"], fontsize=8.8)
ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
ax1.text(0.015, 0.03, "// Y-axis starts at $920 to preserve ~45° slope legibility", transform=ax1.transAxes, fontsize=7.9, fontfamily="monospace", color=PALETTE["ink_muted"])
ax1.set_xlabel("BLS QCEW Reporting Period (2019–2025 Annual + 2026 Q1/Q2 Quarterly)")
ax1.set_ylabel("Mean Regional All-Industry SAWW ($ / week)")
panel_title(ax1, "A", "REGIONAL SAWW TRAJECTORY & Q1 BONUS SPIKE (n = 51)")

# Panel B: Paired Dumbbell — 2026 Q1 Bonus Spike vs. 2026 Q2 Bonus-Free Normalization
y_b = np.arange(len(top8_bonus))
ax2.axvline(0.0, color=PALETTE["ink_rule"], lw=1.2, linestyle=":", zorder=1)
for idx, row in enumerate(top8_bonus.itertuples()):
    q1v, q2v = float(row.q1_spike_pct), float(row.q2_delta_pct)
    ax2.plot([q2v, q1v], [idx, idx], color=PALETTE["slate"], lw=2.8, alpha=0.65, zorder=2)
    ax2.scatter(q1v, idx, color=PALETTE["vermilion"], marker="o", s=68, edgecolor="white", linewidth=1.0, zorder=4, label="2026 Q1 Rev 1 (Bonus Spike)" if idx == 0 else None)
    ax2.scatter(q2v, idx, color=PALETTE["teal"], marker="s", s=62, edgecolor="white", linewidth=1.0, zorder=4, label="2026 Q2 (Bonus-Free Rebound)" if idx == 0 else None)
    ax2.text(q1v + 0.75, idx, f"+{q1v:.1f}%", va="center", ha="left", fontsize=8.3, fontfamily="monospace", fontweight="bold", color=PALETTE["vermilion"])
    ax2.text(q2v - 0.75, idx, f"{q2v:+.1f}%", va="center", ha="right", fontsize=8.1, fontfamily="monospace", fontweight="bold", color=PALETTE["teal"])

ax2.set_yticks(y_b)
ax2.set_yticklabels([f"{r.state_code} · {r.state_name}" for r in top8_bonus.itertuples()], fontsize=8.8, color=PALETTE["ink"])
ax2.set_xlim(-10.5, 31.5)
ax2.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax2.grid(axis="y", visible=False)
ax2.set_xlabel("% Deviation vs. Full-Year 2025 Annual SAWW Baseline")
panel_title(ax2, "B", "TOP 8 FINANCIAL-BONUS STATES: Q1 SPIKE VS. Q2 REBOUND")
ax2.legend(loc="lower right", fontsize=8.0)

format_booktabs_plate(
    fig,
    kicker="Figure 3 · Longitudinal Wage Trajectory & Seasonal Bonus Distortion (2019–2026 Q2)",
    title="Q1 Financial Bonuses Spike Northeast SAWW up to +22.8%—Before 2026 Q2 Reverts to Trend",
    subtitle="Comparing 4-region SAWW trajectories (2019–2026 Q2) against top-8 Q1-to-Q2 seasonal reversals relative to full-year 2025 wages.",
    source="U.S. BLS QCEW Open Data (51 jurisdictions × 9 periods = 459 obs; synchronized to December 2026 Q2 & Q1 Rev 1 release).",
)
plt.show()
"""
    ),
    md_cell(
        """
## Module D — External Convergent Validity & Institutional Rating Regimes (`n = 50` States)

Finally, we validate CompBond's 2026 state cost multipliers against verbatim **Oregon DCBS CY 2024** premium rankings (`Report 440-2083`), test macroeconomic orthogonality (`H1–H3`), and compare **TTD Benefit Adequacy** vs. **Premium Cost** across the three institutional rating regimes (`Monopolistic State Fund`, `NCCI`, `Independent Bureau`) using **aligned split panels (avoiding dual-Y-axis distortion)**.
"""
    ),
    code_cell(
        r"""
states = cs[cs["state_code"] != "DC"].copy()

tests = [
    ("External Validity (CompBond vs Oregon DCBS CY 2024)", "compbond_rate_multiplier", "oregon_dcbs_2024_index_usd"),
    ("H1: 6-Yr Wage Inflation -> 2025 Annual TTD Adequacy", "saww_6yr_cum_growth_pct", "ttd_to_saww_2025_annual_pct"),
    ("H2: 2025 SAWW Level -> 2025 Annual TTD Adequacy",     "saww_2025_annual_usd", "ttd_to_saww_2025_annual_pct"),
    ("H3: Oregon DCBS Rate -> 2025 Annual TTD Adequacy",    "oregon_dcbs_2024_index_usd", "ttd_to_saww_2025_annual_pct"),
]
rows_t = []
for name, xcol, ycol in tests:
    fit = ols_with_hc3(states[xcol], states[ycol])
    rho, _ = stats.spearmanr(states[xcol], states[ycol])
    rows_t.append({
        "Test (n=50)": name,
        "Pearson r": round(fit["r"], 4),
        "R^2": round(fit["r2"], 4),
        "HC3 p-value": f"{fit['p_hc3']:.2e}" if fit["p_hc3"] < 1e-4 else f"{fit['p_hc3']:.4f}",
        "Spearman rho": round(rho, 4),
    })
display(pd.DataFrame(rows_t))

regime_order = ["Monopolistic State Fund", "NCCI", "Independent Bureau"]
regime_tbl = states.groupby("bureau_type").agg(
    n_states=("state_code", "count"),
    mean_dcbs_2024_usd=("oregon_dcbs_2024_index_usd", "mean"),
    mean_compbond_mult=("compbond_rate_multiplier", "mean"),
    mean_max_ttd_usd=("max_weekly_ttd_exact_usd", "mean"),
    mean_ttd_adeq_2025_pct=("ttd_to_saww_2025_annual_pct", "mean"),
    median_ttd_adeq_2025_pct=("ttd_to_saww_2025_annual_pct", "median"),
).reindex(regime_order).round(2)
display(regime_tbl)

sp = states[states["wage_base_type"] == "spendable_after_tax"]["ttd_to_saww_2025_annual_pct"]
gr = states[states["wage_base_type"] == "gross_aww"]["ttd_to_saww_2025_annual_pct"]
t_w, p_w = stats.ttest_ind(sp, gr, equal_var=False)
u_stat, p_mwu = stats.mannwhitneyu(sp, gr, alternative="two-sided")
kw_h, kw_p = stats.kruskal(*[states[states["bureau_type"] == bt]["ttd_to_saww_2025_annual_pct"] for bt in regime_order])
print(f"H5 Spendable ({len(sp)}) vs Gross AWW ({len(gr)}): {sp.mean():.2f}% vs {gr.mean():.2f}% (diff={sp.mean()-gr.mean():+.2f} pp | Mann-Whitney U={u_stat:.1f}, p={p_mwu:.4f} | Welch t={t_w:.3f}, p={p_w:.4f})")
print(f"H4 Kruskal-Wallis across 3 rating regimes: H={kw_h:.3f}, p={kw_p:.4f} (power caveat: n=4 monopolistic funds)")

# --- FIGURE 4: CAVS 2.0 External Validity + Split Stacked Institutional Regimes (ZERO Dual Y-Axis!) ---
fig = plt.figure(figsize=(14.8, 6.6))
gs = gridspec.GridSpec(2, 2, figure=fig, width_ratios=[1.15, 1.0], height_ratios=[1.0, 1.0], wspace=0.22, hspace=0.28)
fig.subplots_adjust(left=0.068, right=0.968, top=0.80, bottom=0.14)

ax_sc = fig.add_subplot(gs[:, 0])
ax_b1 = fig.add_subplot(gs[0, 1])
ax_b2 = fig.add_subplot(gs[1, 1], sharex=ax_b1)

# Panel A: External Convergent Validity vs. Oregon DCBS CY 2024
fit_ext = ols_with_hc3(states["compbond_rate_multiplier"], states["oregon_dcbs_2024_index_usd"])
rho_ext, _ = stats.spearmanr(states["compbond_rate_multiplier"], states["oregon_dcbs_2024_index_usd"])

for bt in regime_order:
    grp = states[states["bureau_type"] == bt]
    cfg = BUREAU_STYLE[bt]
    ax_sc.scatter(
        grp["compbond_rate_multiplier"], grp["oregon_dcbs_2024_index_usd"],
        color=cfg["color"], marker=cfg["marker"], s=cfg["size"],
        alpha=0.88, edgecolor="white", linewidth=0.85, label=f"{bt} (n = {len(grp)})", zorder=4,
    )
add_ols_with_ci(
    ax_sc, states["compbond_rate_multiplier"], states["oregon_dcbs_2024_index_usd"],
    color=PALETTE["ink_rule"], linestyle="--", lw=1.9, band_alpha=0.12,
    label=f"OLS + 95% CI: r = +{fit_ext['r']:.3f} (R² = {fit_ext['r2']:.3f})",
)
ax_sc.set_xlim(0.54, 1.56)
ax_sc.set_ylim(0.35, 2.75)
ax_sc.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:.2f}"))
add_marginal_rugs(ax_sc, states["compbond_rate_multiplier"], states["oregon_dcbs_2024_index_usd"])

ann_d = [
    ("HI", (-10, 5)), ("NJ", (-12, 4)), ("NY", (-12, -10)), ("CA", (7, -9)),
    ("WA", (7, 4)), ("IA", (7, 5)), ("TX", (-10, -10)), ("ND", (7, 5)), ("WY", (7, -9)),
]
smart_annotate(
    ax_sc,
    [(st, float(states.loc[states["state_code"] == st, "compbond_rate_multiplier"].iloc[0]),
      float(states.loc[states["state_code"] == st, "oregon_dcbs_2024_index_usd"].iloc[0]), off)
     for st, off in ann_d],
)
ax_sc.text(
    0.97, 0.04,
    f"Spearman ρ = +{rho_ext:.4f}\nHC3 p = {fit_ext['p_hc3']:.2e} (n = 50)",
    transform=ax_sc.transAxes, fontsize=8.2, fontfamily="monospace", color=PALETTE["ink_rule"],
    bbox={"boxstyle": "square,pad=0.4", "facecolor": PALETTE["paper"], "edgecolor": PALETTE["divider"], "linewidth": 0.9},
    va="bottom", ha="right", zorder=5,
)
ax_sc.set_xlabel("CompBond 2026 Normalized State Rate Multiplier (1.00 = Baseline)")
ax_sc.set_ylabel("Oregon DCBS CY 2024 Index (USD per $100 Payroll)")
panel_title(ax_sc, "A", "EXTERNAL CONVERGENT VALIDITY VS. OREGON DCBS (n = 50)")
ax_sc.legend(loc="upper left", fontsize=8.1)

# Panel B1 (Top-Right): Mean TTD Benefit Adequacy (% of 2025 Annual SAWW)
x_r = np.arange(len(regime_order))
bar_cols = [PALETTE["teal"], PALETTE["navy"], PALETTE["vermilion"]]
adeq_vals = regime_tbl["mean_ttd_adeq_2025_pct"].to_numpy()
dcbs_vals = regime_tbl["mean_dcbs_2024_usd"].to_numpy()

ax_b1.axhline(100.0, color=PALETTE["ink_rule"], linestyle="--", lw=1.15, zorder=1)
ax_b1.text(2.50, 105.0, "100% SAWW", fontsize=7.8, fontfamily="monospace", fontweight="bold", color=PALETTE["ink_muted"], ha="right")
bars1 = ax_b1.bar(x_r, adeq_vals, width=0.48, color=bar_cols, edgecolor="white", linewidth=0.8, zorder=3)
for bar, val in zip(bars1, adeq_vals):
    ax_b1.text(
        bar.get_x() + bar.get_width() / 2, val + 3.0, f"{val:.1f}%",
        ha="center", va="bottom", fontsize=9.4, fontfamily="monospace", fontweight="bold", color=PALETTE["ink"],
        bbox={"boxstyle": "square,pad=0.12", "facecolor": PALETTE["canvas"], "edgecolor": "none", "alpha": 0.9},
        zorder=5,
    )
ax_b1.set_ylim(0, 140)
ax_b1.set_xlim(-0.58, 2.58)
ax_b1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax_b1.grid(axis="x", visible=False)
ax_b1.tick_params(labelbottom=False)
ax_b1.set_ylabel("Mean TTD Adequacy (%)")
panel_title(ax_b1, "B1", "STATUTORY BENEFIT ADEQUACY BY RATING REGIME")

# Panel B2 (Bottom-Right, Shared X-Axis): Mean Oregon DCBS CY 2024 Premium Cost Index (USD per $100)
ax_b2.axhline(1.09, color=PALETTE["ochre"], linestyle="--", lw=1.15, zorder=1)
ax_b2.text(-0.52, 1.48, "— — U.S. Median: $1.09", fontsize=7.8, fontfamily="monospace", fontweight="bold", color=PALETTE["ochre"], ha="left", va="top")
bars2 = ax_b2.bar(x_r, dcbs_vals, width=0.48, color=[PALETTE["teal_tint"], PALETTE["navy_tint"], PALETTE["vermilion_tint"]], edgecolor=bar_cols, hatch="///", linewidth=1.3, zorder=3)
for bar, val, col in zip(bars2, dcbs_vals, bar_cols):
    ax_b2.text(
        bar.get_x() + bar.get_width() / 2, val + 0.045, f"${val:.2f}",
        ha="center", va="bottom", fontsize=9.4, fontfamily="monospace", fontweight="bold", color=col,
        bbox={"boxstyle": "square,pad=0.14", "facecolor": PALETTE["canvas"], "edgecolor": "none", "alpha": 0.92},
        zorder=5,
    )
ax_b2.set_ylim(0, 1.66)
ax_b2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:.2f}"))
ax_b2.grid(axis="x", visible=False)
ax_b2.set_xticks(x_r)
ax_b2.set_xticklabels(["Monopolistic\nState Fund (n = 4)", "NCCI\n(n = 35)", "Independent\nBureau (n = 11)"], fontsize=8.8, fontweight="bold", color=PALETTE["ink"])
ax_b2.set_ylabel("Oregon DCBS (USD / $100)")
panel_title(ax_b2, "B2", f"EMPLOYER COST INDEX BY REGIME (KW H = {kw_h:.2f}, p = {kw_p:.3f})")

format_booktabs_plate(
    fig,
    kicker="Figure 4 · Convergent Validity & Institutional Rating Regime Comparison (n = 50 States)",
    title="CompBond Multipliers Track Oregon DCBS (r = +0.83)—While Rating Regimes Diverge on Cost vs. Adequacy",
    subtitle="Validating state cost multipliers against Oregon DCBS Report 440-2083 and separating adequacy vs. cost onto honest aligned scales.",
    source="Oregon DCBS Report 440-2083 (CY 2024); CompBond 2026 50-State Statutory Dataset; BLS QCEW 2025 Annual SAWW.",
)
plt.show()
"""
    ),
    md_cell(
        """
## Citation & Related Open-Data Resources

- **Parent Master Suite (10 Tables · 879 Rows)**: [`compbond/us-workers-comp-surety-bls-open-data`](https://www.kaggle.com/datasets/compbond/us-workers-comp-surety-bls-open-data)
- **Reusable Python Academic Stylesheet (`CAVS 2.0`)**: [`style/compbond_academic.mplstyle`](https://github.com/compbond/compbond-open-data/blob/main/style/compbond_academic.mplstyle) & [`style/cavs2_mpl.py`](https://github.com/compbond/compbond-open-data/blob/main/style/cavs2_mpl.py)
- **Full Research Reports**:
  - [2021–2025 U.S. Workplace Injury Study (BLS SOII)](https://compbond.com/reports/us-workplace-injury-rates-bls-soii)
  - [2026 Workers' Comp Benefit Adequacy Study](https://compbond.com/reports/workers-comp-benefit-adequacy-2026)
  - [2026 50-State Workers' Comp Cost Index 2.0](https://compbond.com/reports/2026-us-workers-comp-surety-index)
- **Preferred Citation**:
  > Shuoyang, & CompBond Research Desk (Prepflora Ltd). (2026). *US Workplace Safety, Wages & OSHA Injury Panel (2019–2026)* [Data set]. Kaggle / Zenodo. https://doi.org/10.5281/zenodo.24745495 (v2 Archive: https://doi.org/10.5281/zenodo.24822180)
"""
    ),
]

nb = {
    "cells": CELLS,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.10.0"},
    },
    "nbformat": 4,
    "nbformat_minor": 4,
}

NB_PATH.write_text(json.dumps(nb, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Wrote {NB_PATH.relative_to(ROOT)} ({len(CELLS)} cells, {NB_PATH.stat().st_size:,} bytes)")
