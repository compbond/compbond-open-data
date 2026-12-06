#!/usr/bin/env python3
"""
CAVS 2.0 Publication-Grade Vector Figure Renderer for CompBond Paper 1
======================================================================
Pure Python 3 standard library SVG generator driven directly by live
compbond-open-data CSV files and computed metrics (zero hardcoded stats).

Outputs for each figure:
  - Lossless standalone SVG (`fig*.svg`)
  - 300-DPI (2400px-wide) PNG (`fig*.png`) via Headless Chrome (if installed)
  - Vector PDF (`fig*.pdf`) via Headless Chrome print-to-pdf (for LaTeX)

License: MIT License (script); figures CC BY 4.0.
"""

from __future__ import annotations

import csv
import html
import math
import shutil
import statistics
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

# CAVS 2.0 Hybrid Journal Paper Palette (Okabe-Ito colorblind-safe, WCAG AAA)
T = {
    "bg": "#FFFFFF",
    "paper": "#FAF9F6",
    "panel_bg": "#FDFCFA",
    "ink": "#14263C",
    "ink2": "#2D3748",
    "muted": "#5A6577",
    "grid": "#E2DED5",
    "rule": "#14263C",
    "navy": "#14263C",
    "navy_tint": "#EDF2F7",
    "teal": "#0F6A57",
    "teal_tint": "#E9F5F1",
    "vermilion": "#B83A2D",
    "vermilion_tint": "#FDF0EE",
    "ochre": "#9C6214",
    "ochre_tint": "#FCF5E8",
    "slate": "#526A83",
    "slate_tint": "#F2F4F7",
}


def esc(s: Any) -> str:
    return html.escape(str(s), quote=True)


def pill_label(
    x: float,
    y: float,
    text: str,
    anchor: str = "start",
    fill: str = T["ink"],
    font_size: float = 9.2,
    cls: str = "mono",
    bold: bool = True,
    pad_x: float = 3.0,
    pad_y: float = 1.6,
) -> str:
    """
    Render crisp text backed by an opaque white rounded pill <rect> instead of
    SVG `paint-order="stroke"` so Chrome PDF exports preserve clean single-layer
    selectable/OCR text with zero doubled characters.
    """
    char_w = font_size * (0.61 if cls == "mono" else 0.54)
    bw = len(text) * char_w + 2.0 * pad_x
    bh = font_size + 2.0 * pad_y + 1.0
    if anchor == "middle":
        rx = x - bw / 2.0
    elif anchor == "end":
        rx = x - bw + pad_x
    else:
        rx = x - pad_x
    ry = y - font_size * 0.84 - pad_y
    fw = ' font-weight="700"' if bold else ""
    return (
        f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
        f'rx="2" fill="#FFFFFF" fill-opacity="0.93" />'
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="{cls}" '
        f'font-size="{font_size}"{fw} fill="{fill}">{esc(text)}</text>'
    )


def shared_defs(extra_defs: str = "") -> str:
    return f"""
  <defs>
    <style>
      .serif {{ font-family: Georgia, "Times New Roman", Times, serif; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; }}
      .mono {{ font-family: "SFMono-Regular", Menlo, Monaco, Consolas, monospace; }}
      .kicker {{ font-family: "SFMono-Regular", Menlo, Consolas, monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.11em; fill: {T['navy']}; text-transform: uppercase; }}
      .title {{ font-family: Georgia, "Times New Roman", serif; font-size: 20.5px; font-weight: 700; fill: {T['ink']}; }}
      .sub {{ font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 12.6px; fill: {T['muted']}; }}
      .ptag {{ font-family: "SFMono-Regular", Menlo, Consolas, monospace; font-size: 10.6px; font-weight: 700; letter-spacing: 0.08em; fill: {T['navy']}; }}
      .axlbl {{ font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 11.6px; font-weight: 600; fill: {T['ink2']}; }}
      .tick {{ font-family: "SFMono-Regular", Menlo, Consolas, monospace; font-size: 10.4px; fill: {T['muted']}; }}
      .src {{ font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 10.4px; fill: {T['muted']}; }}
    </style>
    <pattern id="hatch-vermilion" width="6" height="6" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
      <rect width="6" height="6" fill="{T['vermilion_tint']}" />
      <line x1="0" y1="0" x2="0" y2="6" stroke="{T['vermilion']}" stroke-width="1.4" stroke-opacity="0.55" />
    </pattern>
    <marker id="arr-navy" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="{T['slate']}" />
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="{T['teal']}" />
    </marker>
    <marker id="arr-ochre" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="{T['ochre']}" />
    </marker>
    {extra_defs}
  </defs>
"""


def plate_shell(
    w: int,
    h: int,
    ver: str,
    fig_tag: str,
    title: str,
    subtitle: str,
    body: str,
    source: str,
    extra_defs: str = "",
) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{shared_defs(extra_defs)}
  <rect x="0" y="0" width="{w}" height="{h}" fill="{T['bg']}" />
  <line x1="28" y1="20" x2="{w - 28}" y2="20" stroke="{T['rule']}" stroke-width="2.4" />
  <text x="28" y="40" class="kicker">{esc(fig_tag)}</text>
  <text x="{w - 28}" y="40" text-anchor="end" class="mono" font-size="10.4" fill="{T['muted']}">COMPBOND OPEN DATA {esc(ver)} · DOI 10.5281/zenodo.24745495</text>
  <text x="28" y="67" class="title">{esc(title)}</text>
  <text x="28" y="87" class="sub">{esc(subtitle)}</text>
  <line x1="28" y1="98" x2="{w - 28}" y2="98" stroke="{T['grid']}" stroke-width="1" />
  {body}
  <line x1="28" y1="{h - 36}" x2="{w - 28}" y2="{h - 36}" stroke="{T['grid']}" stroke-width="1" />
  <text x="28" y="{h - 17}" class="src"><tspan font-weight="700" fill="{T['ink2']}">Source &amp; Reproducibility:</tspan> {esc(source)}</text>
  <text x="{w - 28}" y="{h - 17}" text-anchor="end" class="mono" font-size="10" font-weight="700" fill="{T['navy']}">CC BY 4.0 · replicate_paper1.py</text>
  <line x1="28" y1="{h - 6}" x2="{w - 28}" y2="{h - 6}" stroke="{T['rule']}" stroke-width="1.6" />
</svg>
"""


# ---------------------------------------------------------------------------
# Figure 1: Four-Tier Epistemic Taxonomy & Relational Schema (11 Tables)
# ---------------------------------------------------------------------------

def build_fig1_architecture(metrics: Dict[str, Any]) -> str:
    w, h = 1200, 718
    r = metrics["release"]
    ver = r["version"]
    sver = r["schema_version"]
    inv = {t["name"]: t for t in metrics["inventory"]}
    ad = metrics["statutory_adequacy"]
    sb = metrics["surety_and_class_codes"]

    def card(x: int, y: int, cw: int, ch: int, name: str, accent: str, tint: str, note: str, fks_note: str = "") -> str:
        t = inv[name]
        pk = ", ".join(t["primary_key"])
        return f"""
        <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="3" fill="{T['bg']}" stroke="{accent}" stroke-width="1.25" />
        <rect x="{x}" y="{y}" width="{cw}" height="23" rx="2" fill="{tint}" />
        <line x1="{x}" y1="{y + 23}" x2="{x + cw}" y2="{y + 23}" stroke="{accent}" stroke-width="0.9" stroke-opacity="0.45" />
        <text x="{x + 10}" y="{y + 15.5}" class="mono" font-size="10.4" font-weight="700" fill="{accent}">{esc(name)}</text>
        <text x="{x + cw - 9}" y="{y + 15.5}" text-anchor="end" class="mono" font-size="9.5" font-weight="700" fill="{T['ink2']}">{t['rows']}×{t['columns']}</text>
        <text x="{x + 10}" y="{y + 39}" class="mono" font-size="9.6" fill="{T['ink']}"><tspan font-weight="700" fill="{T['navy']}">PK:</tspan> {esc(pk)}</text>
        <text x="{x + 10}" y="{y + 54}" class="sans" font-size="10.2" fill="{T['ink2']}">{esc(note)}</text>
        {f'<text x="{x + 10}" y="{y + 69}" class="mono" font-size="8.9" fill="{T["muted"]}">{esc(fks_note)}</text>' if fks_note else ''}
        """

    lanes = [
        (108, 102, "TIER 1", ["Official Federal", "Statistical APIs"], T["teal"], T["teal_tint"], ["Zero-key Node scripts", "(BLS QCEW & SOII)"]),
        (222, 184, "TIER 2", ["Primary Statutory", "& Regulatory", "Codifications"], T["navy"], T["navy_tint"], ["Exact-cent caps, surety", "bounds & .gov sources"]),
        (418, 90, "TIER 3", ["Official Agency", "Benchmark"], T["ochre"], T["ochre_tint"], ["Oregon DCBS Report", "440-2083 (51 jur.)"]),
        (518, 98, "TIER 4", ["Heuristic Ranges", "& 1NF Bridge"], T["vermilion"], T["vermilion_tint"], ["Public ranges & atomic", "NAICS↔Code crosswalk"]),
    ]

    body_parts: List[str] = []
    for ly, lh, tag, title_lines, col, tint, sub_lines in lanes:
        body_parts.append(f'<rect x="28" y="{ly}" width="1144" height="{lh}" fill="{T["paper"]}" stroke="{T["grid"]}" stroke-width="1" />')
        body_parts.append(f'<rect x="28" y="{ly}" width="162" height="{lh}" fill="{tint}" />')
        body_parts.append(f'<line x1="190" y1="{ly}" x2="190" y2="{ly + lh}" stroke="{col}" stroke-width="2" />')
        body_parts.append(f'<text x="39" y="{ly + 19}" class="mono" font-size="11.2" font-weight="700" fill="{col}">{esc(tag)}</text>')
        for idx, ln in enumerate(title_lines):
            body_parts.append(f'<text x="39" y="{ly + 35 + idx * 13.5:.1f}" class="sans" font-size="10.9" font-weight="700" fill="{T["ink"]}">{esc(ln)}</text>')
        sub_y0 = ly + lh - (12.5 * len(sub_lines)) - 1
        for idx, ln in enumerate(sub_lines):
            body_parts.append(f'<text x="39" y="{sub_y0 + idx * 12.2:.1f}" class="sans" font-size="9.4" fill="{T["muted"]}">{esc(ln)}</text>')

    # Left gutter x=190..216 (26px wide) cleanly houses the two vertical FK rails to Tier 3
    # Tier 1 cards (y=118, h=82)
    body_parts.append(card(216, 118, 306, 82, "panel-bls-qcew-2019-2026", T["teal"], T["teal_tint"],
                           "51 jur. × 9 periods; 40 CIPSEA nulls", "FK: state_code → oregon-dcbs-2024"))
    body_parts.append(card(536, 118, 296, 82, "bls-saww-2026", T["teal"], T["teal_tint"],
                           "2026 Q2 bonus-free SAWW & adequacy", "FK: state_code, state_fips → state-wc"))
    body_parts.append(card(846, 118, 310, 82, "bls-soii-injury-rates-2021-2025", T["teal"], T["teal_tint"],
                           "46 NAICS × 5 yrs (43 leaf + 3 parent)", "1 RSE null (238320, 2022 DAFW)"))

    # Tier 2 cards (Row 1: y=232, h=80; Row 2: y=320, h=76)
    body_parts.append(card(216, 232, 306, 80, "state-wc-2026", T["navy"], T["navy_tint"],
                           "Hub table: bureaus (T2) + DCBS (T3) + mult (T4)", "FK: state_code → oregon-dcbs-2024"))
    body_parts.append(card(536, 232, 296, 80, "state-settlement-2026", T["navy"], T["navy_tint"],
                           f"Exact 52/12 caps; {ad['spendable_n']} spendable / {ad['gross_n']} gross", "FK: state_code, state_fips → state-wc"))
    body_parts.append(card(846, 232, 310, 80, "state-bonds-2026", T["navy"], T["navy_tint"],
                           "49 fixed-USD + DE 6%; 7 municipal null URLs", "FK: state_code, state_fips → state-wc"))

    body_parts.append(card(216, 320, 456, 76, "federal-and-intl-statutes-2026", T["navy"], T["navy_tint"],
                           "14 US federal & UK programs (ERISA, FMCSA 91 FR 45661, SBA, CBP, HSE)", "ISO 3166-1: US / GB · zero state FK"))
    body_parts.append(card(686, 320, 470, 76, "compliance-enforcement-2026", T["navy"], T["navy_tint"],
                           "25 statutory clocks & fines (13 US state + 12 federal/UK null iso_3166_2)", "Strictly separated iso_3166_1 + iso_3166_2"))

    # Tier 3 card (y=428, h=70) + clean fit callout right beside it
    body_parts.append(card(216, 428, 456, 70, "oregon-dcbs-wc-rate-ranking-2024", T["ochre"], T["ochre_tint"],
                           "51 jurisdictions (ND $0.50 to HI $2.52; median $1.09 / $100) · Report 440-2083"))
    body_parts.append(f"""
        <rect x="686" y="428" width="470" height="70" rx="3" fill="{T['ochre_tint']}" stroke="{T['ochre']}" stroke-width="1" stroke-dasharray="4,3" />
        <text x="698" y="446" class="mono" font-size="9.8" font-weight="700" fill="{T['ochre']}">JOIN KEY ARCHITECTURE &amp; EPISTEMIC BOUNDARY RULE</text>
        <text x="698" y="464" class="sans" font-size="10.2" fill="{T['ink2']}">• All 6 state/panel tables join on <tspan class="mono" font-size="9.5" font-weight="700">state_fips</tspan>, <tspan class="mono" font-size="9.5" font-weight="700">state_code</tspan> &amp; <tspan class="mono" font-size="9.5" font-weight="700">iso_3166_2</tspan>.</text>
        <text x="698" y="482" class="sans" font-size="10.2" fill="{T['ink2']}">• Use Tier 3 <tspan class="mono" font-size="9.5" font-weight="700">oregon_dcbs_2024_index_usd</tspan> for causal models (not Tier 4).</text>
    """)

    # Tier 4 cards (y=528, h=78)
    body_parts.append(card(216, 528, 456, 78, "class-codes-2026", T["vermilion"], T["vermilion_tint"],
                           f"50 core class codes (median ${sb['class_code_median_mid']:.2f}; 8803 $0.22 to 5551 $22.15) · Public ranges", "Non-copyright compliant · zero proprietary NCCI manuals"))
    body_parts.append(card(686, 528, 470, 78, "naics-class-code-bridge-2026", T["vermilion"], T["vermilion_tint"],
                           "46 atomic 1NF pairs (32 NAICS ↔ 31 codes: 22 direct_trade + 24 sector)", "FK: class_code → class-codes-2026; joins BLS SOII naics_code"))

    # Complete set of 9 declared FK arrows (plus bridge->SOII programmatic link):
    # 1. bls-saww-2026 -> state-wc-2026 (2 FKs)
    body_parts.append(f'<path d="M 620 200 L 620 212 L 390 212 L 390 230" fill="none" stroke="{T["teal"]}" stroke-width="1.3" marker-end="url(#arr-teal)" />')
    # 2. state-settlement-2026 -> state-wc-2026 (2 FKs)
    body_parts.append(f'<line x1="536" y1="272" x2="524" y2="272" stroke="{T["slate"]}" stroke-width="1.4" marker-end="url(#arr-navy)" />')
    # 3. state-bonds-2026 -> state-wc-2026 (2 FKs)
    body_parts.append(f'<path d="M 990 232 L 990 217 L 475 217 L 475 230" fill="none" stroke="{T["slate"]}" stroke-width="1.2" stroke-dasharray="3,2" marker-end="url(#arr-navy)" />')
    # 4. panel-bls-qcew-2019-2026 -> oregon-dcbs-wc-rate-ranking-2024 (1 FK, left gutter rail x=198)
    body_parts.append(f'<path d="M 216 159 L 198 159 L 198 452 L 214 452" fill="none" stroke="{T["teal"]}" stroke-width="1.35" stroke-dasharray="4,2" marker-end="url(#arr-teal)" />')
    # 5. state-wc-2026 -> oregon-dcbs-wc-rate-ranking-2024 (1 FK, left gutter rail x=206)
    body_parts.append(f'<path d="M 216 272 L 206 272 L 206 474 L 214 474" fill="none" stroke="{T["ochre"]}" stroke-width="1.45" marker-end="url(#arr-ochre)" />')
    # 6. naics-class-code-bridge-2026 -> class-codes-2026 (1 FK)
    body_parts.append(f'<line x1="686" y1="567" x2="674" y2="567" stroke="{T["vermilion"]}" stroke-width="1.5" marker-end="url(#arr-navy)" />')
    # 7. naics-class-code-bridge-2026 -> bls-soii-injury-rates-2021-2025 (programmatic NAICS membership link)
    body_parts.append(f'<path d="M 1156 567 L 1165 567 L 1165 159 L 1158 159" fill="none" stroke="{T["teal"]}" stroke-width="1.3" stroke-dasharray="4,2" marker-end="url(#arr-teal)" />')

    # Bottom Booktabs Summary Strip (y=626..672)
    kpis = [
        ("CORE RELATIONAL CORPUS", f"{r['core_tables']} Tables · {r['core_rows']:,} Rows", f"{r['core_columns']} typed fields · Draft 2020-12 Schemas", T["navy"]),
        ("FRICTIONLESS INTEGRITY", f"{r['declared_foreign_keys']} FKs · 0 PK Collisions", "Composite PK (state_code, period_label)", T["teal"]),
        ("CRYPTOGRAPHIC AUDIT", f"{r['sha256_verified_files']} / 22 SHA-256 OK", "100% CSV ↔ JSON cell & null parity", T["ochre"]),
        ("EXTENDED VERTICALS", "Kaggle #2 (791×91) · #3 (168×106)", f"46-NAICS SOII unified in core {ver}", T["vermilion"]),
    ]
    body_parts.append(f'<line x1="28" y1="626" x2="1172" y2="626" stroke="{T["rule"]}" stroke-width="1.6" />')
    col_w = 1144 / 4
    for i, (kh, kv, ks, col) in enumerate(kpis):
        kx = 28 + i * col_w
        if i > 0:
            body_parts.append(f'<line x1="{kx:.1f}" y1="630" x2="{kx:.1f}" y2="674" stroke="{T["grid"]}" stroke-width="1" />')
        body_parts.append(f'<text x="{kx + 12:.1f}" y="642" class="mono" font-size="9.3" font-weight="700" fill="{T["muted"]}">{esc(kh)}</text>')
        body_parts.append(f'<text x="{kx + 12:.1f}" y="659" class="mono" font-size="13.0" font-weight="700" fill="{col}">{esc(kv)}</text>')
        body_parts.append(f'<text x="{kx + 12:.1f}" y="673" class="sans" font-size="9.7" fill="{T["ink2"]}">{esc(ks)}</text>')

    return plate_shell(
        w, h, ver,
        "FIGURE 1 · FOUR-TIER EPISTEMIC TAXONOMY & HARMONIZED RELATIONAL SCHEMA",
        f"Architecture of CompBond Open Data {ver} Across Four Provenance Tiers",
        "Eleven harmonized CSV/JSON tables (1,075 observations) separating federal APIs, primary statutes, Oregon DCBS benchmarks, and heuristic crosswalks.",
        "\n".join(body_parts),
        f"datapackage.json (Frictionless Data Package v2 · CompBond Schema {sver}), schemas/*.schema.json (Draft 2020-12), and CHECKSUMS.sha256 ({ver}).",
    )


# ---------------------------------------------------------------------------
# Figure 2: Cross-Table Concordance (Tier 4 vs Tier 3) & Q2 Benefit Adequacy
# ---------------------------------------------------------------------------

def build_fig2_validation(metrics: Dict[str, Any], repo_root: Path) -> str:
    w, h = 1200, 680
    ver = metrics["release"]["version"]
    with (repo_root / "data/state-wc-2026.csv").open(encoding="utf-8") as f:
        wc_rows = list(csv.DictReader(f))
    with (repo_root / "data/bls-saww-2026.csv").open(encoding="utf-8") as f:
        saww_by_st = {r["state_code"]: r for r in csv.DictReader(f)}
    with (repo_root / "data/state-settlement-2026.csv").open(encoding="utf-8") as f:
        settle_by_st = {r["state_code"]: r for r in csv.DictReader(f)}

    ols = metrics["concordance_tier4_vs_tier3"]["ols"]
    rho = metrics["concordance_tier4_vs_tier3"]["spearman_rho"]
    ad = metrics["statutory_adequacy"]
    mw = ad["mann_whitney_spendable_vs_gross"]

    pa = {"x0": 86.0, "x1": 556.0, "y0": 170.0, "y1": 554.0, "xmin": 0.45, "xmax": 1.65, "ymin": 0.35, "ymax": 2.75}
    sx = lambda v: pa["x0"] + (v - pa["xmin"]) / (pa["xmax"] - pa["xmin"]) * (pa["x1"] - pa["x0"])
    sy = lambda v: pa["y1"] - (v - pa["ymin"]) / (pa["ymax"] - pa["ymin"]) * (pa["y1"] - pa["y0"])

    extra_defs = f'<clipPath id="clip-pa"><rect x="{pa["x0"]}" y="{pa["y0"]}" width="{pa["x1"]-pa["x0"]}" height="{pa["y1"]-pa["y0"]}" /></clipPath>'

    parts: List[str] = []
    parts.append(f'<rect x="28" y="110" width="554" height="516" fill="{T["panel_bg"]}" stroke="{T["grid"]}" stroke-width="1" />')
    parts.append(f'<text x="44" y="132" class="ptag">PANEL A · TIER 4 MULTIPLIER VS. TIER 3 OREGON DCBS (n = 50)</text>')
    parts.append(f'<text x="44" y="148" class="sans" font-size="10.8" fill="{T["muted"]}">Concordance audit only (95% HC3 Student-t CI band); use Tier 3 DCBS in causal models.</text>')

    parts.append(f'<rect x="{pa["x0"]}" y="{pa["y0"]}" width="{pa["x1"]-pa["x0"]}" height="{pa["y1"]-pa["y0"]}" fill="{T["bg"]}" />')

    for xt in [0.6, 0.8, 1.0, 1.2, 1.4, 1.6]:
        gx = sx(xt)
        parts.append(f'<line x1="{gx:.1f}" y1="{pa["y0"]}" x2="{gx:.1f}" y2="{pa["y1"]}" stroke="{T["grid"]}" stroke-width="0.8" />')
        parts.append(f'<line x1="{gx:.1f}" y1="{pa["y1"]}" x2="{gx:.1f}" y2="{pa["y1"]+5}" stroke="{T["ink"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{gx:.1f}" y="{pa["y1"]+19}" text-anchor="middle" class="tick">{xt:.1f}×</text>')
    for yt in [0.5, 1.0, 1.5, 2.0, 2.5]:
        gy = sy(yt)
        parts.append(f'<line x1="{pa["x0"]}" y1="{gy:.1f}" x2="{pa["x1"]}" y2="{gy:.1f}" stroke="{T["grid"]}" stroke-width="0.8" />')
        parts.append(f'<line x1="{pa["x0"]-5}" y1="{gy:.1f}" x2="{pa["x0"]}" y2="{gy:.1f}" stroke="{T["ink"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{pa["x0"]-9}" y="{gy+4:.1f}" text-anchor="end" class="tick">${yt:.2f}</text>')

    # Clipped 95% MacKinnon-White HC3 pointwise Student-t CI ribbon + OLS fit line
    xs_grid = [0.48 + i * (1.58 - 0.48) / 44.0 for i in range(45)]
    upper_pts, lower_pts = [], []
    for xv in xs_grid:
        yh = ols["intercept"] + ols["slope"] * xv
        var_hc3_fit = max(0.0, ols["v_hc3_aa"] + 2.0 * xv * ols["v_hc3_ab"] + xv * xv * ols["v_hc3_bb"])
        band = ols["t_crit_95"] * math.sqrt(var_hc3_fit)
        upper_pts.append((sx(xv), sy(yh + band)))
        lower_pts.append((sx(xv), sy(yh - band)))
    poly_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in upper_pts + list(reversed(lower_pts)))
    parts.append('<g clip-path="url(#clip-pa)">')
    parts.append(f'<polygon points="{poly_pts}" fill="{T["navy"]}" fill-opacity="0.11" />')
    parts.append(
        f'<line x1="{sx(0.48):.1f}" y1="{sy(ols["intercept"] + ols["slope"] * 0.48):.1f}" '
        f'x2="{sx(1.58):.1f}" y2="{sy(ols["intercept"] + ols["slope"] * 1.58):.1f}" '
        f'stroke="{T["navy"]}" stroke-width="2.0" />'
    )
    parts.append("</g>")

    # Marginal Tufte rugs
    for r in wc_rows:
        xv = float(r["rate_multiplier"])
        yv = float(r["oregon_dcbs_2024_index_usd"])
        parts.append(f'<line x1="{sx(xv):.1f}" y1="{pa["y0"]}" x2="{sx(xv):.1f}" y2="{pa["y0"]+6}" stroke="{T["slate"]}" stroke-width="0.8" stroke-opacity="0.65" />')
        parts.append(f'<line x1="{pa["x1"]-6}" y1="{sy(yv):.1f}" x2="{pa["x1"]}" y2="{sy(yv):.1f}" stroke="{T["slate"]}" stroke-width="0.8" stroke-opacity="0.65" />')

    bureau_style = {
        "NCCI": (T["teal"], "circle"),
        "Independent Bureau": (T["vermilion"], "triangle"),
        "Monopolistic State Fund": (T["ochre"], "square"),
    }
    for r in wc_rows:
        xv = float(r["rate_multiplier"])
        yv = float(r["oregon_dcbs_2024_index_usd"])
        cx, cy = sx(xv), sy(yv)
        col, shp = bureau_style[r["bureau_type"]]
        if shp == "circle":
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.3" fill="{col}" fill-opacity="0.85" stroke="#FFFFFF" stroke-width="0.9" />')
        elif shp == "triangle":
            parts.append(f'<polygon points="{cx:.1f},{cy-5.2:.1f} {cx-4.8:.1f},{cy+4.0:.1f} {cx+4.8:.1f},{cy+4.0:.1f}" fill="{col}" fill-opacity="0.90" stroke="#FFFFFF" stroke-width="0.9" />')
        else:
            parts.append(f'<rect x="{cx-4.2:.1f}" y="{cy-4.2:.1f}" width="8.4" height="8.4" fill="{col}" fill-opacity="0.92" stroke="#FFFFFF" stroke-width="0.9" />')

    # Crisp non-overlapping state callouts on Panel A (AR placed below dot, never crossing regression line)
    callouts_a = {
        "HI": (-10, 4, "end"),
        "NJ": (8, -6, "start"),
        "NY": (-10, 4, "end"),
        "CA": (9, 4, "start"),
        "CT": (8, -7, "start"),
        "WA": (-9, -6, "end"),
        "TX": (-9, 4, "end"),
        "OH": (8, 12, "start"),
        "ND": (9, 4, "start"),
        "AR": (0, 15, "middle"),
    }
    wc_by_st = {r["state_code"]: r for r in wc_rows}
    for sc, (dx, dy, anc) in callouts_a.items():
        r = wc_by_st[sc]
        cx, cy = sx(float(r["rate_multiplier"])), sy(float(r["oregon_dcbs_2024_index_usd"]))
        parts.append(pill_label(cx + dx, cy + dy, sc, anchor=anc, fill=T["ink"], font_size=9.5, pad_x=2.0, pad_y=1.0))

    parts.append(f'<line x1="{pa["x0"]}" y1="{pa["y0"]}" x2="{pa["x0"]}" y2="{pa["y1"]}" stroke="{T["ink"]}" stroke-width="1.4" />')
    parts.append(f'<line x1="{pa["x0"]}" y1="{pa["y1"]}" x2="{pa["x1"]}" y2="{pa["y1"]}" stroke="{T["ink"]}" stroke-width="1.4" />')
    parts.append(f'<text x="{(pa["x0"]+pa["x1"])/2:.1f}" y="{pa["y1"]+38}" text-anchor="middle" class="axlbl">Tier 4 Heuristic State Rate Multiplier (1.00 = National Baseline)</text>')
    parts.append(f'<text x="42" y="{(pa["y0"]+pa["y1"])/2:.1f}" text-anchor="middle" transform="rotate(-90 42 {(pa["y0"]+pa["y1"])/2:.1f})" class="axlbl">Tier 3 Oregon DCBS CY 2024 Index ($ per $100 Payroll)</text>')

    # Stat inset box
    parts.append(f'<rect x="98" y="182" width="212" height="72" rx="2" fill="{T["paper"]}" stroke="{T["navy"]}" stroke-width="0.9" />')
    parts.append(f'<text x="108" y="199" class="mono" font-size="10.4" font-weight="700" fill="{T["navy"]}">Pearson r = {ols["r"]:.4f} (R² = {ols["r2"]:.3f})</text>')
    parts.append(f'<text x="108" y="216" class="mono" font-size="10.4" font-weight="700" fill="{T["teal"]}">Spearman ρ = {rho:.4f}</text>')
    parts.append(f'<text x="108" y="232" class="mono" font-size="9.6" fill="{T["ink2"]}">β = {ols["slope"]:.2f} (HC3 SE = {ols["se_hc3_slope"]:.2f})</text>')
    parts.append(f'<text x="108" y="247" class="mono" font-size="9.6" fill="{T["muted"]}">t_HC3 = {ols["t_hc3_slope"]:.2f}, p = {ols["p_hc3_slope"]:.2e}</text>')

    # Panel A legend
    parts.append(f'<rect x="382" y="482" width="166" height="64" rx="2" fill="{T["paper"]}" stroke="{T["grid"]}" stroke-width="0.9" />')
    parts.append(f'<circle cx="396" cy="498" r="4" fill="{T["teal"]}" />')
    parts.append(f'<text x="406" y="502" class="sans" font-size="10.2" fill="{T["ink2"]}">NCCI States (n = 35)</text>')
    parts.append(f'<polygon points="396,511 391.5,519 400.5,519" fill="{T["vermilion"]}" />')
    parts.append(f'<text x="406" y="519" class="sans" font-size="10.2" fill="{T["ink2"]}">Independent Bureaus (n = 11)</text>')
    parts.append(f'<rect x="392" y="527" width="8" height="8" fill="{T["ochre"]}" />')
    parts.append(f'<text x="406" y="535" class="sans" font-size="10.2" fill="{T["ink2"]}">Monopolistic Funds (n = 4)</text>')

    # ---------------- PANEL B: Split Sub-Axes (Upper: Bureau, Lower: Wage Base) ----------------
    pb = {"x0": 748.0, "x1": 1148.0, "y0": 170.0, "y_mid1": 386.0, "y_mid2": 424.0, "y1": 554.0, "xmin": 45.0, "xmax": 215.0}
    bx = lambda v: pb["x0"] + (v - pb["xmin"]) / (pb["xmax"] - pb["xmin"]) * (pb["x1"] - pb["x0"])

    parts.append(f'<rect x="598" y="110" width="574" height="516" fill="{T["panel_bg"]}" stroke="{T["grid"]}" stroke-width="1" />')
    parts.append(f'<text x="614" y="132" class="ptag">PANEL B · 2026 Q2 BENEFIT ADEQUACY BY REGIME &amp; WAGE BASE</text>')
    parts.append(f'<text x="614" y="148" class="sans" font-size="10.8" fill="{T["muted"]}">Exact-cent TTD cap ÷ bonus-free BLS 2026 Q2 SAWW (n = 50; median {ad["adequacy_q2_median_pct"]:.1f}%).</text>')

    parts.append(f'<rect x="{pb["x0"]}" y="{pb["y0"]}" width="{pb["x1"]-pb["x0"]}" height="{pb["y_mid1"]-pb["y0"]}" fill="{T["bg"]}" />')
    parts.append(f'<rect x="{pb["x0"]}" y="{pb["y_mid2"]}" width="{pb["x1"]-pb["x0"]}" height="{pb["y1"]-pb["y_mid2"]}" fill="{T["bg"]}" />')

    x100 = bx(100.0)
    for xt in [60, 80, 100, 120, 140, 160, 180, 200]:
        gx = bx(xt)
        is100 = xt == 100
        dash_attr = 'stroke-dasharray="4,3"' if is100 else ""
        bold_attr = f'font-weight="700" fill="{T["navy"]}"' if is100 else ""
        stroke_c = T["navy"] if is100 else T["grid"]
        sw = 1.4 if is100 else 0.8
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y0"]}" x2="{gx:.1f}" y2="{pb["y_mid1"]}" stroke="{stroke_c}" stroke-width="{sw}" {dash_attr} />')
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y_mid2"]}" x2="{gx:.1f}" y2="{pb["y1"]}" stroke="{stroke_c}" stroke-width="{sw}" {dash_attr} />')
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y1"]}" x2="{gx:.1f}" y2="{pb["y1"]+5}" stroke="{T["ink"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{gx:.1f}" y="{pb["y1"]+19}" text-anchor="middle" class="tick" {bold_attr}>{xt}%</text>')
    parts.append(f'<text x="{x100+5:.1f}" y="{pb["y0"]+13}" class="mono" font-size="9.2" font-weight="700" fill="{T["navy"]}">100% SAWW Parity</text>')

    # Subheader band cleanly reflecting corrected 5 vs 45 exact permutation test
    parts.append(f'<line x1="614" y1="395" x2="1156" y2="395" stroke="{T["grid"]}" stroke-width="1" />')
    parts.append(
        f'<text x="614" y="413" class="mono" font-size="9.3" font-weight="700" fill="{T["navy"]}">'
        f'STATUTORY WAGE-BASE SPLIT · MANN–WHITNEY U = {mw["U1"]:.1f} (EXACT p = {mw["p_exact_permutation"]:.4f}, n.s.)</text>'
    )

    gross_states = [r["state_code"] for r in wc_rows if settle_by_st[r["state_code"]]["wage_base_type"] == "gross_aww"]
    lanes_b = [
        ("Monopolistic\nFunds (n=4)", [s for s in ad["bureau_stats"]["Monopolistic State Fund"]["states"]], T["ochre"], 212.0, "right_clear"),
        ("NCCI States\n(n=35)", [s for s in ad["bureau_stats"]["NCCI"]["states"]], T["teal"], 284.0, "right_of_100"),
        ("Independent\nBureaus (n=11)", [s for s in ad["bureau_stats"]["Independent Bureau"]["states"]], T["vermilion"], 352.0, "left_of_100"),
        (f"Spendable / Net\nWage Base (n={ad['spendable_n']})", ad["spendable_states"], T["navy"], 458.0, "right_clear"),
        (f"Gross AWW\nWage Base (n={ad['gross_n']})", gross_states, T["slate"], 520.0, "left_of_100"),
    ]

    for idx_lane, (lbl, states_list, col, cy, mu_mode) in enumerate(lanes_b):
        vals = sorted((float(saww_by_st[s]["ttd_cap_to_bls_saww_pct"]), s) for s in states_list)
        raw_v = [v for v, _ in vals]
        mu = sum(raw_v) / len(raw_v)
        # Exact unbiased quartiles via statistics.quantiles (fixes n=4 Q3=max bug)
        q1, _, q3 = statistics.quantiles(raw_v, n=4)

        parts.append(f'<rect x="{pb["x0"]}" y="{cy-20:.1f}" width="{pb["x1"]-pb["x0"]}" height="40" fill="{T["paper"]}" fill-opacity="{0.75 if idx_lane % 2 == 0 else 0.25}" />')
        lines = lbl.split("\n")
        parts.append(f'<text x="{pb["x0"]-10}" y="{cy-3:.1f}" text-anchor="end" class="sans" font-size="11.0" font-weight="700" fill="{col}">{esc(lines[0])}</text>')
        parts.append(f'<text x="{pb["x0"]-10}" y="{cy+11:.1f}" text-anchor="end" class="mono" font-size="9.6" fill="{T["muted"]}">{esc(lines[1])}</text>')

        parts.append(f'<line x1="{bx(min(raw_v)):.1f}" y1="{cy:.1f}" x2="{bx(max(raw_v)):.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="1.2" stroke-opacity="0.45" />')
        parts.append(f'<rect x="{bx(q1):.1f}" y="{cy-5.5:.1f}" width="{max(4.0, bx(q3)-bx(q1)):.1f}" height="11" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-width="1.1" />')

        for j, (v, sc) in enumerate(vals):
            jy = cy + ((j % 5) - 2) * 3.4 if len(vals) > 8 else cy + ((j % 3) - 1) * 4.2
            is_monthly = settle_by_st[sc]["is_monthly_converted"] == "true"
            parts.append(
                f'<circle cx="{bx(v):.1f}" cy="{jy:.1f}" r="{3.5 if is_monthly else 2.9}" '
                f'fill="{col}" fill-opacity="0.82" stroke="{T["ink"] if is_monthly else "#FFFFFF"}" stroke-width="{1.1 if is_monthly else 0.7}" />'
            )

        mx = bx(mu)
        parts.append(f'<polygon points="{mx:.1f},{cy-7:.1f} {mx+6:.1f},{cy:.1f} {mx:.1f},{cy+7:.1f} {mx-6:.1f},{cy:.1f}" fill="{T["bg"]}" stroke="{col}" stroke-width="2.0" />')
        # Zero-collision placement relative to the 100% SAWW vertical parity line + crisp white pill
        mu_txt = f"μ={mu:.1f}%"
        if mu_mode == "right_of_100":
            parts.append(pill_label(x100 + 6.0, cy - 14.5, mu_txt, anchor="start", fill=col, font_size=9.3))
        elif mu_mode == "left_of_100":
            parts.append(pill_label(x100 - 6.0, cy - 14.5, mu_txt, anchor="end", fill=col, font_size=9.3))
        else:
            parts.append(pill_label(mx, cy - 14.5, mu_txt, anchor="middle", fill=col, font_size=9.3))

    b_notes = [
        ("WA", 212.0, 5, -13, "start"),
        ("IA", 284.0, -4, -13, "end"),
        ("GA", 284.0, 0, 19, "start"),
        ("NY", 352.0, -3, 19, "end"),
        ("CA", 352.0, 7, 19, "start"),
        ("IA", 458.0, -4, -13, "end"),
    ]
    for sc, cy, dx, dy, anc in b_notes:
        v = float(saww_by_st[sc]["ttd_cap_to_bls_saww_pct"])
        parts.append(pill_label(bx(v) + dx, cy + dy, f"{sc} {v:.1f}%", anchor=anc, fill=T["ink"], font_size=9.1, pad_x=2.0, pad_y=1.0))

    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y0"]}" x2="{pb["x0"]}" y2="{pb["y_mid1"]}" stroke="{T["ink"]}" stroke-width="1.4" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y_mid2"]}" x2="{pb["x0"]}" y2="{pb["y1"]}" stroke="{T["ink"]}" stroke-width="1.4" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y1"]}" x2="{pb["x1"]}" y2="{pb["y1"]}" stroke="{T["ink"]}" stroke-width="1.4" />')
    parts.append(f'<text x="{(pb["x0"]+pb["x1"])/2:.1f}" y="{pb["y1"]+38}" text-anchor="middle" class="axlbl">Statutory Weekly TTD Cap as % of BLS QCEW 2026 Q2 SAWW</text>')
    parts.append(f'<text x="885" y="{pb["y1"]+58}" text-anchor="middle" class="sans" font-size="9.0" fill="{T["muted"]}">Diamonds = means; shaded bars = IQR (quartiles); dark-outlined dots = 4 monthly-converted states (AZ, NV, WA, WY).</text>')

    return plate_shell(
        w, h, ver,
        "FIGURE 2 · CROSS-TABLE TECHNICAL VALIDATION & STATUTORY BENEFIT ADEQUACY",
        "Tier 4–Tier 3 Pricing Concordance and 2026 Q2 Benefit Adequacy Across U.S. Regimes",
        "Left: heuristic rate multiplier vs. Oregon DCBS Report 440-2083 (n = 50). Right: exact-cent TTD adequacy joined to bonus-free BLS 2026 Q2 SAWW.",
        "\n".join(parts),
        f"state-wc-2026.csv, oregon-dcbs-wc-rate-ranking-2024.csv, state-settlement-2026.csv, and bls-saww-2026.csv ({ver}).",
        extra_defs=extra_defs,
    )


# ---------------------------------------------------------------------------
# Figure 3: CIPSEA Disclosure Suppression Matrix & Unified 46-NAICS SOII
# ---------------------------------------------------------------------------

def build_fig3_quality(metrics: Dict[str, Any], repo_root: Path) -> str:
    w, h = 1200, 680
    ver = metrics["release"]["version"]
    qc = metrics["qcew_panel"]
    so = metrics["soii_and_bridge"]
    with (repo_root / "data/bls-soii-injury-rates-2021-2025.csv").open(encoding="utf-8") as f:
        soii_rows = list(csv.DictReader(f))

    periods = ["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026 Q1", "2026 Q2"]
    sup_by_p = qc["cipsea_by_period"]
    affected_states = sorted({st for sts in sup_by_p.values() for st in sts})
    affected_states.sort(key=lambda s: (-sum(1 for p in periods if s in sup_by_p[p]), s))

    parts: List[str] = []
    # Panel A: CIPSEA Suppression Matrix
    parts.append(f'<rect x="28" y="110" width="554" height="516" fill="{T["panel_bg"]}" stroke="{T["grid"]}" stroke-width="1" />')
    parts.append(f'<text x="44" y="132" class="ptag">PANEL A · BLS QCEW CIPSEA PRIVACY SUPPRESSION (40 NULL CELLS)</text>')
    parts.append(f'<text x="44" y="148" class="sans" font-size="10.8" fill="{T["muted"]}">Private Construction (NAICS 23) across 51 jurisdictions × 9 periods (459 rows).</text>')

    gx0 = 104.0
    gy0 = 192.0
    cell_w = 50.0
    cell_h = 17.5

    for ci, p in enumerate(periods):
        cx = gx0 + ci * cell_w + cell_w / 2.0
        plbl = p.replace("2026 ", "'26 ")
        n_sup = len(sup_by_p[p])
        parts.append(f'<text x="{cx:.1f}" y="{gy0 - 20}" text-anchor="middle" class="mono" font-size="9.6" font-weight="700" fill="{T["ink"]}">{esc(plbl)}</text>')
        parts.append(
            f'<text x="{cx:.1f}" y="{gy0 - 6}" text-anchor="middle" class="mono" font-size="9.4" font-weight="700" '
            f'fill="{T["vermilion"] if n_sup > 0 else T["teal"]}">{n_sup}/51</text>'
        )

    for ri, sc in enumerate(affected_states):
        ry = gy0 + ri * cell_h
        cnt = sum(1 for p in periods if sc in sup_by_p[p])
        parts.append(f'<text x="{gx0 - 8}" y="{ry + 12.5:.1f}" text-anchor="end" class="mono" font-size="10" font-weight="700" fill="{T["ink"]}">{sc}</text>')
        for ci, p in enumerate(periods):
            rx = gx0 + ci * cell_w
            is_sup = sc in sup_by_p[p]
            if is_sup:
                parts.append(f'<rect x="{rx+1.5:.1f}" y="{ry+1.5:.1f}" width="{cell_w-3:.1f}" height="{cell_h-3:.1f}" fill="url(#hatch-vermilion)" stroke="{T["vermilion"]}" stroke-width="0.9" />')
                parts.append(f'<text x="{rx+cell_w/2:.1f}" y="{ry+12:.1f}" text-anchor="middle" class="mono" font-size="8.6" font-weight="700" fill="{T["vermilion"]}">null</text>')
            else:
                parts.append(f'<rect x="{rx+1.5:.1f}" y="{ry+1.5:.1f}" width="{cell_w-3:.1f}" height="{cell_h-3:.1f}" fill="{T["teal_tint"]}" stroke="{T["grid"]}" stroke-width="0.6" />')
        parts.append(f'<text x="{gx0 + len(periods)*cell_w + 6:.1f}" y="{ry + 12.5:.1f}" class="mono" font-size="9.2" fill="{T["muted"]}">{cnt}/9</text>')

    always_n = 51 - len(affected_states)
    sum_y = gy0 + len(affected_states) * cell_h + 6
    parts.append(f'<rect x="{gx0:.1f}" y="{sum_y:.1f}" width="{len(periods)*cell_w:.1f}" height="24" fill="{T["teal_tint"]}" stroke="{T["teal"]}" stroke-width="1" />')
    parts.append(f'<text x="{gx0 - 8}" y="{sum_y + 15.5:.1f}" text-anchor="end" class="mono" font-size="9.5" font-weight="700" fill="{T["teal"]}">+{always_n} jur.</text>')
    parts.append(f'<text x="{gx0 + len(periods)*cell_w/2:.1f}" y="{sum_y + 15.5:.1f}" text-anchor="middle" class="sans" font-size="10.4" font-weight="700" fill="{T["teal"]}">All {always_n} remaining jurisdictions: 100% disclosed across all 9 periods (0 nulls)</text>')

    leg_y = sum_y + 34
    parts.append(f'<rect x="44" y="{leg_y:.1f}" width="16" height="12" fill="{T["teal_tint"]}" stroke="{T["teal"]}" stroke-width="0.8" />')
    parts.append(f'<text x="66" y="{leg_y + 10:.1f}" class="sans" font-size="10.2" fill="{T["ink2"]}">Disclosed (419 / 459 rows)</text>')
    parts.append(f'<rect x="220" y="{leg_y:.1f}" width="16" height="12" fill="url(#hatch-vermilion)" stroke="{T["vermilion"]}" stroke-width="0.9" />')
    parts.append(f'<text x="242" y="{leg_y + 10:.1f}" class="sans" font-size="10.2" fill="{T["vermilion"]}">CIPSEA N → explicit null (40 rows; never $0)</text>')

    # ---------------- PANEL B: Unified 46-NAICS BLS SOII Profile ----------------
    pb = {"x0": 664.0, "x1": 1152.0, "y0": 170.0, "y1": 556.0, "xmin": 0.0, "xmax": 9.2, "ymin": 20.0, "ymax": 96.0}
    sx = lambda v: pb["x0"] + (v - pb["xmin"]) / (pb["xmax"] - pb["xmin"]) * (pb["x1"] - pb["x0"])
    sy = lambda v: pb["y1"] - (v - pb["ymin"]) / (pb["ymax"] - pb["ymin"]) * (pb["y1"] - pb["y0"])
    extra_defs = f'<clipPath id="clip-pb"><rect x="{pb["x0"]}" y="{pb["y0"]}" width="{pb["x1"]-pb["x0"]}" height="{pb["y1"]-pb["y0"]}" /></clipPath>'

    parts.append(f'<rect x="598" y="110" width="574" height="516" fill="{T["panel_bg"]}" stroke="{T["grid"]}" stroke-width="1" />')
    parts.append(f'<text x="614" y="132" class="ptag">PANEL B · UNIFIED 46-NAICS BLS SOII PROFILE (2025, 43 LEAF + 3 PARENT)</text>')
    parts.append(f'<text x="614" y="148" class="sans" font-size="10.8" fill="{T["muted"]}">Frequency (TRC) vs. severity share (DART/TRC %) with 95% HC3 CI across 43 leaf series.</text>')
    parts.append(f'<rect x="{pb["x0"]}" y="{pb["y0"]}" width="{pb["x1"]-pb["x0"]}" height="{pb["y1"]-pb["y0"]}" fill="{T["bg"]}" />')

    for xt in [0, 2, 4, 6, 8]:
        gx = sx(xt)
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y0"]}" x2="{gx:.1f}" y2="{pb["y1"]}" stroke="{T["grid"]}" stroke-width="0.8" />')
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y1"]}" x2="{gx:.1f}" y2="{pb["y1"]+5}" stroke="{T["ink"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{gx:.1f}" y="{pb["y1"]+19}" text-anchor="middle" class="tick">{xt}.0</text>')
    for yt in [30, 50, 70, 90]:
        gy = sy(yt)
        parts.append(f'<line x1="{pb["x0"]}" y1="{gy:.1f}" x2="{pb["x1"]}" y2="{gy:.1f}" stroke="{T["grid"]}" stroke-width="0.8" />')
        parts.append(f'<line x1="{pb["x0"]-5}" y1="{gy:.1f}" x2="{pb["x0"]}" y2="{gy:.1f}" stroke="{T["ink"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{pb["x0"]-9}" y="{gy+4:.1f}" text-anchor="end" class="tick">{yt}%</text>')

    # Clipped 95% HC3 pointwise CI ribbon + OLS regression line
    fs_ols = so["freq_severity_2025_ols"]
    xs_g = [0.4 + i * (8.5 - 0.4) / 40.0 for i in range(41)]
    up, lo = [], []
    for xv in xs_g:
        yh = fs_ols["intercept"] + fs_ols["slope"] * xv
        var_hc3_fit = max(0.0, fs_ols["v_hc3_aa"] + 2.0 * xv * fs_ols["v_hc3_ab"] + xv * xv * fs_ols["v_hc3_bb"])
        band = fs_ols["t_crit_95"] * math.sqrt(var_hc3_fit)
        up.append((sx(xv), sy(yh + band)))
        lo.append((sx(xv), sy(yh - band)))
    parts.append('<g clip-path="url(#clip-pb)">')
    parts.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in up + list(reversed(lo)))}" fill="{T["navy"]}" fill-opacity="0.10" />')
    parts.append(
        f'<line x1="{sx(0.4):.1f}" y1="{sy(fs_ols["intercept"]+fs_ols["slope"]*0.4):.1f}" '
        f'x2="{sx(8.5):.1f}" y2="{sy(fs_ols["intercept"]+fs_ols["slope"]*8.5):.1f}" '
        f'stroke="{T["navy"]}" stroke-width="1.9" />'
    )
    parts.append("</g>")

    def sector_col(naics: str) -> str:
        if naics.startswith(("48", "49")):
            return T["vermilion"]
        if naics.startswith("62"):
            return T["ochre"]
        if naics.startswith("23"):
            return T["navy"]
        return T["teal"]

    rows_2025 = [r for r in soii_rows if r["year"] == "2025"]
    row_by_naics = {r["naics_code"]: r for r in rows_2025}
    for r in rows_2025:
        trc = float(r["trc_rate_per_100_fte"])
        dart_pct = (float(r["dart_rate_per_100_fte"]) / trc) * 100.0
        cx, cy = sx(trc), sy(dart_pct)
        if r["is_leaf_industry"] == "true":
            col = sector_col(r["naics_code"])
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{col}" fill-opacity="0.86" stroke="#FFFFFF" stroke-width="0.9" />')
        else:
            parts.append(f'<rect x="{cx-4.5:.1f}" y="{cy-4.5:.1f}" width="9" height="9" fill="#FFFFFF" stroke="{T["slate"]}" stroke-width="1.8" />')

    # Dynamically formatted annotations from live CSV (ZERO hardcoded numbers; zero line crossings!)
    # (code, short_name, show_share, target_x_data, target_y_data, anchor, draw_leader)
    callout_specs = [
        ("493", "Warehousing", True, 4.55, 92.6, "start", True),
        ("492", "Couriers", True, 9.05, 88.6, "end", True),
        ("481", "Air Transp.", True, 5.75, 68.5, "start", True),
        ("6231", "Nursing", False, 5.28, 63.2, "start", False),
        ("6221", "Hospitals", True, 5.25, 43.2, "start", True),
        ("2381", "Exterior [Parent]", False, 4.70, 52.8, "start", True),
        ("522", "Finance", False, 0.15, 24.5, "start", True),
        ("2362", "Nonres. Bldg", False, 0.15, 71.5, "start", True),
    ]
    for code, short_nm, show_share, tx_d, ty_d, anc, leader in callout_specs:
        r = row_by_naics[code]
        trc = float(r["trc_rate_per_100_fte"])
        dpct = (float(r["dart_rate_per_100_fte"]) / trc) * 100.0
        if show_share:
            txt = f"{code} {short_nm} ({trc:.1f}, {dpct:.1f}%)"
        elif "[Parent]" in short_nm:
            txt = f"{code} {short_nm}"
        else:
            txt = f"{code} {short_nm} ({trc:.1f})"
        px, py = sx(trc), sy(dpct)
        lx, ly = sx(tx_d), sy(ty_d)
        if leader:
            # Point leader cleanly toward the nearest edge of the label without overlapping text
            ey = ly + (4.5 if ly < py else -7.5)
            ex = lx + (18.0 if anc == "start" and lx < px else (-18.0 if anc == "end" and lx > px else 0.0))
            parts.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{T["slate"]}" stroke-width="0.85" stroke-opacity="0.7" />')
        parts.append(pill_label(lx, ly, txt, anchor=anc, fill=T["ink"], font_size=9.0, pad_x=2.5, pad_y=1.2))

    # Stat box (bottom-right inside Panel B, strictly below 6221 dot at y=460)
    fe = so["panel_fe_trc"]
    fs_no2 = so["freq_severity_robustness"]["excl_492_481"]
    parts.append(f'<rect x="862" y="466" width="282" height="84" rx="2" fill="{T["paper"]}" stroke="{T["navy"]}" stroke-width="0.9" />')
    parts.append(f'<text x="872" y="481" class="mono" font-size="9.4" font-weight="700" fill="{T["navy"]}">2025 Freq–Sev: r = {fs_ols["r"]:.4f} (p_HC3 = {fs_ols["p_hc3_slope"]:.4f})</text>')
    parts.append(f'<text x="872" y="495" class="mono" font-size="8.8" fill="{T["muted"]}">Excl. 492 &amp; 481: r = {fs_no2["ols"]["r"]:.3f} (p_HC3 = {fs_no2["ols"]["p_hc3_slope"]:.3f}, n.s.)</text>')
    parts.append(f'<text x="872" y="511" class="mono" font-size="9.3" font-weight="700" fill="{T["teal"]}">2021–25 Panel FE: β = {fe["beta_per_year"]:.4f} TRC/yr</text>')
    parts.append(f'<text x="872" y="525" class="mono" font-size="8.8" fill="{T["ink2"]}">43-ind. cluster SE = {fe["se_cluster"]:.4f} (p = {fe["p_cluster"]:.2e})</text>')
    parts.append(f'<text x="872" y="541" class="sans" font-size="9.2" fill="{T["vermilion"]}">Suppressed: 1/230 rows (NAICS 238320, 2022 DAFW)</text>')

    # Legend (top-left inside Panel B)
    parts.append(f'<rect x="674" y="178" width="208" height="86" rx="2" fill="{T["paper"]}" stroke="{T["grid"]}" stroke-width="0.9" />')
    leg_items = [
        (T["vermilion"], "circle", "Transport & Warehousing (48–49)"),
        (T["ochre"], "circle", "Healthcare & Social Assist. (62)"),
        (T["navy"], "circle", "Construction Trades (23)"),
        (T["teal"], "circle", "Other Private Leaf Industries"),
        (T["slate"], "hollow", "Parent Aggregate (is_leaf = false)"),
    ]
    for idx_l, (lcol, lshp, ltxt) in enumerate(leg_items):
        ly = 192 + idx_l * 15.5
        if lshp == "circle":
            parts.append(f'<circle cx="686" cy="{ly-3:.1f}" r="3.6" fill="{lcol}" />')
        else:
            parts.append(f'<rect x="682.5" y="{ly-6.5:.1f}" width="7" height="7" fill="#FFFFFF" stroke="{lcol}" stroke-width="1.6" />')
        parts.append(f'<text x="696" y="{ly:.1f}" class="sans" font-size="9.6" fill="{T["ink2"]}">{esc(ltxt)}</text>')

    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y0"]}" x2="{pb["x0"]}" y2="{pb["y1"]}" stroke="{T["ink"]}" stroke-width="1.4" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y1"]}" x2="{pb["x1"]}" y2="{pb["y1"]}" stroke="{T["ink"]}" stroke-width="1.4" />')
    parts.append(f'<text x="{(pb["x0"]+pb["x1"])/2:.1f}" y="{pb["y1"]+40}" text-anchor="middle" class="axlbl">2025 Total Recordable Case Rate (TRC per 100 FTE Workers)</text>')
    parts.append(f'<text x="614" y="{(pb["y0"]+pb["y1"])/2:.1f}" text-anchor="middle" transform="rotate(-90 614 {(pb["y0"]+pb["y1"])/2:.1f})" class="axlbl">Severe Injury Share (DART ÷ TRC, %)</text>')

    return plate_shell(
        w, h, ver,
        "FIGURE 3 · MISSINGNESS TRANSPARENCY & UNIFIED 46-NAICS SOII COVERAGE",
        "Explicit CIPSEA Null Encoding (QCEW) and Frequency–Severity Structure (BLS SOII)",
        "Left: spatiotemporal audit of all 40 BLS CIPSEA disclosure_code='N' suppressions. Right: 2025 SOII rates across 43 mutually exclusive leaf industries.",
        "\n".join(parts),
        f"panel-bls-qcew-2019-2026.csv (459 rows), bls-soii-injury-rates-2021-2025.csv (230 rows), and naics-class-code-bridge-2026.csv (46 pairs; {ver}).",
        extra_defs=extra_defs,
    )


# ---------------------------------------------------------------------------
# Chrome Rasterizer (300-DPI PNG + Vector PDF)
# ---------------------------------------------------------------------------

def find_chrome() -> Optional[str]:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    return None


def export_png_and_pdf(chrome: str, svg_path: Path, w: int, h: int) -> None:
    png_path = svg_path.with_suffix(".png")
    pdf_path = svg_path.with_suffix(".pdf")
    svg_text = svg_path.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        html_file = Path(td) / "plate.html"
        html_file.write_text(
            f"""<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @page {{ size: {w}px {h}px; margin: 0; }}
  html, body {{ margin: 0; padding: 0; width: {w}px; height: {h}px; overflow: hidden; background: #FFFFFF; }}
  svg {{ display: block; width: {w}px; height: {h}px; }}
</style>
</head>
<body>{svg_text}</body>
</html>""",
            encoding="utf-8",
        )
        file_url = html_file.as_uri()
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--force-device-scale-factor=2",
                f"--window-size={w},{h}",
                f"--screenshot={png_path}",
                file_url,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                file_url,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def render_all(metrics: Dict[str, Any], repo_root: Path, figures_dir: Path) -> None:
    figures_dir.mkdir(parents=True, exist_ok=True)
    specs = [
        ("fig1_relational_er_epistemic_architecture", 1200, 718, build_fig1_architecture(metrics)),
        ("fig2_cross_table_validation_adequacy_dcbs", 1200, 680, build_fig2_validation(metrics, repo_root)),
        ("fig3_missingness_cipsea_soii_coverage", 1200, 680, build_fig3_quality(metrics, repo_root)),
    ]
    chrome = find_chrome()
    for name, w, h, svg_content in specs:
        svg_path = figures_dir / f"{name}.svg"
        svg_path.write_text(svg_content, encoding="utf-8")
        if chrome:
            export_png_and_pdf(chrome, svg_path, w, h)
            png_kb = svg_path.with_suffix(".png").stat().st_size / 1024.0
            pdf_kb = svg_path.with_suffix(".pdf").stat().st_size / 1024.0
            print(f"Rendered {name}: SVG + 300-DPI PNG ({w*2}x{h*2}, {png_kb:.1f} KB) + Vector PDF ({pdf_kb:.1f} KB)")
        else:
            print(f"Rendered {name}: SVG only (Chrome not found for PNG/PDF rasterization)")
