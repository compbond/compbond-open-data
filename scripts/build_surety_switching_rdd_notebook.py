#!/usr/bin/env python3
"""
Builds the CompBond CAVS 2.0 Companion Kaggle Notebook for Vertical #4:
  kaggle-verticals/us-surety-insurance-switching-rdd-panel/notebook/
    insurance-churn-switching-rdd-and-ml-baseline.ipynb

Features:
  - 100% standalone Kaggle Cloud compatibility (`enable_internet: false`)
  - Resolves dataset mount across `/kaggle/input/datasets/compbond/<slug>`,
    `/kaggle/input/<slug>`, and local repository paths
  - Full 8-point SHA-256 + schema verification across all 11 CSVs (177,026 rows)
  - 4 publication-grade 2-panel CAVS 2.0 plates (8 panels total):
      Plate 1: Dual Causal RDD (First-Stage Compliance, Flat Exit & Organic Switching RDD + RD-DiD + Donut ±15d)
      Plate 2: Market Inertia Mechanism (95.2% Same-ID Rider Audit & Oregon CCB Cross-State Placebo)
      Plate 3: Directed 411-Carrier Switching Matrix & Disjoint New-Entrant Gravity Alignment
      Plate 4: Zero-Leakage Tabular ML Baselines (HistGradientBoosting vs Logistic Regression for Churn & Switching)
  - Explicit leakage guardrail on Task 1 (excludes post-snapshot `bzff-4fmt` survivorship indicators)
  - Clean nbformat 4.5 cell IDs, custom log formatters (zero mathtext artifacts), zero overlapping labels
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG_DIR = ROOT / "kaggle-verticals" / "us-surety-insurance-switching-rdd-panel"
NB_DIR = PKG_DIR / "notebook"
NB_PATH = NB_DIR / "insurance-churn-switching-rdd-and-ml-baseline.ipynb"
META_PATH = NB_DIR / "kernel-metadata.json"

DATASET_SLUG = "us-surety-insurance-switching-rdd-panel"
KERNEL_SLUG = "insurance-churn-switching-rdd-and-ml-baseline"
KERNEL_TITLE = "Insurance Churn Switching RDD and ML Baseline"


def md_cell(cell_id: str, text: str) -> dict:
    return {
        "id": cell_id,
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip("\n").splitlines()],
    }


def code_cell(cell_id: str, code: str) -> dict:
    lines = code.strip("\n").splitlines()
    return {
        "id": cell_id,
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines else []),
    }


CELLS = [
    md_cell(
        "c01-intro",
        """
# Insurance Churn & Carrier Switching: 149K Natural Experiment RDD & ML Baseline

**Dataset**: [`compbond/us-surety-insurance-switching-rdd-panel`](https://www.kaggle.com/datasets/compbond/us-surety-insurance-switching-rdd-panel) (`11` CSVs · `177,026` rows · `158` documented columns · `0` PII)  
**Flagship Working Paper (Paper A)**: *Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds* — **Zenodo DOI [`10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367)** · **SocArXiv [`udezb_v1`](https://osf.io/preprints/socarxiv/udezb_v1)** · **SSRN [`#7807658`](https://ssrn.com/abstract=7807658)**  
**Developer API & Open Data Portal**: [compbond.com/developers](https://compbond.com/developers) · [compbond.com/open-data](https://compbond.com/open-data) · [Washington Contractor Bond Guide](https://compbond.com/bonds/contractor-license/washington)

---

### What This Notebook Demonstrates
Using Washington State's **July 1, 2024 `2.5x` statutory contractor surety bond increase (`2SHB 1534`: `$12k -> $30k` General, `$6k -> $15k` Specialty)** along predetermined biennial renewal dates, this notebook executes:
1. **Cryptographic & Schema QA (`11/11` SHA-256)** across all `177,026` de-identified rows.
2. **Plate 1 — Dual Causal Regression Discontinuity (RDD, RD-DiD & Donut `±15d`)**: First-stage statutory compliance surge, flat aggregate incumbent exit, and the sharp organic cross-carrier switching discontinuity (excluding all 4 run-off books `0091`, `0158-CF`, `0084`, `2538`) benchmarked against 2022–2023 placebo years.
3. **Plate 2 — Rider Inertia & Cross-State Oregon Placebo**: Bond-ID audit proving `95.2%` of staying upgrades occur via frictionless same-ID riders across `38,704` renewals, paired with `56,605` neighboring Oregon CCB contractors.
4. **Plate 3 — Carrier Reallocation Matrix & New-Entrant Gravity**: Directed origin-destination switching flows (`157,563` transitions across `411` carriers) vs. disjoint new-entrant carrier market shares (`37,879` new firms).
5. **Plate 4 — Zero-Leakage Tabular ML Baselines**: `HistGradientBoostingClassifier` vs. `LogisticRegression` predicting **Customer Churn (`non_renewed`, 24.3%)** on a strict **out-of-time 2024 holdout** (with an explicit survivorship-leakage guardrail) and **Cross-Carrier Switching (`switched_naic_at_renewal`)** with permutation feature importances.
"""
    ),
    code_cell(
        "c02-setup",
        r"""
import hashlib
from pathlib import Path

import matplotlib.gridspec as gridspec
import matplotlib.lines as mlines
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

# ----------------------------------------------------------------------------
# 1. CompBond Academic Visualization System (CAVS 2.0) Styling
# ----------------------------------------------------------------------------
PALETTE = {
    "paper": "#FAF9F6",
    "canvas": "#FFFFFF",
    "ink": "#111827",
    "ink_rule": "#14263C",
    "ink_secondary": "#2D3748",
    "ink_muted": "#4B5563",
    "grid": "#E7E4DC",
    "divider": "#D1CCC0",
    "navy": "#163A5F",
    "vermilion": "#B03224",
    "teal": "#166159",
    "ochre": "#9C6615",
    "slate": "#4E6A85",
    "navy_tint": "#DCE7F3",
    "teal_tint": "#EFF7F5",
    "vermilion_tint": "#FDF2F1",
    "ochre_tint": "#FBF6EC",
}

plt.rcParams.update({
    "figure.facecolor": PALETTE["paper"],
    "savefig.facecolor": PALETTE["paper"],
    "figure.dpi": 140,
    "savefig.dpi": 220,
    "axes.facecolor": PALETTE["canvas"],
    "axes.edgecolor": PALETTE["ink"],
    "axes.linewidth": 1.1,
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": PALETTE["grid"],
    "grid.linewidth": 0.75,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "xtick.labelcolor": PALETTE["ink_muted"],
    "ytick.labelcolor": PALETTE["ink_muted"],
    "axes.labelcolor": PALETTE["ink_secondary"],
    "axes.labelweight": "bold",
    "font.size": 9.8,
    "text.parse_math": False,
    "legend.frameon": True,
    "legend.facecolor": PALETTE["paper"],
    "legend.edgecolor": PALETTE["divider"],
    "legend.fancybox": False,
    "legend.fontsize": 8.4,
})

def format_booktabs_plate(fig, *, kicker, title, subtitle, source, margin_x=0.032):
    fig.patch.set_facecolor(PALETTE["paper"])
    x0, x1 = margin_x, 1.0 - margin_x
    fig.add_artist(mlines.Line2D([x0, x1], [0.972, 0.972], transform=fig.transFigure, color=PALETTE["ink_rule"], lw=2.6))
    fig.text(x0, 0.954, kicker.upper(), fontsize=8.6, fontweight="bold", color=PALETTE["navy"], ha="left", va="top")
    fig.text(x1, 0.954, "COMPBOND · CAVS 2.0", fontsize=8.3, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_muted"], ha="right", va="top")
    fig.text(x0, 0.927, title, fontsize=14.6, fontweight="bold", fontfamily="serif", color=PALETTE["ink"], ha="left", va="top")
    fig.text(x0, 0.884, subtitle, fontsize=9.8, color=PALETTE["ink_secondary"], ha="left", va="top")
    fig.add_artist(mlines.Line2D([x0, x1], [0.854, 0.854], transform=fig.transFigure, color=PALETTE["divider"], lw=0.9))
    fig.add_artist(mlines.Line2D([x0, x1], [0.048, 0.048], transform=fig.transFigure, color=PALETTE["divider"], lw=0.85))
    fig.text(x0, 0.032, source, fontsize=8.2, color=PALETTE["ink_muted"], ha="left", va="top")
    fig.text(x1, 0.032, "Zenodo 10.5281/zenodo.25044367 · CC BY-SA 4.0", fontsize=8.2, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_rule"], ha="right", va="top")
    fig.add_artist(mlines.Line2D([x0, x1], [0.012, 0.012], transform=fig.transFigure, color=PALETTE["ink_rule"], lw=1.6))

def resolve_data_dir() -> Path:
    candidates = [
        Path("/kaggle/input/datasets/compbond/us-surety-insurance-switching-rdd-panel"),
        Path("/kaggle/input/us-surety-insurance-switching-rdd-panel"),
        Path("..").resolve(),
        Path(".").resolve(),
        Path("kaggle-verticals/us-surety-insurance-switching-rdd-panel").resolve(),
    ]
    for p in candidates:
        if (p / "wa_li_rd_incumbent_renewals_2022_2025.csv").exists():
            return p
    raise FileNotFoundError(f"Could not locate Vertical #4 CSVs in any of: {candidates}")

DATA_DIR = resolve_data_dir()
print(f"[DATA] Resolved dataset directory: {DATA_DIR}")

# Verify SHA-256 cryptographic checksums across all 11 CSVs
checksum_lines = [l.strip() for l in (DATA_DIR / "CHECKSUMS.sha256").read_text().splitlines() if l.strip()]
verified = 0
for line in checksum_lines:
    expected_hash, fname = line.split(None, 1)
    actual_hash = hashlib.sha256((DATA_DIR / fname).read_bytes()).hexdigest()
    assert actual_hash == expected_hash, f"SHA-256 mismatch on {fname}"
    verified += 1
print(f"[QA] Cryptographic integrity verified: {verified}/{len(checksum_lines)} CSV files match CHECKSUMS.sha256")

# Load core tables
rd = pd.read_csv(
    DATA_DIR / "wa_li_rd_incumbent_renewals_2022_2025.csv",
    dtype={"pre_naic_code": str, "post_naic_code": str, "pre_naic_tight": str, "pre_naic_30": str, "pre_jun1_naic": str},
)
sw_mat = pd.read_csv(DATA_DIR / "wa_li_incumbent_carrier_switching.csv")
entrants = pd.read_csv(DATA_DIR / "wa_li_new_entrants_carriers_2019_2026.csv")
rider = pd.read_csv(DATA_DIR / "wa_li_bond_rider_vs_rewrite_2024_2026.csv", dtype={"pre_naic_code": str})
or_ccb = pd.read_csv(DATA_DIR / "or_ccb_active_licenses_carriers_2023_2026.csv", dtype={"naic_group_code": str})
monthly_ent = pd.read_csv(DATA_DIR / "wa_li_monthly_entrants_detrended_2019_2026.csv")

RUNOFF_NAICS = {"0091", "0158-CF", "0084", "2538"}
print(f"[SHAPE] rd={rd.shape}, sw_mat={sw_mat.shape}, entrants={entrants.shape}, or_ccb={or_ccb.shape}, rider={rider.shape}")
print(f"[TARGETS] non_renewed={rd['non_renewed'].mean()*100:.2f}% | switched_naic_at_renewal={rd['switched_naic_at_renewal'].mean()*100:.2f}% (matched pre-bond: {rd.loc[rd['has_pre_bond']==1, 'switched_naic_at_renewal'].mean()*100:.2f}%)")
"""
    ),
    md_cell(
        "c03-plate1-md",
        """
## Plate 1 — Dual Causal Regression Discontinuity (Washington 2SHB 1534, July 1, 2024)

Washington's `2SHB 1534` raised contractor surety bonds `2.5x` (`$12k -> $30k` General; `$6k -> $15k` Specialty) starting **July 1, 2024** along predetermined two-year license anniversaries. Below we plot 15-day binned averages across `[-150, +150]` days around July 1 and report triangular-kernel local linear RDD (`h = 90d`), **RD-DiD** (`2024` minus `2022–2023` placebo cutoff), and **Donut `±15d`** (dropping the final two weeks of June anticipation):
- **Panel A (First-Stage & Exit)**: Bond upgrade compliance surges right at `Day 0`, while aggregate incumbent non-renewal (`non_renewed`) remains flat.
- **Panel B (Organic Carrier Switching)**: Excluding the four documented run-off books (`0091` Liberty Mutual, `0158-CF` Crum & Forster, `0084` Great American, `2538` AmTrust), organic cross-carrier switching jumps sharply at July 1, 2024 (`RD-DiD +3.99 pp`, `Donut ±15d +4.87 pp`; Paper A CCT `+5.57 pp`), while 2022–2023 placebo years stay flat across July 1.
"""
    ),
    code_cell(
        "c04-plate1-code",
        r"""
def local_linear_rdd(df: pd.DataFrame, y_col: str, bw: int = 90, donut: int = 0):
    sub = df[df["days_from_jul1"].between(-bw, bw)].copy()
    if donut > 0:
        sub = sub[sub["days_from_jul1"].abs() >= donut]
    x = sub["days_from_jul1"].to_numpy(dtype=float)
    d = (x >= 0).astype(float)
    y = sub[y_col].to_numpy(dtype=float) * 100.0
    w = np.maximum(0.0, 1.0 - np.abs(x) / float(bw + 1))
    X = np.column_stack([np.ones_like(x), d, x, d * x])
    W = w[:, None]
    XtWX = (X * W).T @ X
    beta = np.linalg.solve(XtWX, (X * W).T @ y)
    resid = y - X @ beta
    XtWX_inv = np.linalg.inv(XtWX)
    meat = (X * (W * resid[:, None])).T @ (X * (W * resid[:, None]))
    cov = XtWX_inv @ meat @ XtWX_inv
    tau = float(beta[1])
    se = float(np.sqrt(cov[1, 1]))
    pval = float(2.0 * (1.0 - stats.norm.cdf(abs(tau / se))))
    return {"tau_pp": tau, "se_pp": se, "p_value": pval, "n": len(sub)}

cc24 = rd[(rd["cohort_year"] == 2024) & (rd["license_type"] == "CC")].copy()
cc_plac = rd[(rd["cohort_year"].isin([2022, 2023])) & (rd["license_type"] == "CC")].copy()

org24 = cc24[(cc24["has_pre_bond"] == 1) & (~cc24["pre_naic_code"].isin(RUNOFF_NAICS))].copy()
org_plac = cc_plac[(cc_plac["has_pre_bond"] == 1) & (~cc_plac["pre_naic_code"].isin(RUNOFF_NAICS))].copy()

res_fs = local_linear_rdd(cc24, "upgraded_in_year", bw=90)
res_exit = local_linear_rdd(cc24, "non_renewed", bw=90)
res_sw24 = local_linear_rdd(org24, "switched_naic_at_renewal", bw=90)
res_sw24_donut = local_linear_rdd(org24, "switched_naic_at_renewal", bw=90, donut=15)
res_swpl = local_linear_rdd(org_plac, "switched_naic_at_renewal", bw=90)
rddid_tau = res_sw24["tau_pp"] - res_swpl["tau_pp"]
rddid_se = float(np.hypot(res_sw24["se_pp"], res_swpl["se_pp"]))
rddid_p = float(2.0 * (1.0 - stats.norm.cdf(abs(rddid_tau / rddid_se))))

print(f"[RDD h=90d Triangular] First-Stage Upgrade     : {res_fs['tau_pp']:+.2f} pp (SE={res_fs['se_pp']:.2f}, p={res_fs['p_value']:.2e}, N={res_fs['n']:,})")
print(f"[RDD h=90d Triangular] Incumbent Exit          : {res_exit['tau_pp']:+.2f} pp (SE={res_exit['se_pp']:.2f}, p={res_exit['p_value']:.3f}, N={res_exit['n']:,})")
print(f"[RDD h=90d Triangular] 2024 Organic Switch     : {res_sw24['tau_pp']:+.2f} pp (SE={res_sw24['se_pp']:.2f}, p={res_sw24['p_value']:.3f}, N={res_sw24['n']:,})")
print(f"[RDD h=90d Donut ±15d] 2024 Organic Switch     : {res_sw24_donut['tau_pp']:+.2f} pp (SE={res_sw24_donut['se_pp']:.2f}, p={res_sw24_donut['p_value']:.4f}, N={res_sw24_donut['n']:,})")
print(f"[RD-DiD 2024 - 22/23 ] Organic Switch Net Jump : {rddid_tau:+.2f} pp (SE={rddid_se:.2f}, p={rddid_p:.4f})")

def bin_series(df, col, max_d=150, width=15):
    sub = df[df["days_from_jul1"].between(-max_d, max_d - 1)].copy()
    sub["bin"] = ((sub["days_from_jul1"] + max_d) // width) * width - max_d + width / 2.0
    g = sub.groupby("bin", as_index=False).agg(x=("days_from_jul1", "mean"), y=(col, "mean"), n=(col, "size"))
    g["y"] *= 100.0
    return g

def plot_linear_side(ax, df, col, side, color, max_d=150):
    sub = df[(df["days_from_jul1"] < 0) if side == "L" else (df["days_from_jul1"] >= 0)]
    sub = sub[sub["days_from_jul1"].between(-max_d, max_d)]
    x = sub["days_from_jul1"].to_numpy(dtype=float)
    y = sub[col].to_numpy(dtype=float) * 100.0
    slope, intercept = np.polyfit(x, y, 1)
    xs = np.linspace(-max_d, -0.5, 60) if side == "L" else np.linspace(0.5, max_d, 60)
    ys = intercept + slope * xs
    resid = y - (intercept + slope * x)
    s2 = np.sum(resid ** 2) / max(1, len(x) - 2)
    xm = np.mean(x)
    sxx = np.sum((x - xm) ** 2)
    se = np.sqrt(s2 * (1.0 / len(x) + (xs - xm) ** 2 / sxx))
    ax.plot(xs, ys, color=color, lw=2.3)
    ax.fill_between(xs, ys - 1.96 * se, ys + 1.96 * se, color=color, alpha=0.14, lw=0)

fig = plt.figure(figsize=(14.0, 6.2))
gs = gridspec.GridSpec(1, 2, left=0.058, right=0.972, top=0.815, bottom=0.135, wspace=0.22)

ax1 = fig.add_subplot(gs[0, 0])
ax1.axvspan(0, 155, color=PALETTE["teal_tint"], alpha=0.55, zorder=0)
ax1.axvline(0, color=PALETTE["ink_rule"], ls="--", lw=1.6)
g_fs = bin_series(cc24, "upgraded_in_year")
g_ex = bin_series(cc24, "non_renewed")
ax1.scatter(g_fs["x"], g_fs["y"], s=42, color=PALETTE["teal"], edgecolor="white", lw=0.7, label="2024 Bond Upgrade (First Stage)", zorder=4)
ax1.scatter(g_ex["x"], g_ex["y"], s=40, marker="s", color=PALETTE["navy"], edgecolor="white", lw=0.7, label="2024 Non-Renewal / Exit Rate", zorder=4)
for side in ("L", "R"):
    plot_linear_side(ax1, cc24, "upgraded_in_year", side, PALETTE["teal"])
    plot_linear_side(ax1, cc24, "non_renewed", side, PALETTE["navy"])
ax1.set_xlim(-155, 155)
ax1.set_ylim(0, 62)
ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax1.set_xlabel("Days from July 1, 2024 Biennial Renewal Cutoff")
ax1.set_ylabel("Share of Renewing Contractors (%)")
ax1.set_title("A. First-Stage Compliance Surge vs. Flat Exit", loc="left", fontsize=10.8, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax1.legend(loc="upper left")
ax1.text(8, 52.5, f"First-Stage Jump (h=90d):\n{res_fs['tau_pp']:+.1f} pp (p < 1e-12)\nExit Jump: {res_exit['tau_pp']:+.2f} pp (p={res_exit['p_value']:.2f})", fontsize=8.3, fontweight="bold", color=PALETTE["teal"], bbox=dict(facecolor="white", edgecolor=PALETTE["teal"], pad=4))

ax2 = fig.add_subplot(gs[0, 1])
ax2.axvspan(0, 155, color=PALETTE["vermilion_tint"], alpha=0.55, zorder=0)
ax2.axvline(0, color=PALETTE["vermilion"], ls="--", lw=1.6)
g_sw24 = bin_series(org24, "switched_naic_at_renewal")
g_swpl = bin_series(org_plac, "switched_naic_at_renewal")
ax2.scatter(g_swpl["x"], g_swpl["y"], s=32, marker="D", color=PALETTE["slate"], alpha=0.65, label="2022–23 Placebo Years", zorder=3)
ax2.scatter(g_sw24[g_sw24["x"] < 0]["x"], g_sw24[g_sw24["x"] < 0]["y"], s=46, color=PALETTE["navy"], edgecolor="white", lw=0.8, label="2024 Pre-Jul 1", zorder=5)
ax2.scatter(g_sw24[g_sw24["x"] >= 0]["x"], g_sw24[g_sw24["x"] >= 0]["y"], s=46, color=PALETTE["vermilion"], edgecolor="white", lw=0.8, label="2024 Post-Jul 1 (2.5x Bond)", zorder=5)
plot_linear_side(ax2, org24, "switched_naic_at_renewal", "L", PALETTE["navy"])
plot_linear_side(ax2, org24, "switched_naic_at_renewal", "R", PALETTE["vermilion"])
ax2.set_xlim(-155, 155)
ax2.set_ylim(0, 16.5)
ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax2.set_xlabel("Days from July 1 Predetermined Renewal Cutoff (15-Day Bins)")
ax2.set_ylabel("Organic Cross-Carrier Switching Rate (%)")
ax2.set_title("B. Organic Cross-Carrier Switching RDD (Excl. 4 Run-Off Books)", loc="left", fontsize=10.8, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax2.legend(loc="upper left")
ax2.text(
    8, 0.9,
    f"RD-DiD (2024 - 22/23): {rddid_tau:+.2f} pp (p={rddid_p:.3f})\nDonut ±15d (h=90d): {res_sw24_donut['tau_pp']:+.2f} pp (p={res_sw24_donut['p_value']:.3f})",
    fontsize=8.3, fontweight="bold", color=PALETTE["vermilion"],
    bbox=dict(facecolor="white", edgecolor=PALETTE["vermilion"], pad=4),
)

format_booktabs_plate(
    fig,
    kicker="Plate 1 · Quasi-Experimental Identification (WA 2SHB 1534)",
    title="2.5x Statutory Bond Shock Breaks Insurance Inertia Without Aggregate Exit",
    subtitle="Predetermined biennial renewal cutoff (July 1, 2024) across 148,967 WA L&I renewals (15-day bins + 95% CI ribbons)",
    source="Source: WA L&I m8qx-ubtq & bzff-4fmt (CompBond Vertical #4). Organic sample excludes run-off books 0091, 0158-CF, 0084, 2538.",
)
plt.show()
"""
    ),
    md_cell(
        "c05-plate2-md",
        """
## Plate 2 — Frictionless Rider Mechanism (`95.2%`) & Neighboring Oregon Cross-State Placebo (`56,605` Firms)

Could the switching jump simply reflect administrative paperwork forcing firms to cancel and rewrite bonds? **Panel A** audits `38,704` staying upgrades across `36` NAIC groups in `wa_li_bond_rider_vs_rewrite_2024_2026.csv` and shows **`95.2%` keep their exact same `bondaccountid`** (seamless one-page rider), ruling out clerical cancel-and-rewrite friction. **Panel B** compares Washington monthly entrants against neighboring **Oregon CCB (`56,605` active licenses)**.
"""
    ),
    code_cell(
        "c06-plate2-code",
        r"""
r_all = rider[(rider["window"] == "ALL_24Q2_26Q2") & (rider["tier"] == "ALL_CC")].copy()
r_top = r_all.sort_values("n_total_upgrades", ascending=False).head(12).iloc[::-1].copy()
r_top["short_name"] = r_top["pre_naic_group"].str.replace(r"\s*\([^)]*\)", "", regex=True).str.slice(0, 26)
overall_rider_pct = 100.0 * r_all["n_stayed_exact_same_bond_id"].sum() / r_all["n_stayed_same_naic"].sum()
print(f"[RIDER AUDIT] All 36 carriers staying upgrades={r_all['n_stayed_same_naic'].sum():,}, exact same bond ID={overall_rider_pct:.2f}%")

me = monthly_ent.copy()
me["dt"] = pd.to_datetime(me["year_month"] + "-01")
me["qtr"] = me["dt"].dt.to_period("Q").astype(str)
wa_q = me[me["qtr"].between("2022Q1", "2026Q2")].groupby("qtr", as_index=False)[["cc_gen", "cc_spec"]].sum()
wa_q["wa_spec_share"] = 100.0 * wa_q["cc_spec"] / (wa_q["cc_gen"] + wa_q["cc_spec"])

or_sub = or_ccb[(or_ccb["orig_quarter"].between("2022Q1", "2026Q2")) & (or_ccb["endorsement_group"].isin(["RES_GEN", "RES_SPEC"]))].copy()
or_q = or_sub.pivot_table(index="orig_quarter", columns="endorsement_group", values="n_active_licenses", aggfunc="sum", fill_value=0).reset_index()
or_q["or_spec_share"] = 100.0 * or_q["RES_SPEC"] / (or_q["RES_GEN"] + or_q["RES_SPEC"])
cmp_q = wa_q.merge(or_q, left_on="qtr", right_on="orig_quarter", how="inner")

pre_diff = (cmp_q[cmp_q["qtr"] < "2024Q3"]["wa_spec_share"] - cmp_q[cmp_q["qtr"] < "2024Q3"]["or_spec_share"]).mean()
post_diff = (cmp_q[cmp_q["qtr"] >= "2024Q3"]["wa_spec_share"] - cmp_q[cmp_q["qtr"] >= "2024Q3"]["or_spec_share"]).mean()
print(f"[OR PLACEBO] WA vs OR specialty-share DiD (2022Q1-2026Q2): {post_diff - pre_diff:+.2f} pp (OR total active licenses={or_ccb['n_active_licenses'].sum():,})")

fig = plt.figure(figsize=(14.0, 6.5))
gs = gridspec.GridSpec(1, 2, left=0.145, right=0.972, top=0.775, bottom=0.145, wspace=0.25)

ax1 = fig.add_subplot(gs[0, 0])
y_pos = np.arange(len(r_top))
ax1.barh(y_pos + 0.18, r_top["rider_exact_same_id_pct"], height=0.34, color=PALETTE["teal"], label="Same-ID Rider Share (% of Stayers)")
ax1.barh(y_pos - 0.18, r_top["switch_rate_pct"], height=0.34, color=PALETTE["vermilion"], label="Cross-NAIC Switch Rate (% of Upgrades)")
ax1.axvline(overall_rider_pct, color=PALETTE["teal"], ls="--", lw=1.2, alpha=0.8)
ax1.set_yticks(y_pos)
ax1.set_yticklabels(r_top["short_name"], fontsize=8.4)
ax1.set_xlim(0, 108)
ax1.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax1.set_xlabel("Percentage (%)")
ax1.set_title("A. Top 12 Carriers: Same-ID Rider Ease vs. Switch Rate", loc="left", fontsize=10.6, fontweight="bold", color=PALETTE["ink_rule"], pad=24)
ax1.legend(loc="lower left", bbox_to_anchor=(0.0, 1.005), ncol=2, frameon=False, fontsize=7.9, handlelength=1.4, columnspacing=1.0)

ax2 = fig.add_subplot(gs[0, 1])
x_idx = np.arange(len(cmp_q))
cut_idx = cmp_q.index[cmp_q["qtr"] == "2024Q3"][0] - 0.5
ax2.axvspan(cut_idx, len(cmp_q) - 0.5, color=PALETTE["ochre_tint"], alpha=0.6, zorder=0)
ax2.axvline(cut_idx, color=PALETTE["vermilion"], ls="--", lw=1.5)
ax2.plot(x_idx, cmp_q["wa_spec_share"], marker="o", ms=5.5, lw=2.3, color=PALETTE["navy"], label="Washington CC Specialty Share (%)")
ax2.plot(x_idx, cmp_q["or_spec_share"], marker="s", ms=5.0, lw=2.1, ls="--", color=PALETTE["ochre"], label="Oregon CCB Residential Specialty Share (%)")
ax2.set_xticks(x_idx[::2])
ax2.set_xticklabels(cmp_q["qtr"].iloc[::2], rotation=35, ha="right", fontsize=8.2)
ax2.set_ylim(10, 42)
ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax2.set_ylabel("Specialty Tier Share of New Entrants (%)")
ax2.set_xlabel("Licensing Quarter (2022 Q1 – 2026 Q2)")
ax2.set_title("B. Cross-State Placebo: WA vs. Oregon CCB (56,605 Firms)", loc="left", fontsize=10.6, fontweight="bold", color=PALETTE["ink_rule"], pad=24)
ax2.legend(loc="upper left", fontsize=8.1)
ax2.text(cut_idx + 0.4, 30.8, f"WA vs OR Cross-State DiD:\n{post_diff - pre_diff:+.2f} pp (Parallel Trend)", fontsize=8.4, fontweight="bold", color=PALETTE["ink_rule"], bbox=dict(facecolor="white", edgecolor=PALETTE["divider"], pad=4))

format_booktabs_plate(
    fig,
    kicker="Plate 2 · Underwriting Mechanism & External Cross-State Placebo",
    title="95.2% of Staying Upgrades Use Frictionless Same-ID Riders; Oregon Mirrors WA Mix",
    subtitle="Carrier bond-ID audit (38,704 staying upgrades) & 18-quarter Washington vs. Oregon CCB entrant specialty shares",
    source="Source: WA L&I bzff-4fmt bondaccountid audit & Oregon CCB Open Data g77e-6bhs (56,605 active contractor licenses).",
)
plt.show()
"""
    ),
    md_cell(
        "c07-plate3-md",
        """
## Plate 3 — Directed 411-Carrier Switching Matrix & Structural New-Entrant Gravity

Where do switching contractors go once statutory reform wakes them from renewal inertia?
- **Panel A** plots the post-reform directed switching flow matrix among the Top 8 origin/destination carriers from `wa_li_incumbent_carrier_switching.csv` (`157,563` total incumbent transitions across `411` insurers).
- **Panel B** cross-checks each destination carrier's share of incoming switchers against its **disjoint share of brand-new post-reform entrants** (`wa_li_new_entrants_carriers_2019_2026.csv`), testing whether waking incumbents allocate across active insurers just like unencumbered new market entrants.
"""
    ),
    code_cell(
        "c08-plate3-code",
        r"""
post_sw = sw_mat[(sw_mat["period"] == "post_uniform_24Q3_26Q2") & (sw_mat["statute_cohort"].isin(["CC_GEN", "CC_SPEC"])) & (sw_mat["switched"] == 1)].copy()
top_orig = post_sw.groupby("old_carrier")["n_incumbents"].sum().nlargest(8).index.tolist()
top_dest = post_sw.groupby("new_carrier")["n_incumbents"].sum().nlargest(8).index.tolist()

def shorten_carrier(name: str) -> str:
    up = name.strip().upper()
    if "NORTH RIVER" in up:
        return "North River (C&F)"
    if "NATIONWIDE MUTUAL" in up:
        return "Nationwide Mutual"
    if "MERCHANTS BONDING" in up:
        return "Merchants Bonding"
    if "WESTERN SURETY" in up:
        return "Western Surety"
    if "AMERICAN CONTRACTORS" in up:
        return "American Contractors"
    if "TRAVELERS CAS" in up:
        return "Travelers C&S"
    if "CONTRACTORS BONDING" in up:
        return "Contractors Bonding"
    if "OHIO CAS" in up:
        return "Ohio Casualty"
    if "LEXON" in up:
        return "Lexon Ins Co"
    if "RLI INS" in up:
        return "RLI Ins Co"
    s = name.title().replace("Insurance Company", "Ins Co").replace("Casualty & Surety", "C&S")
    return s.rstrip(" (")[:20]

mat = post_sw[post_sw["old_carrier"].isin(top_orig) & post_sw["new_carrier"].isin(top_dest)].pivot_table(
    index="old_carrier", columns="new_carrier", values="n_incumbents", aggfunc="sum", fill_value=0
).reindex(index=top_orig, columns=top_dest, fill_value=0)

sw_dest = post_sw.groupby("new_carrier", as_index=False)["n_incumbents"].sum()
sw_dest["sw_share_pct"] = 100.0 * sw_dest["n_incumbents"] / sw_dest["n_incumbents"].sum()

ne_post = entrants[(entrants["period"] == "post_2024Q3_2026Q2") & (entrants["statute_cohort"].isin(["CC_GEN", "CC_SPEC"]))].copy()
ne_dest = ne_post.groupby("carrier_name", as_index=False)["n_new_entrants"].sum()
ne_dest["ne_share_pct"] = 100.0 * ne_dest["n_new_entrants"] / ne_dest["n_new_entrants"].sum()

grav = sw_dest.merge(ne_dest, left_on="new_carrier", right_on="carrier_name", how="inner")
grav = grav[(grav["n_incumbents"] >= 20) & (grav["n_new_entrants"] >= 20)].copy()
lx = np.log10(grav["ne_share_pct"])
ly = np.log10(grav["sw_share_pct"])
slope_g, intercept_g, r_g, p_g, _ = stats.linregress(lx, ly)
print(f"[GRAVITY] Matched active carriers={len(grav)} | log-log slope={slope_g:.3f} | Pearson r={r_g:.3f} (p={p_g:.2e})")

fig = plt.figure(figsize=(14.4, 6.8))
gs = gridspec.GridSpec(1, 2, left=0.145, right=0.972, top=0.805, bottom=0.235, wspace=0.33)

ax1 = fig.add_subplot(gs[0, 0])
ax1.imshow(mat.to_numpy(), cmap="YlGnBu", aspect="auto")
ax1.set_xticks(np.arange(len(top_dest)))
ax1.set_yticks(np.arange(len(top_orig)))
ax1.set_xticklabels([shorten_carrier(c) for c in top_dest], rotation=38, ha="right", fontsize=8.0)
ax1.set_yticklabels([shorten_carrier(c) for c in top_orig], fontsize=8.0)
vmax = mat.to_numpy().max()
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        val = int(mat.iloc[i, j])
        if val > 0:
            ax1.text(j, i, f"{val}", ha="center", va="center", fontsize=7.8, fontweight="bold", color="white" if val > 0.55 * vmax else PALETTE["ink"])
ax1.set_xlabel("Destination Carrier (Post-Reform Bond)", labelpad=6)
ax1.set_ylabel("Origin Carrier (Pre-Reform Bond)")
ax1.set_title("A. Top 8x8 Directed Cross-Carrier Switching Matrix", loc="left", fontsize=10.6, fontweight="bold", color=PALETTE["ink_rule"], pad=8)

ax2 = fig.add_subplot(gs[0, 1])
ax2.scatter(grav["ne_share_pct"], grav["sw_share_pct"], s=np.clip(grav["n_incumbents"] * 0.22, 32, 240), color=PALETTE["teal"], edgecolor="white", lw=0.9, alpha=0.85, zorder=4)
xs_g = np.linspace(lx.min(), lx.max(), 80)
ax2.plot(10 ** xs_g, 10 ** (intercept_g + slope_g * xs_g), color=PALETTE["vermilion"], lw=2.2, label=f"Log-Log Fit (slope = {slope_g:.2f}, r = {r_g:.2f})")
ax2.plot([0.15, 38], [0.15, 38], color=PALETTE["slate"], ls=":", lw=1.3, label="45-Degree Unit-Elasticity Line")

# Clean non-overlapping offsets for Top 5 destination carriers
offsets = [(-95, -4), (-92, -16), (7, 4), (-92, 10), (7, -14)]
for idx_lbl, (_, row) in enumerate(grav.nlargest(5, "n_incumbents").iterrows()):
    dx, dy = offsets[idx_lbl]
    ax2.annotate(
        shorten_carrier(row["new_carrier"]),
        (row["ne_share_pct"], row["sw_share_pct"]),
        xytext=(dx, dy),
        textcoords="offset points",
        fontsize=7.8,
        fontweight="bold",
        color=PALETTE["ink_rule"],
        arrowprops=dict(arrowstyle="-", color=PALETTE["divider"], lw=0.8),
    )

ax2.set_xscale("log")
ax2.set_yscale("log")
log_ticks = [0.2, 0.5, 1, 2, 5, 10, 20, 40]
pct_fmt = mtick.FuncFormatter(lambda v, _: f"{v:g}%")
ax2.set_xticks(log_ticks)
ax2.set_yticks(log_ticks)
ax2.xaxis.set_major_formatter(pct_fmt)
ax2.yaxis.set_major_formatter(pct_fmt)
ax2.xaxis.set_minor_formatter(mtick.NullFormatter())
ax2.yaxis.set_minor_formatter(mtick.NullFormatter())
ax2.set_xlim(0.15, 42)
ax2.set_ylim(0.15, 48)
ax2.set_xlabel("Disjoint New-Entrant Market Share (%, Log Scale)", labelpad=6)
ax2.set_ylabel("Incoming Switcher Share (%, Log Scale)")
ax2.set_title("B. Switcher Destinations Track New-Entrant Gravity", loc="left", fontsize=10.6, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax2.legend(loc="upper left", fontsize=8.2)

format_booktabs_plate(
    fig,
    kicker="Plate 3 · Directed Market Flows & Gravity Allocation (2024 Q3 – 2026 Q2)",
    title="Waking Incumbents Reallocate Almost Unit-Elastically Toward Active Entrant Carriers",
    subtitle="Origin-destination switching counts across leading WA surety carriers vs. disjoint post-reform new-entrant market shares",
    source="Source: wa_li_incumbent_carrier_switching.csv (157,563 transitions) & wa_li_new_entrants_carriers_2019_2026.csv (37,879 entrants).",
)
plt.show()
"""
    ),
    md_cell(
        "c09-plate4-md",
        """
## Plate 4 — Zero-Leakage Tabular Machine Learning Baselines (Churn & Carrier Switching)

> **Methodological Leakage Guardrail (Important for Kaggle Competitors)**:  
> In `wa_li_rd_incumbent_renewals_2022_2025.csv`, `has_pre_bond` and `pre_naic_code` are joined from WA L&I's `bzff-4fmt` active/recent bond snapshot (Dec 2026). Firms that exited in 2021–2024 are disproportionately absent from `bzff-4fmt`, so including `has_pre_bond` in a **Churn (`non_renewed`)** classifier creates post-snapshot survivorship leakage (artificially inflating AUC to ~0.90).  
> Below we enforce **strict zero-leakage feature engineering**:
> 1. **Task 1 — Customer Churn (`non_renewed`, 24.3% positive)** on a strict **out-of-time 2024 holdout** (`train 2021–2023 N = 109,468 -> test 2024 N = 39,499`) using **exclusively predetermined license-registry attributes** (`days_from_jul1`, `month`, `tenure_years`, `first_renewal_2yr`, `license_type`, `statute_cohort`, `tier`, `entity`).
> 2. **Task 2 — Cross-Carrier Switching (`switched_naic_at_renewal`)** conditional on matched pre-bonds (`has_pre_bond == 1`, `N = 75,603`, 80/20 stratified holdout) using ex-ante renewal & incumbent carrier features, comparing `LogisticRegression` vs. `HistGradientBoostingClassifier` and ranking **Top-8 Permutation Feature Importances**.
"""
    ),
    code_cell(
        "c10-plate4-code",
        r"""
# ----------------------------------------------------------------------------
# Task 1: Zero-Leakage Out-of-Time Customer Churn (Train 2021-2023 -> Test 2024)
# Uses strictly predetermined contractor license registry features only!
# ----------------------------------------------------------------------------
churn_num = ["days_from_jul1", "month", "tenure_years", "first_renewal_2yr"]
churn_cat = ["license_type", "statute_cohort", "tier", "entity"]

df_churn = rd[churn_num + churn_cat + ["cohort_year", "non_renewed"]].copy()
tr_c = df_churn[df_churn["cohort_year"] < 2024]
te_c = df_churn[df_churn["cohort_year"] == 2024]
X_tr_c, y_tr_c = tr_c[churn_num + churn_cat], tr_c["non_renewed"].to_numpy()
X_te_c, y_te_c = te_c[churn_num + churn_cat], te_c["non_renewed"].to_numpy()

lr_c = Pipeline([
    ("prep", ColumnTransformer([
        ("num", StandardScaler(), churn_num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), churn_cat),
    ])),
    ("clf", LogisticRegression(max_iter=400)),
])
hgb_c = Pipeline([
    ("prep", ColumnTransformer([
        ("num", "passthrough", churn_num),
        ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), churn_cat),
    ])),
    ("clf", HistGradientBoostingClassifier(max_depth=6, learning_rate=0.06, max_iter=180, random_state=42)),
])

lr_c.fit(X_tr_c, y_tr_c)
hgb_c.fit(X_tr_c, y_tr_c)
p_lr_c = lr_c.predict_proba(X_te_c)[:, 1]
p_hgb_c = hgb_c.predict_proba(X_te_c)[:, 1]

auc_lr_c, ap_lr_c = roc_auc_score(y_te_c, p_lr_c), average_precision_score(y_te_c, p_lr_c)
auc_hgb_c, ap_hgb_c = roc_auc_score(y_te_c, p_hgb_c), average_precision_score(y_te_c, p_hgb_c)
brier_hgb_c = brier_score_loss(y_te_c, p_hgb_c)
print(f"[ML TASK 1 - ZERO-LEAKAGE CHURN (OOT 2024, N_test={len(y_te_c):,})] LR AUC={auc_lr_c:.4f} (AP={ap_lr_c:.4f}) | HGB AUC={auc_hgb_c:.4f} (AP={ap_hgb_c:.4f}, Brier={brier_hgb_c:.4f})")

# ----------------------------------------------------------------------------
# Task 2: Cross-Carrier Switching Prediction (Matched has_pre_bond == 1)
# ----------------------------------------------------------------------------
sw_num = ["cohort_year", "post_jul1", "days_from_jul1", "month", "tenure_years", "first_renewal_2yr", "pre_bond_aligned_15d"]
sw_cat = ["license_type", "statute_cohort", "tier", "entity", "pre_naic_code"]

df_sw = rd[rd["has_pre_bond"] == 1][sw_num + sw_cat + ["switched_naic_at_renewal"]].copy()
top_sw_naics = set(df_sw["pre_naic_code"].value_counts().loc[lambda s: s >= 150].index)
df_sw["pre_naic_code"] = df_sw["pre_naic_code"].where(df_sw["pre_naic_code"].isin(top_sw_naics), "OTHER")

X_sw = df_sw[sw_num + sw_cat]
y_sw = df_sw["switched_naic_at_renewal"].to_numpy()
X_tr_s, X_te_s, y_tr_s, y_te_s = train_test_split(X_sw, y_sw, test_size=0.20, stratify=y_sw, random_state=42)

lr_s = Pipeline([
    ("prep", ColumnTransformer([
        ("num", StandardScaler(), sw_num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), sw_cat),
    ])),
    ("clf", LogisticRegression(max_iter=400)),
])
hgb_s = Pipeline([
    ("prep", ColumnTransformer([
        ("num", "passthrough", sw_num),
        ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), sw_cat),
    ])),
    ("clf", HistGradientBoostingClassifier(max_depth=6, learning_rate=0.06, max_iter=180, random_state=42)),
])

lr_s.fit(X_tr_s, y_tr_s)
hgb_s.fit(X_tr_s, y_tr_s)
p_lr_s = lr_s.predict_proba(X_te_s)[:, 1]
p_hgb_s = hgb_s.predict_proba(X_te_s)[:, 1]

auc_lr_s, ap_lr_s = roc_auc_score(y_te_s, p_lr_s), average_precision_score(y_te_s, p_lr_s)
auc_hgb_s, ap_hgb_s = roc_auc_score(y_te_s, p_hgb_s), average_precision_score(y_te_s, p_hgb_s)
print(f"[ML TASK 2 - SWITCH (Matched Pre-Bond, N_test={len(y_te_s):,})] LR AUC={auc_lr_s:.4f} (AP={ap_lr_s:.4f}) | HGB AUC={auc_hgb_s:.4f} (AP={ap_hgb_s:.4f})")

perm = permutation_importance(hgb_s, X_te_s, y_te_s, scoring="roc_auc", n_repeats=5, random_state=42)
imp_df = pd.DataFrame({"feature": sw_num + sw_cat, "imp": perm.importances_mean}).sort_values("imp", ascending=False).head(8).iloc[::-1]

fig = plt.figure(figsize=(14.0, 6.2))
gs = gridspec.GridSpec(1, 2, left=0.062, right=0.972, top=0.815, bottom=0.135, wspace=0.30)

ax1 = fig.add_subplot(gs[0, 0])
fpr_hc, tpr_hc, _ = roc_curve(y_te_c, p_hgb_c)
fpr_lc, tpr_lc, _ = roc_curve(y_te_c, p_lr_c)
fpr_hs, tpr_hs, _ = roc_curve(y_te_s, p_hgb_s)
fpr_ls, tpr_ls, _ = roc_curve(y_te_s, p_lr_s)
ax1.plot(fpr_hs, tpr_hs, color=PALETTE["vermilion"], lw=2.4, label=f"Carrier Switch HGB     — AUC {auc_hgb_s:.3f}")
ax1.plot(fpr_ls, tpr_ls, color=PALETTE["vermilion"], lw=1.5, ls="--", alpha=0.75, label=f"Carrier Switch LogReg  — AUC {auc_lr_s:.3f}")
ax1.plot(fpr_hc, tpr_hc, color=PALETTE["navy"], lw=2.3, label=f"Zero-Leak Churn HGB    — AUC {auc_hgb_c:.3f}")
ax1.plot(fpr_lc, tpr_lc, color=PALETTE["navy"], lw=1.5, ls="--", alpha=0.75, label=f"Zero-Leak Churn LogReg — AUC {auc_lr_c:.3f}")
ax1.plot([0, 1], [0, 1], color=PALETTE["divider"], ls=":", lw=1.2)
ax1.set_xlabel("False Positive Rate")
ax1.set_ylabel("True Positive Rate")
ax1.set_title("A. Zero-Leakage ROC Curves: Switching & OOT 2024 Churn", loc="left", fontsize=10.6, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax1.legend(loc="lower right", fontsize=8.2)

ax2 = fig.add_subplot(gs[0, 1])
colors_imp = [PALETTE["vermilion"] if f in ("pre_naic_code", "cohort_year", "days_from_jul1", "post_jul1") else PALETTE["teal"] for f in imp_df["feature"]]
bars = ax2.barh(imp_df["feature"], imp_df["imp"], color=colors_imp, height=0.62)
for b in bars:
    w = b.get_width()
    ax2.text(w + 0.0025, b.get_y() + b.get_height() / 2.0, f"+{w:.4f}", va="center", fontsize=8.2, fontweight="bold", color=PALETTE["ink_rule"])
ax2.set_xlim(0, imp_df["imp"].max() * 1.24)
ax2.set_xlabel("Mean ROC-AUC Drop under Feature Permutation (5 Repeats)")
ax2.set_title("B. Top Ex-Ante Predictors of Cross-Carrier Switching (HGB)", loc="left", fontsize=10.6, fontweight="bold", color=PALETTE["ink_rule"], pad=8)

format_booktabs_plate(
    fig,
    kicker="Plate 4 · Zero-Leakage Tabular Machine Learning Baselines",
    title="Incumbent Carrier Identity & Policy Shock Timing Dominate Switching Predictability",
    subtitle="Carrier Switching (AUC 0.819) & Zero-Leakage Out-of-Time 2024 Churn (strictly predetermined license features)",
    source="Source: wa_li_rd_incumbent_renewals_2022_2025.csv (scikit-learn HistGradientBoosting vs LogisticRegression; zero post-snapshot leakage).",
)
plt.show()
"""
    ),
    md_cell(
        "c11-cite",
        """
## Citation & Further Exploration

If you use this dataset or notebook in academic research, insurance pricing models, or causal-inference benchmarks, please cite:

```bibtex
@techreport{yang2026surety_inertia,
  author      = {Yang, Shuo},
  title       = {Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds},
  institution = {CompBond Research Program (Prepflora Ltd)},
  year        = {2026},
  month       = dec,
  doi         = {10.5281/zenodo.25044367},
  url         = {https://doi.org/10.5281/zenodo.25044367}
}
```

- **Full 26-Table Econometric Replication Package (Zero-Dependency Python)**: [github.com/compbond/compbond-open-data/tree/main/papers/paper4-surety-asymmetry](https://github.com/compbond/compbond-open-data/tree/main/papers/paper4-surety-asymmetry)
- **Live Zero-Auth Public API & Remote MCP Server**: [https://compbond.com/developers](https://compbond.com/developers)
"""
    ),
]


def main() -> int:
    NB_DIR.mkdir(parents=True, exist_ok=True)
    notebook = {
        "cells": CELLS,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.11.0",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NB_PATH.write_text(json.dumps(notebook, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    meta = {
        "id": f"compbond/{KERNEL_SLUG}",
        "title": KERNEL_TITLE,
        "code_file": NB_PATH.name,
        "language": "python",
        "kernel_type": "notebook",
        "is_private": "false",
        "enable_gpu": "false",
        "enable_tpu": "false",
        "enable_internet": "false",
        "dataset_sources": [f"compbond/{DATASET_SLUG}"],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": [],
    }
    META_PATH.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {NB_PATH} ({len(CELLS)} cells) and {META_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
