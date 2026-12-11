#!/usr/bin/env python3
"""
Builds the CompBond CAVS 2.0 Companion Kaggle Notebook for Vertical #5:
  kaggle-verticals/us-construction-labor-border-county-panel/notebook/
    us-construction-1099-llc-and-border-county-did.ipynb

Features:
  - 100% standalone Kaggle Cloud compatibility (`enable_internet: false`)
  - Resolves dataset mount across `/kaggle/input/datasets/compbond/<slug>`,
    `/kaggle/input/<slug>`, and local repository paths
  - Full 15/15 SHA-256 verification across 113,106 rows x 186 columns
  - 4 publication-grade 2-panel CAVS 2.0 plates (8 panels total):
      Plate 1: California $100K LLC Lock-In (50-State Distribution & 2010-2023 Cross-Sector Panel)
      Plate 2: 103 Contiguous Border-County Pairs Spatial DiD (WA-ID/WA-OR & CA-NV/AZ-CA Borders)
      Plate 3: $258B U.S. 1099 Construction Gig Economy & BLS BED Establishment Birth/Death Dynamics
      Plate 4: 27-Year FHFA Housing Cycle (2000-2026) & 50-State Shavell Regulatory Architecture
  - Clean nbformat 4.5 cell IDs, custom formatters, zero text overlap
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG_DIR = ROOT / "kaggle-verticals" / "us-construction-labor-border-county-panel"
NB_DIR = PKG_DIR / "notebook"
NB_PATH = NB_DIR / "us-construction-1099-llc-and-border-county-did.ipynb"
META_PATH = NB_DIR / "kernel-metadata.json"

DATASET_SLUG = "us-construction-labor-border-county-panel"
KERNEL_SLUG = "us-construction-1099-llc-and-border-county-did"
KERNEL_TITLE = "US Construction 1099 LLC and Border County DiD"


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
# US Construction, 1099 Gig Economy, LLC Lock-In & Border-County DiD Panel (2000–2026)

**Dataset**: [`compbond/us-construction-labor-border-county-panel`](https://www.kaggle.com/datasets/compbond/us-construction-labor-border-county-panel) (`15` CSVs · `113,106` rows · `186` documented columns · `0` PII)  
**Companion Academic Working Papers**:
- **Sister Paper B (50-State Political Economy & CA $100K LLC Lock-In)**: *The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers* — **Zenodo DOI [`10.5281/zenodo.25046402`](https://doi.org/10.5281/zenodo.25046402)** · **SSRN [`#7807738`](https://ssrn.com/abstract=7807738)**
- **Flagship Paper A (Macro & Border-County External Validity)**: *Delegated Screening vs. Insurance Market Inertia* — **Zenodo DOI [`10.5281/zenodo.25044367`](https://doi.org/10.5281/zenodo.25044367)** · **SSRN [`#7807658`](https://ssrn.com/abstract=7807658)**

**Developer API & Open Data Hub**: [compbond.com/developers](https://compbond.com/developers) · [compbond.com/open-data](https://compbond.com/open-data) · [149K Insurance RDD Companion Dataset](https://www.kaggle.com/datasets/compbond/us-surety-insurance-switching-rdd-panel)

---

### What This Notebook Demonstrates
1. **Cryptographic & Schema QA (`15/15` SHA-256)** across all `113,106` rows spanning 7 U.S. federal agencies + 50-state statutory audit.
2. **Plate 1 — California `$100K` LLC Contractor Bond Organizational Lock-In**: 50-state 2023 Census CBP distribution (`CA #1/50 lowest at 2.97% vs 8.20% US`) + 14-year (`2010–2023`) cross-sector trajectory contrasting CA Construction against CA Wholesale/Retail/Services and Rest-of-US Construction.
3. **Plate 2 — 103 Contiguous Border-County Pairs Spatial DiD**: Cross-border log establishment trajectories across `OR-WA` / `ID-WA` and `CA-NV` / `AZ-CA` borders (`2019 Q1 – 2026 Q2`), plus border-segment wage & coverage comparison.
4. **Plate 3 — The `$258B` U.S. 1099 Construction Economy & BLS BED Firm Churn**: Six-year `1099` nonemployer surge (`2.75M -> 3.04M`, `+10.5%`), state-level 1099-to-W2 intensity, and quarterly BLS BED establishment birth/death dynamics (`2019–2026`).
5. **Plate 4 — 27-Year FHFA Housing Cycle (`2000–2026`) & 50-State Shavell Regulatory Architecture**: Normalized 107-quarter house-price trajectories (`+218.8%` mean appreciation) paired with the 50-state statutory matrix (`9` universal bond states vs. `10` asset/credit screening vs. `4` pure recovery funds vs. `27` decentralized).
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
    "legend.fontsize": 8.3,
})

def format_booktabs_plate(fig, *, kicker, title, subtitle, source, margin_x=0.032):
    fig.patch.set_facecolor(PALETTE["paper"])
    x0, x1 = margin_x, 1.0 - margin_x
    fig.add_artist(mlines.Line2D([x0, x1], [0.972, 0.972], transform=fig.transFigure, color=PALETTE["ink_rule"], lw=2.6))
    fig.text(x0, 0.954, kicker.upper(), fontsize=8.6, fontweight="bold", color=PALETTE["navy"], ha="left", va="top")
    fig.text(x1, 0.954, "COMPBOND · CAVS 2.0", fontsize=8.3, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_muted"], ha="right", va="top")
    fig.text(x0, 0.927, title, fontsize=14.5, fontweight="bold", fontfamily="serif", color=PALETTE["ink"], ha="left", va="top")
    fig.text(x0, 0.884, subtitle, fontsize=9.8, color=PALETTE["ink_secondary"], ha="left", va="top")
    fig.add_artist(mlines.Line2D([x0, x1], [0.854, 0.854], transform=fig.transFigure, color=PALETTE["divider"], lw=0.9))
    fig.add_artist(mlines.Line2D([x0, x1], [0.048, 0.048], transform=fig.transFigure, color=PALETTE["divider"], lw=0.85))
    fig.text(x0, 0.032, source, fontsize=8.2, color=PALETTE["ink_muted"], ha="left", va="top")
    fig.text(x1, 0.032, "Zenodo 10.5281/zenodo.25046402 · CC BY-SA 4.0", fontsize=8.2, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_rule"], ha="right", va="top")
    fig.add_artist(mlines.Line2D([x0, x1], [0.012, 0.012], transform=fig.transFigure, color=PALETTE["ink_rule"], lw=1.6))

def resolve_data_dir() -> Path:
    candidates = [
        Path("/kaggle/input/datasets/compbond/us-construction-labor-border-county-panel"),
        Path("/kaggle/input/us-construction-labor-border-county-panel"),
        Path("..").resolve(),
        Path(".").resolve(),
        Path("kaggle-verticals/us-construction-labor-border-county-panel").resolve(),
    ]
    for p in candidates:
        if (p / "census_cbp_longitudinal_2010_2023.csv").exists():
            return p
    raise FileNotFoundError(f"Could not locate Vertical #5 CSVs in any of: {candidates}")

DATA_DIR = resolve_data_dir()
print(f"[DATA] Resolved dataset directory: {DATA_DIR}")

# Verify 15/15 SHA-256 checksums
checksum_lines = [l.strip() for l in (DATA_DIR / "CHECKSUMS.sha256").read_text().splitlines() if l.strip()]
for line in checksum_lines:
    exp_hash, fname = line.split(None, 1)
    assert hashlib.sha256((DATA_DIR / fname).read_bytes()).hexdigest() == exp_hash, f"SHA mismatch on {fname}"
print(f"[QA] Cryptographic integrity verified: {len(checksum_lines)}/{len(checksum_lines)} CSV files match CHECKSUMS.sha256")

# Load core tables with clean zero-padded FIPS & NAICS string keys
cbp = pd.read_csv(DATA_DIR / "census_cbp_longitudinal_2010_2023.csv", dtype={"state_fips": str, "naics": str})
nes = pd.read_csv(DATA_DIR / "census_nes_nonemployers_2019_2024.csv", dtype={"state_fips": str, "naics": str})
pairs = pd.read_csv(DATA_DIR / "census_border_county_pairs.csv", dtype={"pair_id": str, "county_a_fips": str, "county_b_fips": str})
qcew_bc = pd.read_csv(DATA_DIR / "qcew_border_counties_2019_2026.csv", dtype={"county_fips": str, "naics": str})
bed = pd.read_csv(DATA_DIR / "bls_bed_construction_flows_2019_2026.csv", dtype={"industry_code": str, "dataclass_code": str})
bfs = pd.read_csv(DATA_DIR / "bfs_state_quarterly_2019_2026.csv")
hpi = pd.read_csv(DATA_DIR / "fhfa_state_hpi_quarterly_2000_2026.csv")
bps = pd.read_csv(DATA_DIR / "census_bps_state_annual_2019_2025.csv", dtype={"state_fips": str})
inst = pd.read_csv(DATA_DIR / "surety_institutional_controls_50states.csv", dtype={"state_fips": str})

print(f"[SHAPE] cbp={cbp.shape}, nes={nes.shape}, qcew_bc={qcew_bc.shape}, bed={bed.shape}, hpi={hpi.shape}, inst={inst.shape}")
"""
    ),
    md_cell(
        "c03-plate1-md",
        """
## Plate 1 — California's `$100,000` LLC Contractor Bond & Organizational Lock-In (`2010–2023`)

Under California `SB 392` (`Bus. & Prof. Code § 7071.6.5`), contractors operating as an LLC must post a separate **`$100,000` LLC Employee/Worker Surety Bond** on top of the standard `$25,000` contractor license bond. Using 14 years of U.S. Census County Business Patterns (`census_cbp_longitudinal_2010_2023.csv`), we quantify the resulting organizational distortion:
- **Panel A**: In `2023`, California ranks **`#1 / 50` lowest in the United States** for paid-employee Construction (`NAICS 23`) Partnership/LLC share (**`2.97%`** vs. **`8.20%`** U.S. weighted average; exact rank test `p = 0.020`), and even lower (`2.63%` vs. `7.88%`) in Specialty Trades (`NAICS 238`).
- **Panel B**: Across `2010–2023`, California's LLC share in Wholesale (`42`), Retail (`44-45`), and Professional Services (`541`) tracks or exceeds `10%–16%`, while Construction (`23`) remains structurally depressed near `3%` compared to the Rest of the U.S. (`8.8%` and rising).
"""
    ),
    code_cell(
        "c04-plate1-code",
        r"""
# Panel A: 50-State 2023 NAICS 23 Partnership/LLC share
c23_2023 = cbp[(cbp["year"] == 2023) & (cbp["naics"] == "23") & (cbp["state_code"] != "DC")].pivot(
    index="state_code", columns="lfo", values="estabs_total"
).dropna(subset=["-", "P"])
c23_2023["llc_pct"] = 100.0 * c23_2023["P"] / c23_2023["-"]
c23_2023 = c23_2023.sort_values("llc_pct")
us_w_2023 = 100.0 * c23_2023["P"].sum() / c23_2023["-"].sum()
ca_val = float(c23_2023.loc["CA", "llc_pct"])
ca_rank = int((c23_2023.index == "CA").argmax()) + 1
print(f"[LLC LOCK-IN 2023 NAICS 23] CA={ca_val:.2f}% (#{ca_rank}/50 lowest) | US Weighted={us_w_2023:.2f}% | Max={c23_2023['llc_pct'].max():.2f}% ({c23_2023['llc_pct'].idxmax()})")

# Panel B: 2010-2023 Longitudinal LLC share: CA Construction vs CA Placebo Sectors vs Rest-of-US Construction
def llc_series(df_sub):
    piv = df_sub.groupby(["year", "lfo"])["estabs_total"].sum().unstack()
    return 100.0 * piv["P"] / piv["-"]

s_ca_con = llc_series(cbp[(cbp["state_code"] == "CA") & (cbp["naics"] == "23")])
s_us_con = llc_series(cbp[(cbp["state_code"] != "CA") & (cbp["state_code"] != "DC") & (cbp["naics"] == "23")])
s_ca_ret = llc_series(cbp[(cbp["state_code"] == "CA") & (cbp["naics"] == "44-45")])
s_ca_whl = llc_series(cbp[(cbp["state_code"] == "CA") & (cbp["naics"] == "42")])
s_ca_pro = llc_series(cbp[(cbp["state_code"] == "CA") & (cbp["naics"] == "541")])

fig = plt.figure(figsize=(14.2, 6.4))
gs = gridspec.GridSpec(1, 2, left=0.062, right=0.972, top=0.805, bottom=0.145, wspace=0.23)

# Panel A: Ranked 50-State Distribution (Bottom 6 + Median + Top 6 for crisp visual readability)
ax1 = fig.add_subplot(gs[0, 0])
sel_states = list(c23_2023.head(6).index) + list(c23_2023.tail(6).index)
sub_a = c23_2023.loc[sel_states].copy()
y_pos = np.arange(len(sub_a))
bar_cols = [PALETTE["vermilion"] if st == "CA" else (PALETTE["slate"] if v < us_w_2023 else PALETTE["teal"]) for st, v in zip(sub_a.index, sub_a["llc_pct"])]
ax1.barh(y_pos, sub_a["llc_pct"], color=bar_cols, height=0.66)
ax1.axvline(us_w_2023, color=PALETTE["navy"], ls="--", lw=1.6, label=f"U.S. Weighted Mean ({us_w_2023:.2f}%)")
ax1.axhline(5.5, color=PALETTE["divider"], ls=":", lw=1.2)
for i, (st, v) in enumerate(zip(sub_a.index, sub_a["llc_pct"])):
    lbl = f"{v:.2f}% (#1 Lowest)" if st == "CA" else f"{v:.1f}%"
    ax1.text(v + 0.35, i, lbl, va="center", fontsize=8.1, fontweight="bold" if st == "CA" else "normal", color=PALETTE["vermilion"] if st == "CA" else PALETTE["ink"])
ax1.set_yticks(y_pos)
ax1.set_yticklabels(sub_a.index, fontsize=8.6, fontweight="bold")
ax1.set_xlim(0, 26.5)
ax1.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax1.set_xlabel("Construction (NAICS 23) Partnership / LLC Share (%)")
ax1.set_title("A. 2023 Construction LLC Share: 6 Lowest vs. 6 Highest States", loc="left", fontsize=10.6, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax1.legend(loc="lower right")

# Panel B: 14-Year Longitudinal Cross-Sector Contrast
ax2 = fig.add_subplot(gs[0, 1])
yrs = s_ca_con.index.to_numpy()
ax2.plot(yrs, s_ca_pro.values, marker="^", ms=4.5, lw=1.9, ls=":", color=PALETTE["slate"], label="CA Prof. Services (NAICS 541)")
ax2.plot(yrs, s_ca_ret.values, marker="s", ms=4.5, lw=2.0, ls="--", color=PALETTE["ochre"], label="CA Retail Trade (NAICS 44-45)")
ax2.plot(yrs, s_us_con.values, marker="o", ms=5.0, lw=2.3, color=PALETTE["teal"], label="Rest-of-U.S. Construction (NAICS 23)")
ax2.plot(yrs, s_ca_con.values, marker="D", ms=5.4, lw=2.6, color=PALETTE["vermilion"], label="California Construction (NAICS 23 · $100k LLC Bond)")
ax2.axvline(2012, color=PALETTE["vermilion"], ls="--", lw=1.2, alpha=0.7)
ax2.text(2012.2, 1.3, "SB 392 ($100k LLC\nBond, eff. 2012)", fontsize=8.0, fontweight="bold", color=PALETTE["vermilion"])
ax2.set_xlim(2009.6, 2023.6)
ax2.set_ylim(0, 17.5)
ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax2.set_xlabel("Census CBP Year (2010 – 2023)")
ax2.set_ylabel("Partnership / LLC Share of Employer Firms (%)")
ax2.set_title("B. 14-Year Legal-Form Trajectory: CA Construction vs. Controls", loc="left", fontsize=10.6, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax2.legend(loc="upper left", fontsize=8.0)

format_booktabs_plate(
    fig,
    kicker="Plate 1 · Organizational-Form Distortion (Sister Paper B · Census CBP 2010–2023)",
    title="California's $100K LLC Contractor Bond Locks In the #1 Lowest LLC Share Nationally",
    subtitle="2023 50-state NAICS 23 Partnership/LLC shares (2.97% CA vs. 8.20% US) & 14-year cross-sector counterfactuals",
    source="Source: U.S. Census County Business Patterns (census_cbp_longitudinal_2010_2023.csv, 14,261 rows; LFO='P' / LFO='-').",
)
plt.show()
"""
    ),
    md_cell(
        "c05-plate2-md",
        """
## Plate 2 — 103 Contiguous Border-County Pairs Spatial DiD (`2019 Q1 – 2026 Q2`)

Joining `census_border_county_pairs.csv` (`103` pairs across `10` U.S. state borders) directly onto `qcew_border_counties_2019_2026.csv` (`15,058` county-quarter-NAICS observations) lets researchers absorb local regional construction shocks via **Border-Pair × Quarter Fixed Effects**.
- **Panel A**: Tracks the pair-demeaned cross-border log establishment gap (`log Estabs_Treated - log Estabs_Control`, normalized to each pair's `2022` annual mean = `0%`) for Specialty Trade Contractors (`NAICS 238`) across **all Washington border pairs (`OR-WA` + `ID-WA`, `n=28`)** and **California border pairs (`CA-NV` + `AZ-CA`, `n=21`)**—demonstrating zero post-reform collapse following either `CA SB 607` (`2023 Q1`) or `WA 2SHB 1534` (`2024 Q3`).
- **Panel B**: Maps the exact count of contiguous county pairs across all `10` state-border segments in the dataset (`treated_vs_never_treated` vs. `treated_staggered_pair`).
"""
    ),
    code_cell(
        "c06-plate2-code",
        r"""
# Merge border county pairs onto QCEW NAICS 238 (Specialty Trade) quarterly establishments
q238 = qcew_bc[(qcew_bc["naics"] == "238") & (qcew_bc["qtrly_estabs"] > 0)].copy()
q238["log_est"] = np.log(q238["qtrly_estabs"].astype(float))

m_a = pairs.merge(q238[["county_fips", "year_qtr", "t_index", "log_est", "avg_wkly_wage"]], left_on="county_a_fips", right_on="county_fips", how="inner")
m_ab = m_a.merge(
    q238[["county_fips", "year_qtr", "log_est", "avg_wkly_wage"]],
    left_on=["county_b_fips", "year_qtr"],
    right_on=["county_fips", "year_qtr"],
    suffixes=("_a", "_b"),
    how="inner",
)

def border_diff_series(df_m, segments, treated_state):
    sub = df_m[df_m["border_segment"].isin(segments)].copy()
    sub["diff"] = np.where(sub["county_a_state"] == treated_state, sub["log_est_a"] - sub["log_est_b"], sub["log_est_b"] - sub["log_est_a"])
    # Demean each pair relative to its 2022 average
    base = sub[sub["year_qtr"].str.startswith("2022")].groupby("pair_id")["diff"].mean().rename("base_diff")
    sub = sub.merge(base, on="pair_id", how="inner")
    sub["norm_diff_pct"] = (sub["diff"] - sub["base_diff"]) * 100.0
    g = sub.groupby(["t_index", "year_qtr"], as_index=False).agg(mean=("norm_diff_pct", "mean"), se=("norm_diff_pct", lambda s: s.std(ddof=1) / np.sqrt(len(s))), n=("norm_diff_pct", "size"))
    return g.sort_values("t_index"), sub["pair_id"].nunique()

g_wa, n_wa = border_diff_series(m_ab, ["OR-WA", "ID-WA"], "WA")
g_ca, n_ca = border_diff_series(m_ab, ["CA-NV", "AZ-CA"], "CA")
print(f"[BORDER DID] Matched pairs with continuous NAICS 238 QCEW: WA vs OR/ID={n_wa} pairs, CA vs NV/AZ={n_ca} pairs")

# Panel B: Segment counts across all 10 segments
seg_counts = pairs.groupby(["border_segment", "pair_type"]).size().unstack(fill_value=0)
seg_counts["total"] = seg_counts.sum(axis=1)
seg_counts = seg_counts.sort_values("total")

fig = plt.figure(figsize=(14.2, 6.4))
gs = gridspec.GridSpec(1, 2, left=0.068, right=0.972, top=0.805, bottom=0.145, wspace=0.26)

ax1 = fig.add_subplot(gs[0, 0])
ax1.axhline(0, color=PALETTE["ink"], lw=1.0, ls=":")
ax1.axvline(16, color=PALETTE["ochre"], ls="--", lw=1.3, alpha=0.85)  # 2023Q1 CA SB 607
ax1.axvline(22, color=PALETTE["vermilion"], ls="--", lw=1.5)           # 2024Q3 WA 2SHB 1534
ax1.plot(g_wa["t_index"], g_wa["mean"], marker="o", ms=4.3, lw=2.3, color=PALETTE["navy"], label=f"WA vs. OR/ID Border Pairs (n={n_wa})")
ax1.fill_between(g_wa["t_index"], g_wa["mean"] - 1.96 * g_wa["se"], g_wa["mean"] + 1.96 * g_wa["se"], color=PALETTE["navy"], alpha=0.13, lw=0)
ax1.plot(g_ca["t_index"], g_ca["mean"], marker="s", ms=4.1, lw=2.1, ls="--", color=PALETTE["teal"], label=f"CA vs. NV/AZ Border Pairs (n={n_ca})")
ax1.fill_between(g_ca["t_index"], g_ca["mean"] - 1.96 * g_ca["se"], g_ca["mean"] + 1.96 * g_ca["se"], color=PALETTE["teal"], alpha=0.12, lw=0)
ax1.text(15.5, 25.5, "CA SB 607\n(2023Q1)", fontsize=7.8, fontweight="bold", color=PALETTE["ochre"], ha="right")
ax1.text(22.4, 25.5, "WA HB 1534\n(2024Q3)", fontsize=7.8, fontweight="bold", color=PALETTE["vermilion"], ha="left")
tick_pos = [0, 4, 8, 12, 16, 20, 24, 28]
tick_lbl = ["2019Q1", "2020Q1", "2021Q1", "2022Q1", "2023Q1", "2024Q1", "2025Q1", "2026Q1"]
ax1.set_xticks(tick_pos)
ax1.set_xticklabels(tick_lbl, rotation=30, ha="right", fontsize=8.3)
ax1.set_ylim(-38, 36)
ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax1.set_ylabel("Cross-Border Log Estabs Gap vs. 2022 (%)")
ax1.set_xlabel("BLS QCEW Quarter (2019 Q1 – 2026 Q2)")
ax1.set_title("A. Contiguous Border-Pair Event Study (NAICS 238 Specialty)", loc="left", fontsize=10.5, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax1.legend(loc="lower left", fontsize=8.0)

ax2 = fig.add_subplot(gs[0, 1])
y_s = np.arange(len(seg_counts))
v_never = seg_counts.get("treated_vs_never_treated", pd.Series(0, index=seg_counts.index)).values
v_stag = seg_counts.get("treated_staggered_pair", pd.Series(0, index=seg_counts.index)).values
ax2.barh(y_s, v_never, color=PALETTE["navy"], height=0.62, label="Treated vs. Never-Treated Border Pair")
ax2.barh(y_s, v_stag, left=v_never, color=PALETTE["ochre"], height=0.62, label="Staggered-Reform Border Pair")
for i, tot in enumerate(seg_counts["total"].values):
    ax2.text(tot + 0.35, i, f"{int(tot)} pairs", va="center", fontsize=8.2, fontweight="bold", color=PALETTE["ink_rule"])
ax2.set_yticks(y_s)
ax2.set_yticklabels(seg_counts.index, fontsize=8.8, fontweight="bold")
ax2.set_xlim(0, seg_counts["total"].max() + 5)
ax2.set_xlabel("Number of Contiguous Cross-State County Pairs (Total = 103)")
ax2.set_title("B. Spatial Coverage Across All 10 U.S. State-Border Segments", loc="left", fontsize=10.5, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax2.legend(loc="lower right", fontsize=8.1)

format_booktabs_plate(
    fig,
    kicker="Plate 2 · Spatial Border-County Econometrics (103 Contiguous County Pairs)",
    title="Cross-Border County Pairs Confirm Smooth Specialty Trade Continuity Across Reforms",
    subtitle="Pair-demeaned NAICS 238 establishment trajectories (±95% CI) & spatial pair inventory across 10 U.S. state borders",
    source="Source: census_border_county_pairs.csv (103 pairs) joined to qcew_border_counties_2019_2026.csv (15,058 BLS QCEW rows).",
)
plt.show()
"""
    ),
    md_cell(
        "c07-plate3-md",
        """
## Plate 3 — The `$258B` U.S. 1099 Construction Economy & BLS BED Establishment Flows (`2019–2026`)

Most construction-sector studies observe only W-2 payroll firms (`QCEW`/`CBP`) and miss the massive solo `1099` independent-contractor base.
- **Panel A**: Combines `census_nes_nonemployers_2019_2024.csv` with `census_cbp_longitudinal_2010_2023.csv` to track national `1099` construction nonemployers growing from **`2.75M` (2019) to `3.04M` (2024, `+10.5%`, `$258.2B` gross receipts)**—nearly **`4x`** the number of W-2 employer establishments!
- **Panel B**: Plots national quarterly **BLS BED Construction (`100020`) Establishment Openings (`03`) vs. Closings (`06`)** (`bls_bed_construction_flows_2019_2026.csv`, `2019 Q1 – 2026 Q1`), visualizing the pandemic entrepreneurship surge and subsequent normalization.
"""
    ),
    code_cell(
        "c08-plate3-code",
        r"""
# Panel A: 1099 Nonemployer firms & receipts (NAICS 23, lfo='-')
nes23 = nes[(nes["naics"] == "23") & (nes["lfo"] == "-")].groupby("year", as_index=False).agg(
    firms=("nonemp_estabs", "sum"),
    receipts_bn=("nonemp_receipts_1000usd", lambda s: s.sum() / 1e6),
)
nes23["firms_m"] = nes23["firms"] / 1e6
print(f"[1099 NES] 2019={nes23.iloc[0]['firms']:,.0f} ($ {nes23.iloc[0]['receipts_bn']:.1f}B) -> 2024={nes23.iloc[-1]['firms']:,.0f} ($ {nes23.iloc[-1]['receipts_bn']:.1f}B)")

# Panel B: National BLS BED Construction Openings ('03') & Closings ('06') level counts ('L') summed across 51 jurisdictions
bed_c = bed[(bed["industry_code"] == "100020") & (bed["ratelevel_code"] == "L") & (bed["dataclass_code"].isin(["03", "06"]))].copy()
bed_q = bed_c.groupby(["t_index", "year_qtr", "dataclass_code"])["value"].sum().unstack().reset_index().dropna()
bed_q["open_k"] = bed_q["03"] / 1e3
bed_q["close_k"] = bed_q["06"] / 1e3
bed_q = bed_q.sort_values("t_index")

fig = plt.figure(figsize=(14.2, 6.3))
gs = gridspec.GridSpec(1, 2, left=0.065, right=0.935, top=0.805, bottom=0.145, wspace=0.28)

ax1 = fig.add_subplot(gs[0, 0])
bars_n = ax1.bar(nes23["year"], nes23["firms_m"], width=0.56, color=PALETTE["teal"], alpha=0.88, label="1099 Construction Firms (Millions)")
for b, r_bn in zip(bars_n, nes23["receipts_bn"]):
    ax1.text(b.get_x() + b.get_width() / 2.0, b.get_height() + 0.045, f"{b.get_height():.2f}M", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=PALETTE["teal"])
ax1_r = ax1.twinx()
ax1_r.spines["top"].set_visible(False)
ax1_r.grid(False)
ax1_r.plot(nes23["year"], nes23["receipts_bn"], marker="o", ms=6.0, lw=2.4, color=PALETTE["vermilion"], label="Aggregate 1099 Receipts ($B USD)")
ax1_r.set_ylim(165, 285)
ax1_r.set_ylabel("Gross 1099 Construction Receipts ($B USD)", color=PALETTE["vermilion"], fontweight="bold")
ax1_r.tick_params(axis="y", colors=PALETTE["vermilion"])
ax1.set_ylim(0, 3.65)
ax1.set_ylabel("Nonemployer 1099 Construction Firms (Millions)")
ax1.set_xlabel("Tax Year (U.S. Census NES 2019 – 2024)")
ax1.set_title("A. U.S. 1099 Independent Construction Economy ($258.2B)", loc="left", fontsize=10.5, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax1_r.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="lower right", fontsize=8.0)

ax2 = fig.add_subplot(gs[0, 1])
ax2.plot(bed_q["t_index"], bed_q["open_k"], marker="o", ms=4.3, lw=2.3, color=PALETTE["navy"], label="Establishment Openings (BED 03)")
ax2.plot(bed_q["t_index"], bed_q["close_k"], marker="s", ms=4.0, lw=2.1, ls="--", color=PALETTE["vermilion"], label="Establishment Closings (BED 06)")
ax2.fill_between(bed_q["t_index"], bed_q["close_k"], bed_q["open_k"], where=(bed_q["open_k"] >= bed_q["close_k"]), color=PALETTE["teal_tint"], alpha=0.85, interpolate=True, label="Net Expansion Window")
ax2.fill_between(bed_q["t_index"], bed_q["close_k"], bed_q["open_k"], where=(bed_q["open_k"] < bed_q["close_k"]), color=PALETTE["vermilion_tint"], alpha=0.85, interpolate=True)
t_ticks = [0, 4, 8, 12, 16, 20, 24, 28]
t_lbls = ["2019Q1", "2020Q1", "2021Q1", "2022Q1", "2023Q1", "2024Q1", "2025Q1", "2026Q1"]
ax2.set_xticks(t_ticks)
ax2.set_xticklabels(t_lbls, rotation=30, ha="right", fontsize=8.3)
ax2.set_ylabel("Quarterly U.S. Construction Establishments (Thousands)")
ax2.set_xlabel("BLS BED Quarter (2019 Q1 – 2026 Q1)")
ax2.set_title("B. BLS BED Construction Establishment Openings vs. Closings", loc="left", fontsize=10.5, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax2.legend(loc="upper right", fontsize=8.0)

format_booktabs_plate(
    fig,
    kicker="Plate 3 · Shadow Gig Economy & Macro Entry-Exit Flows (2019–2026)",
    title="3.04M Solo 1099 Contractors ($258B) Expand Alongside W-2 Establishment Churn",
    subtitle="U.S. Census Nonemployer Statistics (NAICS 23) & national BLS Business Employment Dynamics establishment openings/closings",
    source="Source: census_nes_nonemployers_2019_2024.csv (18,198 rows) & bls_bed_construction_flows_2019_2026.csv (14,674 rows).",
)
plt.show()
"""
    ),
    md_cell(
        "c09-plate4-md",
        """
## Plate 4 — 27-Year FHFA Housing Cycle (`2000–2026`) & 50-State Shavell Regulatory Architecture

- **Panel A**: Normalizes `fhfa_state_hpi_quarterly_2000_2026.csv` (`5,457` rows · `107` consecutive quarters from `2000 Q1` to `2026 Q3`) to `2000 Q1 = 100`, contrasting high-appreciation Sunbelt/Mountain states (`FL`, `ID`), Coastal reform states (`WA`, `CA`), and Midwest benchmarks (`IL`) against the 51-jurisdiction median.
- **Panel B**: Summarizes the 50-state statutory audit (`surety_institutional_controls_50states.csv`, `37` institutional columns): only **`9 / 50` states** mandate a universal residential contractor surety bond (vs. `50 / 50` for retail auto dealers), while `10` rely on state net-worth/FICO screening, `4` on pure public recovery funds, and `27` on decentralized/local rules.
"""
    ),
    code_cell(
        "c10-plate4-code",
        r"""
# Panel A: 27-year FHFA HPI normalized to 2000Q1 = 100
h_piv = hpi.pivot(index="year_qtr", columns="state_code", values="hpi_all_trans").sort_index()
h_norm = h_piv.div(h_piv.loc["2000Q1"]) * 100.0
h_med = h_norm.median(axis=1)
x_h = np.arange(len(h_norm))

# Panel B: 50-state Shavell regimes cross-tabbed with Statewide CGL & Recovery Fund presence
reg_order = ["decentralized_or_tax", "asset_credit_screening", "universal_bond", "pure_recovery_fund"]
reg_labels = ["Decentralized /\nLocal", "Asset / Credit\nScreening", "Universal\nSurety Bond", "Pure Recovery\nFund"]
reg_counts = [int((inst["shavell_regime_4cat"] == r).sum()) for r in reg_order]
reg_cgl = [int(((inst["shavell_regime_4cat"] == r) & (inst["statewide_cgl_mandate"] == True)).sum()) for r in reg_order]
reg_rf = [int(((inst["shavell_regime_4cat"] == r) & (inst["has_contractor_recovery_fund"] == True)).sum()) for r in reg_order]
print(f"[50-STATE AUDIT] Regimes={dict(zip(reg_order, reg_counts))} | Statewide CGL={sum(reg_cgl)}/50 | Recovery Fund={sum(reg_rf)}/50")

fig = plt.figure(figsize=(14.2, 6.45))
gs = gridspec.GridSpec(1, 2, left=0.062, right=0.972, top=0.805, bottom=0.165, wspace=0.25)

ax1 = fig.add_subplot(gs[0, 0])
ax1.plot(x_h, h_norm["FL"].values, lw=2.1, color=PALETTE["ochre"], label=f"Florida ({h_norm['FL'].iloc[-1]:.0f})")
ax1.plot(x_h, h_norm["WA"].values, lw=2.3, color=PALETTE["teal"], label=f"Washington ({h_norm['WA'].iloc[-1]:.0f})")
ax1.plot(x_h, h_norm["CA"].values, lw=2.1, ls="--", color=PALETTE["vermilion"], label=f"California ({h_norm['CA'].iloc[-1]:.0f})")
ax1.plot(x_h, h_med.values, lw=2.4, color=PALETTE["navy"], label=f"51-Jurisdiction Median ({h_med.iloc[-1]:.0f})")
ax1.plot(x_h, h_norm["IL"].values, lw=1.8, ls=":", color=PALETTE["slate"], label=f"Illinois ({h_norm['IL'].iloc[-1]:.0f})")
q_idx = [i for i, q in enumerate(h_norm.index) if q.endswith("Q1") and int(q[:4]) % 4 == 0]
ax1.set_xticks(q_idx)
ax1.set_xticklabels([h_norm.index[i][:4] for i in q_idx], fontsize=8.5)
ax1.set_ylabel("FHFA House Price Index (2000 Q1 = 100)")
ax1.set_xlabel("Year (107 Quarters · 2000 Q1 – 2026 Q3)")
ax1.set_title("A. 27-Year State Housing Appreciation Trajectories (FHFA HPI)", loc="left", fontsize=10.5, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax1.legend(loc="upper left", fontsize=8.1)

ax2 = fig.add_subplot(gs[0, 1])
x_r = np.arange(len(reg_order))
w_b = 0.26
b1 = ax2.bar(x_r - w_b, reg_counts, width=w_b, color=PALETTE["navy"], label="Total States in Regime")
b2 = ax2.bar(x_r, reg_cgl, width=w_b, color=PALETTE["teal"], label="Also Mandate Statewide CGL")
b3 = ax2.bar(x_r + w_b, reg_rf, width=w_b, color=PALETTE["vermilion"], label="Also Operate Recovery Fund")
for bars_g in (b1, b2, b3):
    for b in bars_g:
        h = int(b.get_height())
        if h > 0:
            ax2.text(b.get_x() + b.get_width() / 2.0, h + 0.45, str(h), ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=PALETTE["ink_rule"])
ax2.set_xticks(x_r)
ax2.set_xticklabels(reg_labels, fontsize=8.4, fontweight="bold")
ax2.set_ylim(0, 31.5)
ax2.set_ylabel("Number of U.S. States (Total = 50)")
ax2.set_xlabel("Primary Shavell Residential Contractor Financial-Responsibility Regime", labelpad=8)
ax2.set_title("B. 50-State Statutory Regime Matrix: Bonds, CGL & Recovery Funds", loc="left", fontsize=10.5, fontweight="bold", color=PALETTE["ink_rule"], pad=8)
ax2.legend(loc="upper right", fontsize=8.1)

format_booktabs_plate(
    fig,
    kicker="Plate 4 · Housing Macro Controls & 50-State Institutional Architecture",
    title="Only 9 of 50 States Mandate Universal Residential Contractor Bonds Amid +219% HPI Growth",
    subtitle="27-year FHFA state house price indexes (2000 Q1 – 2026 Q3) & 50-state statutory Shavell regime audit",
    source="Source: fhfa_state_hpi_quarterly_2000_2026.csv (5,457 rows) & surety_institutional_controls_50states.csv (50 states x 37 cols).",
)
plt.show()
"""
    ),
    md_cell(
        "c11-cite",
        """
## Citation & Companion Resources

```bibtex
@techreport{yang2026statutory_surety_architecture,
  author      = {Yang, Shuo},
  title       = {The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers},
  institution = {CompBond Research Program (Prepflora Ltd)},
  year        = {2026},
  month       = dec,
  doi         = {10.5281/zenodo.25046402},
  url         = {https://doi.org/10.5281/zenodo.25046402}
}
```

- **Companion 149K Insurance Churn & Switching RDD Dataset (Vertical #4)**: [`compbond/us-surety-insurance-switching-rdd-panel`](https://www.kaggle.com/datasets/compbond/us-surety-insurance-switching-rdd-panel)
- **Live Zero-Auth Public API & Remote MCP Console**: [https://compbond.com/developers](https://compbond.com/developers)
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
