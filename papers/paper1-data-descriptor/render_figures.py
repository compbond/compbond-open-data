#!/usr/bin/env python3
"""
Publication-Grade Vector Figure Renderer for CompBond Paper 1
=============================================================
Nature Scientific Data / AER / RDJ visual specification (1:1 point-budget):
  - Native print canvas width 680 px (printed at 6.5 in -> 1 px = 0.688 pt;
    even at 6.0 in -> 1 px = 0.635 pt), keeping body & annotation typography
    solidly in the 6.5–8.2 pt journal range with zero sub-6pt micro-text.
  - Pure white #FFFFFF canvas, open left/bottom axes, zero redundant internal
    headers/DOIs/footers/KPI scoreboards (managed by journal captions).
  - Semantic color purity: auxiliary note boxes use neutral cool slate;
    orthogonal monthly-converted highlights use neutral fill + dark ring;
    multi-category scatters use dual color + shape encoding (colorblind & B/W safe).
  - Strictly data-driven from live compbond-open-data CSVs & paper1_metrics.json.

Outputs per figure:
  - Lossless standalone SVG (`fig*.svg`)
  - 366-DPI (2380px-wide) PNG (`fig*.png`) via Headless Chrome
  - Vector PDF (`fig*.pdf`) via Headless Chrome (for LaTeX `\includegraphics`)

License: MIT License (script); generated figures CC BY 4.0.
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
from typing import Any, Dict, List, Optional, Tuple

# Colorblind-safe Okabe-Ito-derived journal palette on pure white
T = {
    "bg": "#FFFFFF",
    "ink": "#111827",
    "ink2": "#334155",
    "muted": "#64748B",
    "axis": "#1E293B",
    "grid": "#EBECEF",
    "border": "#CBD5E1",
    "neutral_bg": "#F8FAFC",
    "navy": "#1B365D",
    "teal": "#0D7360",
    "teal_soft": "#E9F5F2",
    "vermilion": "#C0392B",
    "vermilion_soft": "#FCECEB",
    "ochre": "#B06A12",
    "slate": "#5B7083",
}

MINUS = "\u2212"  # True mathematical minus sign (−)


def esc(s: Any) -> str:
    return html.escape(str(s), quote=True)


def fmt_minus(val: float, fmt: str) -> str:
    return format(val, fmt).replace("-", MINUS)


def fmt_sci_tspans(val: float, sig: int = 2) -> str:
    """Format scientific p-value as SVG tspans: 4.36 × 10⁻⁹ (no ugly e-09)."""
    mant, exp_s = f"{val:.{sig}e}".split("e")
    exp_i = int(exp_s)
    exp_txt = f"{MINUS}{abs(exp_i)}" if exp_i < 0 else str(exp_i)
    return (
        f'{mant} \u00d7 10'
        f'<tspan dy="-3.4" font-size="76%">{exp_txt}</tspan>'
        f'<tspan dy="3.4" font-size="100%"></tspan>'
    )


def pill_label(
    x: float,
    y: float,
    text: str,
    anchor: str = "start",
    fill: str = T["ink"],
    font_size: float = 10.0,
    cls: str = "sans",
    bold: bool = False,
    pad_x: float = 2.4,
    pad_y: float = 1.2,
) -> str:
    """Crisp text with opaque white halo <rect> (zero Chrome PDF OCR text duplication)."""
    char_w = font_size * (0.60 if cls == "mono" else 0.52)
    bw = len(text) * char_w + 2.0 * pad_x
    bh = font_size + 2.0 * pad_y + 0.8
    if anchor == "middle":
        rx = x - bw / 2.0
    elif anchor == "end":
        rx = x - bw + pad_x
    else:
        rx = x - pad_x
    ry = y - font_size * 0.82 - pad_y
    fw = ' font-weight="600"' if bold else ""
    return (
        f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
        f'rx="1.8" fill="#FFFFFF" fill-opacity="0.95" />'
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="{cls}" '
        f'font-size="{font_size}"{fw} fill="{fill}">{esc(text)}</text>'
    )


def pill_label_2line(
    x: float,
    y: float,
    line1: str,
    line2: str,
    anchor: str = "start",
    fill: str = T["ink"],
    font_size: float = 9.8,
    pad_x: float = 2.2,
    pad_y: float = 1.2,
) -> str:
    """Compact two-line haloed callout label for dense scatter plots."""
    w1 = len(line1) * font_size * 0.53
    w2 = len(line2) * (font_size - 0.3) * 0.50
    bw = max(w1, w2) + 2.0 * pad_x
    lh = font_size + 1.6
    bh = lh + font_size + 2.0 * pad_y
    if anchor == "middle":
        rx = x - bw / 2.0
    elif anchor == "end":
        rx = x - bw + pad_x
    else:
        rx = x - pad_x
    ry = y - font_size * 0.82 - pad_y
    return (
        f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
        f'rx="1.8" fill="#FFFFFF" fill-opacity="0.95" />'
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="sans" '
        f'font-size="{font_size}" font-weight="600" fill="{fill}">{esc(line1)}</text>'
        f'<text x="{x:.1f}" y="{y + lh:.1f}" text-anchor="{anchor}" class="sans" '
        f'font-size="{font_size - 0.3:.1f}" fill="{T["ink2"]}">{esc(line2)}</text>'
    )


def svg_shell(w: int, h: int, body: str, extra_defs: str = "") -> str:
    """Clean Nature/AER pure-white SVG wrapper with zero banner/footer bloat."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <style>
      .sans {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "SFMono-Regular", Menlo, Consolas, monospace; }}
      .plabel {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 15.0px; font-weight: 700; fill: {T['ink']}; }}
      .psub {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 11.2px; font-weight: 500; fill: {T['ink2']}; }}
      .axlbl {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 11.4px; font-weight: 600; fill: {T['ink']}; }}
      .tick {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 10.2px; fill: {T['ink2']}; }}
      .it {{ font-style: italic; }}
    </style>
    <pattern id="hatch-vermilion" width="5.2" height="5.2" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
      <rect width="5.2" height="5.2" fill="{T['vermilion_soft']}" />
      <line x1="0" y1="0" x2="0" y2="5.2" stroke="{T['vermilion']}" stroke-width="1.35" stroke-opacity="0.72" />
    </pattern>
    <marker id="arr-solid" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.0" markerHeight="6.0" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['navy']}" />
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.0" markerHeight="6.0" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['teal']}" />
    </marker>
    <marker id="arr-ochre" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.0" markerHeight="6.0" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['ochre']}" />
    </marker>
    <marker id="arr-vermilion" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.0" markerHeight="6.0" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['vermilion']}" />
    </marker>
    <marker id="arr-dashed" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.0" markerHeight="6.0" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['slate']}" />
    </marker>
    {extra_defs}
  </defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{T['bg']}" />
  {body}
</svg>
"""


# ---------------------------------------------------------------------------
# Figure 1: Four-Tier Epistemic Taxonomy & Relational Schema (680 x 496 px)
# ---------------------------------------------------------------------------

def build_fig1_architecture(metrics: Dict[str, Any]) -> str:
    w, h = 680, 496
    inv = {t["name"]: t for t in metrics["inventory"]}
    ad = metrics["statutory_adequacy"]
    sb = metrics["surety_and_class_codes"]

    def card(
        x: float,
        y: float,
        cw: float,
        ch: float,
        name: str,
        accent: str,
        note1: str,
        note2: str = "",
    ) -> str:
        t = inv[name]
        pk = ", ".join(t["primary_key"])
        dims = f"{t['rows']}\u00d7{t['columns']}"
        # Keep every text >= 9.3px (>= 6.4pt printed at 6.5 in!)
        name_fs = 9.3 if len(name) > 28 else 9.8
        pk_fs = 8.9 if len(pk) > 20 else 9.3
        out = [
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="2.5" fill="#FFFFFF" stroke="{T["border"]}" stroke-width="1.05" />',
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="3.0" rx="1" fill="{accent}" />',
            f'<text x="{x + 7:.1f}" y="{y + 17.0:.1f}" class="mono" font-size="{name_fs}" font-weight="700" fill="{accent}">{esc(name)}</text>',
            f'<text x="{x + 7:.1f}" y="{y + 32.0:.1f}" class="sans" font-size="9.6" fill="{T["ink"]}"><tspan font-weight="700">PK:</tspan> <tspan class="mono" font-size="{pk_fs}">{esc(pk)}</tspan></text>',
            f'<text x="{x + cw - 7:.1f}" y="{y + 32.0:.1f}" text-anchor="end" class="sans" font-size="9.6" font-weight="600" fill="{T["muted"]}">{dims}</text>',
            f'<text x="{x + 7:.1f}" y="{y + 47.0:.1f}" class="sans" font-size="9.9" fill="{T["ink2"]}">{esc(note1)}</text>',
        ]
        if note2:
            out.append(f'<text x="{x + 7:.1f}" y="{y + 61.0:.1f}" class="sans" font-size="9.5" fill="{T["muted"]}">{esc(note2)}</text>')
        return "\n".join(out)

    parts: List[str] = []

    # Minimalist left tier labels (x=8..86)
    tiers = [
        (12, 74, "Tier 1", ["Federal APIs", "QCEW & SOII"], T["teal"]),
        (116, 158, "Tier 2", ["Primary", "Statutes &", "Regulations"], T["navy"]),
        (294, 68, "Tier 3", ["Agency", "Benchmark"], T["ochre"]),
        (382, 72, "Tier 4", ["Heuristic &", "1NF Bridge"], T["vermilion"]),
    ]
    for ty, th, tname, tlines, tcol in tiers:
        parts.append(f'<rect x="8" y="{ty}" width="3.5" height="{th}" rx="1" fill="{tcol}" />')
        parts.append(f'<text x="17" y="{ty + 16}" class="sans" font-size="11.5" font-weight="700" fill="{tcol}">{tname}</text>')
        for idx, ln in enumerate(tlines):
            parts.append(f'<text x="17" y="{ty + 31 + idx * 13.5:.1f}" class="sans" font-size="9.8" fill="{T["ink2"]}">{esc(ln)}</text>')

    for sep_y in [101, 283, 372]:
        parts.append(f'<line x1="8" y1="{sep_y}" x2="672" y2="{sep_y}" stroke="{T["grid"]}" stroke-width="1.0" />')

    # Left FK gutter x=88..116 (rails at x=96 and x=109 -> 13px separation)
    # Entity cards span x=118..658 (540 px); right dashed rail at x=668

    # --- Tier 1 (y=12, h=74): 3 cards (198 + 6 + 138 + 6 + 192 = 540) ---
    parts.append(card(118, 12, 198, 74, "panel-bls-qcew-2019-2026", T["teal"],
                      "51 jur. \u00d7 9 periods; 40 CIPSEA nulls", "1 FK: state_code \u2192 oregon-dcbs"))
    parts.append(card(322, 12, 138, 74, "bls-saww-2026", T["teal"],
                      "2026 Q2 SAWW & cap ratio", "2 FKs \u2192 state-wc-2026"))
    parts.append(card(466, 12, 192, 74, "bls-soii-injury-rates-2021-2025", T["teal"],
                      "46 NAICS \u00d7 5 yrs (43 leaf + 3 par.)", "1 RSE null (238320, 2022)"))

    # --- Tier 2 Row 1 (y=118, h=74): 3 cards (202 + 8 + 164 + 6 + 160 = 540) ---
    parts.append(card(118, 118, 202, 74, "state-wc-2026", T["navy"],
                      "Bureaus (T2), DCBS (T3), multiplier (T4)", "1 FK: state_code \u2192 oregon-dcbs"))
    parts.append(card(328, 118, 164, 74, "state-settlement-2026", T["navy"],
                      f"Exact 52/12; {ad['spendable_n']} spend. / {ad['gross_n']} gross", "2 FKs \u2192 state-wc-2026"))
    parts.append(card(498, 118, 160, 74, "state-bonds-2026", T["navy"],
                      "49 fixed-USD + DE 6%; 7 null", "2 FKs \u2192 state-wc-2026"))

    # --- Tier 2 Row 2 (y=200, h=72): 2 wide cards (266 + 8 + 266 = 540) ---
    parts.append(card(118, 200, 266, 72, "federal-and-intl-statutes-2026", T["navy"],
                      "14 U.S. federal (91 FR 45661, ERISA, SBA) & UK", "ISO 3166-1: US / GB \u00b7 no state FK"))
    parts.append(card(392, 200, 266, 72, "compliance-enforcement-2026", T["navy"],
                      "25 clocks & fines (13 state + 12 fed./UK, 12% IPT)", "Strict iso_3166_1 + nullable iso_3166_2"))

    # --- Tier 3 (y=294, h=68): Oregon DCBS + NEUTRAL SLATE boundary note (zero borrowed ochre!) ---
    parts.append(card(118, 294, 286, 68, "oregon-dcbs-wc-rate-ranking-2024", T["ochre"],
                      "51 jur. (ND $0.50 to HI $2.52; med. $1.09 / $100)"))
    parts.append(
        f'<rect x="412" y="294" width="246" height="68" rx="2.5" fill="{T["neutral_bg"]}" stroke="{T["border"]}" stroke-width="1.0" />'
        f'<text x="422" y="311" class="sans" font-size="10.0" font-weight="700" fill="{T["ink"]}">Epistemic boundary &amp; join keys</text>'
        f'<text x="422" y="328" class="sans" font-size="9.6" fill="{T["ink2"]}">All 6 state tables join on state_fips &amp; state_code.</text>'
        f'<text x="422" y="344" class="sans" font-size="9.6" fill="{T["ink2"]}">Use Tier 3 DCBS (not Tier 4) in causal models.</text>'
    )

    # --- Tier 4 (y=382, h=70): 2 cards (266 + 8 + 266 = 540) ---
    parts.append(card(118, 382, 266, 70, "class-codes-2026", T["vermilion"],
                      f"50 classes (med. ${sb['class_code_median_mid']:.2f}; $0.22\u2013$22.15)", "Public ranges \u00b7 zero copyrighted NCCI manuals"))
    parts.append(card(392, 382, 266, 70, "naics-class-code-bridge-2026", T["vermilion"],
                      "46 atomic 1NF pairs (32 NAICS \u2194 31 classes)", "1 FK \u2192 class-codes; validates SOII naics_code"))

    # =====================================================================
    # STRICT ARROW SEMANTICS:
    #   SOLID  = 6 arrow paths encoding all 9 declared Frictionless FKs
    #            (3 composite-pair paths lightly tagged "×2")
    #   DASHED = 1 programmatic NAICS membership check (validate_datasets.py)
    # =====================================================================
    # 1. panel-bls-qcew -> oregon-dcbs (1 FK, SOLID left rail x=96)
    parts.append(f'<path d="M 118 49 L 96 49 L 96 316 L 115 316" fill="none" stroke="{T["teal"]}" stroke-width="1.4" marker-end="url(#arr-teal)" />')
    # 2. state-wc -> oregon-dcbs (1 FK, SOLID left rail x=109)
    parts.append(f'<path d="M 118 155 L 109 155 L 109 340 L 115 340" fill="none" stroke="{T["ochre"]}" stroke-width="1.4" marker-end="url(#arr-ochre)" />')
    # 3. bls-saww -> state-wc (2 FKs, SOLID corridor y=96)
    parts.append(f'<path d="M 384 86 L 384 96 L 188 96 L 188 115" fill="none" stroke="{T["teal"]}" stroke-width="1.4" marker-end="url(#arr-teal)" />')
    parts.append(pill_label(292, 99.5, "\u00d72", anchor="middle", fill=T["teal"], font_size=8.8, bold=True, pad_x=2.0, pad_y=0.5))
    # 4. state-settlement -> state-wc (2 FKs, SOLID horizontal + crisp x2 tag above)
    parts.append(f'<line x1="328" y1="155" x2="322" y2="155" stroke="{T["navy"]}" stroke-width="1.45" marker-end="url(#arr-solid)" />')
    parts.append(pill_label(324, 146, "\u00d72", anchor="middle", fill=T["navy"], font_size=8.3, bold=True, pad_x=1.2, pad_y=0.4))
    # 5. state-bonds -> state-wc (2 FKs, SOLID corridor y=108)
    parts.append(f'<path d="M 578 118 L 578 108 L 254 108 L 254 115" fill="none" stroke="{T["navy"]}" stroke-width="1.4" marker-end="url(#arr-solid)" />')
    parts.append(pill_label(450, 111.5, "\u00d72", anchor="middle", fill=T["navy"], font_size=8.8, bold=True, pad_x=2.0, pad_y=0.5))
    # 6. naics-class-code-bridge -> class-codes (1 FK, SOLID horizontal)
    parts.append(f'<line x1="392" y1="417" x2="386" y2="417" stroke="{T["vermilion"]}" stroke-width="1.45" marker-end="url(#arr-vermilion)" />')
    # 7. naics-class-code-bridge -> bls-soii (Programmatic membership check ONLY, DASHED right rail x=668)
    parts.append(f'<path d="M 658 417 L 669 417 L 669 49 L 661 49" fill="none" stroke="{T["slate"]}" stroke-width="1.35" stroke-dasharray="4.2,2.8" marker-end="url(#arr-dashed)" />')

    # Clean bottom line-style legend (y=464..488)
    parts.append(f'<line x1="8" y1="464" x2="672" y2="464" stroke="{T["grid"]}" stroke-width="1.0" />')
    parts.append(f'<line x1="12" y1="480" x2="38" y2="480" stroke="{T["navy"]}" stroke-width="1.5" marker-end="url(#arr-solid)" />')
    parts.append(f'<text x="45" y="483.5" class="sans" font-size="9.7" fill="{T["ink"]}">Solid arrows: 6 paths covering 9 declared FKs (\u00d72 = 2-key pair)</text>')
    parts.append(f'<line x1="382" y1="480" x2="408" y2="480" stroke="{T["slate"]}" stroke-width="1.35" stroke-dasharray="4.2,2.8" marker-end="url(#arr-dashed)" />')
    parts.append(f'<text x="415" y="483.5" class="sans" font-size="9.7" fill="{T["ink2"]}">Dashed arrow: programmatic naics_code check</text>')

    return svg_shell(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# Figure 2: Tier 4–Tier 3 Concordance & 2026 Q2 Benefit Adequacy (680 x 396)
# ---------------------------------------------------------------------------

def build_fig2_validation(metrics: Dict[str, Any], repo_root: Path) -> str:
    w, h = 680, 396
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
    kw = ad["kruskal_wallis_adequacy_by_bureau"]

    # ---------------- PANEL a: Concordance scatter (n = 50) ----------------
    pa = {"x0": 54.0, "x1": 318.0, "y0": 38.0, "y1": 314.0, "xmin": 0.45, "xmax": 1.65, "ymin": 0.35, "ymax": 2.75}
    sx = lambda v: pa["x0"] + (v - pa["xmin"]) / (pa["xmax"] - pa["xmin"]) * (pa["x1"] - pa["x0"])
    sy = lambda v: pa["y1"] - (v - pa["ymin"]) / (pa["ymax"] - pa["ymin"]) * (pa["y1"] - pa["y0"])
    extra_defs = f'<clipPath id="clip-pa"><rect x="{pa["x0"]}" y="{pa["y0"]}" width="{pa["x1"]-pa["x0"]}" height="{pa["y1"]-pa["y0"]}" /></clipPath>'

    parts: List[str] = []
    parts.append('<text x="6" y="20" class="plabel">a</text>')
    parts.append('<text x="21" y="20" class="psub">Tier 4 rate multiplier vs. Tier 3 Oregon DCBS (<tspan class="it">n</tspan> = 50)</text>')

    for yt in [0.5, 1.0, 1.5, 2.0, 2.5]:
        gy = sy(yt)
        parts.append(f'<line x1="{pa["x0"]}" y1="{gy:.1f}" x2="{pa["x1"]}" y2="{gy:.1f}" stroke="{T["grid"]}" stroke-width="0.75" />')
        parts.append(f'<line x1="{pa["x0"]-4.2}" y1="{gy:.1f}" x2="{pa["x0"]}" y2="{gy:.1f}" stroke="{T["axis"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{pa["x0"]-7.5}" y="{gy+3.6:.1f}" text-anchor="end" class="tick">${yt:.2f}</text>')
    for xt in [0.6, 0.8, 1.0, 1.2, 1.4, 1.6]:
        gx = sx(xt)
        parts.append(f'<line x1="{gx:.1f}" y1="{pa["y1"]}" x2="{gx:.1f}" y2="{pa["y1"]+4.2}" stroke="{T["axis"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{gx:.1f}" y="{pa["y1"]+16.5}" text-anchor="middle" class="tick">{xt:.1f}\u00d7</text>')

    # Clipped 95% HC3 pointwise Student-t CI ribbon + OLS fit line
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
        f'stroke="{T["navy"]}" stroke-width="1.7" />'
    )
    parts.append("</g>")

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
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6" fill="{col}" fill-opacity="0.86" stroke="#FFFFFF" stroke-width="0.75" />')
        elif shp == "triangle":
            parts.append(f'<polygon points="{cx:.1f},{cy-4.3:.1f} {cx-4.0:.1f},{cy+3.3:.1f} {cx+4.0:.1f},{cy+3.3:.1f}" fill="{col}" fill-opacity="0.90" stroke="#FFFFFF" stroke-width="0.75" />')
        else:
            parts.append(f'<rect x="{cx-3.5:.1f}" y="{cy-3.5:.1f}" width="7.0" height="7.0" fill="{col}" fill-opacity="0.92" stroke="#FFFFFF" stroke-width="0.75" />')

    # Crisp non-overlapping state callouts incl. key residual states AK & WY + disambiguated TX with short tick!
    wc_by_st = {r["state_code"]: r for r in wc_rows}
    callouts_a = {
        "HI": (-7.5, 3.6, "end", False),
        "NJ": (6.5, -4.5, "start", False),
        "NY": (-7.5, 3.6, "end", False),
        "CA": (6.5, 3.8, "start", False),
        "CT": (6.5, -5.5, "start", False),
        "WY": (-7.5, -3.5, "end", False),
        "WA": (0.0, -9.5, "middle", False),
        "AK": (7.5, 3.6, "start", False),
        "TX": (-10.0, -14.0, "end", True),
        "OH": (6.5, 10.5, "start", False),
        "ND": (7.5, 3.8, "start", False),
        "AR": (0.0, 13.5, "middle", False),
    }
    for sc, (dx, dy, anc, draw_tick) in callouts_a.items():
        r = wc_by_st[sc]
        cx, cy = sx(float(r["rate_multiplier"])), sy(float(r["oregon_dcbs_2024_index_usd"]))
        if draw_tick:
            parts.append(f'<line x1="{cx-2.5:.1f}" y1="{cy-3.2:.1f}" x2="{cx+dx-2:.1f}" y2="{cy+dy+2:.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
        parts.append(pill_label(cx + dx, cy + dy, sc, anchor=anc, fill=T["ink"], font_size=9.7, bold=True, pad_x=1.5, pad_y=0.7))

    parts.append(f'<line x1="{pa["x0"]}" y1="{pa["y0"]}" x2="{pa["x0"]}" y2="{pa["y1"]}" stroke="{T["axis"]}" stroke-width="1.2" />')
    parts.append(f'<line x1="{pa["x0"]}" y1="{pa["y1"]}" x2="{pa["x1"]}" y2="{pa["y1"]}" stroke="{T["axis"]}" stroke-width="1.2" />')
    parts.append(f'<text x="{(pa["x0"]+pa["x1"])/2:.1f}" y="{pa["y1"]+34}" text-anchor="middle" class="axlbl">Tier 4 rate multiplier (1.00 = baseline)</text>')
    parts.append(f'<text x="15" y="{(pa["y0"]+pa["y1"])/2:.1f}" text-anchor="middle" transform="rotate(-90 15 {(pa["y0"]+pa["y1"])/2:.1f})" class="axlbl">Tier 3 Oregon DCBS index ($ per $100)</text>')

    # Uniform regular italic statistical notation (Nature/AER standard: no bold/regular italic mix!)
    p_html_a = fmt_sci_tspans(ols["p_hc3_slope"], 2)
    parts.append(
        f'<text x="63" y="53" class="sans" font-size="10.0" fill="{T["ink"]}">'
        f'<tspan class="it">r</tspan> = {ols["r"]:.3f} (<tspan class="it">R</tspan><tspan dy="-3.3" font-size="76%">2</tspan><tspan dy="3.3"> = {ols["r2"]:.3f}), </tspan>'
        f'<tspan class="it">\u03c1</tspan> = {rho:.3f}</text>'
    )
    parts.append(
        f'<text x="63" y="68" class="sans" font-size="9.9" fill="{T["ink2"]}">'
        f'<tspan class="it">\u03b2</tspan> = {ols["slope"]:.2f} (<tspan class="it">SE</tspan><tspan dy="2.3" font-size="74%">HC3</tspan><tspan dy="-2.3"> = {ols["se_hc3_slope"]:.2f})</tspan></text>'
    )
    parts.append(
        f'<text x="63" y="83" class="sans" font-size="9.9" fill="{T["ink2"]}">'
        f'<tspan class="it">t</tspan><tspan dy="2.3" font-size="74%">HC3</tspan><tspan dy="-2.3"> = {ols["t_hc3_slope"]:.2f}, </tspan>'
        f'<tspan class="it">p</tspan> = {p_html_a}</text>'
    )

    # Compact legend (bottom-right inside Panel a)
    parts.append(f'<circle cx="212" cy="272" r="3.4" fill="{T["teal"]}" />')
    parts.append(f'<text x="220" y="275.5" class="sans" font-size="9.7" fill="{T["ink2"]}">NCCI (<tspan class="it">n</tspan> = 35)</text>')
    parts.append(f'<polygon points="212,284 208.2,291 215.8,291" fill="{T["vermilion"]}" />')
    parts.append(f'<text x="220" y="291" class="sans" font-size="9.7" fill="{T["ink2"]}">Independent (<tspan class="it">n</tspan> = 11)</text>')
    parts.append(f'<rect x="208.6" y="299.5" width="6.8" height="6.8" fill="{T["ochre"]}" />')
    parts.append(f'<text x="220" y="306.5" class="sans" font-size="9.7" fill="{T["ink2"]}">Monopolistic (<tspan class="it">n</tspan> = 4)</text>')

    # ---------------- PANEL b: 2026 Q2 Adequacy (n = 50) ----------------
    pb = {"x0": 436.0, "x1": 668.0, "y0": 58.0, "y_mid1": 208.0, "y_mid2": 238.0, "y1": 314.0, "xmin": 45.0, "xmax": 215.0}
    bx = lambda v: pb["x0"] + (v - pb["xmin"]) / (pb["xmax"] - pb["xmin"]) * (pb["x1"] - pb["x0"])

    parts.append('<text x="342" y="20" class="plabel">b</text>')
    parts.append('<text x="357" y="20" class="psub">2026 Q2 TTD cap-to-SAWW ratio by regime &amp; wage base</text>')

    # Symmetric top-panel omnibus test header (prevents visual over-interpretation of n=4 group!)
    parts.append(
        f'<text x="348" y="45" class="sans" font-size="9.9" font-weight="600" fill="{T["ink"]}">'
        f'Actuarial regime \u00b7 Kruskal\u2013Wallis <tspan class="it">H</tspan> = {kw["H"]:.2f} '
        f'(<tspan class="it">p</tspan> = {kw["p_value"]:.3f}, n.s.)</text>'
    )

    x100 = bx(100.0)
    for xt in [50, 100, 150, 200]:
        gx = bx(xt)
        is100 = xt == 100
        dash_attr = 'stroke-dasharray="4,3"' if is100 else ""
        stroke_c = T["navy"] if is100 else T["grid"]
        sw = 1.2 if is100 else 0.75
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y0"]}" x2="{gx:.1f}" y2="{pb["y_mid1"]}" stroke="{stroke_c}" stroke-width="{sw}" {dash_attr} />')
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y_mid2"]}" x2="{gx:.1f}" y2="{pb["y1"]}" stroke="{stroke_c}" stroke-width="{sw}" {dash_attr} />')
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y1"]}" x2="{gx:.1f}" y2="{pb["y1"]+4.2}" stroke="{T["axis"]}" stroke-width="1.1" />')
        fw = f' font-weight="700" fill="{T["navy"]}"' if is100 else ""
        parts.append(f'<text x="{gx:.1f}" y="{pb["y1"]+16.5}" text-anchor="middle" class="tick"{fw}>{xt}%</text>')
    for xt in [75, 125, 175]:
        gx = bx(xt)
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y1"]}" x2="{gx:.1f}" y2="{pb["y1"]+2.8}" stroke="{T["axis"]}" stroke-width="0.9" />')
    # Place 100% SAWW cleanly to the LEFT of x100 so Mean 111.6% sits cleanly RIGHT of x100 (ZERO line crossing!)
    parts.append(pill_label(x100 - 5.5, pb["y0"] + 11.5, "100% (R3.8)", anchor="end", fill=T["navy"], font_size=9.2, bold=True, pad_x=1.6, pad_y=0.6))

    # Lower subheader symmetrically mirroring top Kruskal-Wallis header
    parts.append(f'<line x1="348" y1="214" x2="668" y2="214" stroke="{T["grid"]}" stroke-width="1.0" />')
    parts.append(
        f'<text x="348" y="229" class="sans" font-size="9.9" font-weight="600" fill="{T["ink"]}">'
        f'Wage base \u00b7 Mann\u2013Whitney <tspan class="it">U</tspan> = {mw["U1"]:.1f} '
        f'(exact <tspan class="it">p</tspan> = {mw["p_exact_permutation"]:.4f}, n.s.)</text>'
    )

    gross_states = [r["state_code"] for r in wc_rows if settle_by_st[r["state_code"]]["wage_base_type"] == "gross_aww"]
    lanes_b = [
        ("Monopolistic", "(n = 4)", ad["bureau_stats"]["Monopolistic State Fund"]["states"], T["ochre"], 88.0, "right_of_100"),
        ("NCCI states", "(n = 35)", ad["bureau_stats"]["NCCI"]["states"], T["teal"], 136.0, "right_of_100"),
        ("Independent", "(n = 11)", ad["bureau_stats"]["Independent Bureau"]["states"], T["vermilion"], 182.0, "left_of_100"),
        ("Spendable / net", f"(n = {ad['spendable_n']})", ad["spendable_states"], T["navy"], 258.0, "spend_right"),
        ("Gross AWW", f"(n = {ad['gross_n']})", gross_states, T["slate"], 296.0, "left_of_100"),
    ]

    for lbl1, lbl2, states_list, col, cy, mu_mode in lanes_b:
        vals = sorted((float(saww_by_st[s]["ttd_cap_to_bls_saww_pct"]), s) for s in states_list)
        raw_v = [v for v, _ in vals]
        mu = sum(raw_v) / len(raw_v)
        # R/Matplotlib/Tukey inclusive quartiles (Q3=122.0% for Spendable n=5)
        q1, med, q3 = statistics.quantiles(raw_v, n=4, method="inclusive")

        parts.append(f'<text x="{pb["x0"]-8}" y="{cy-2:.1f}" text-anchor="end" class="sans" font-size="10.0" font-weight="600" fill="{col}">{esc(lbl1)}</text>')
        parts.append(f'<text x="{pb["x0"]-8}" y="{cy+10:.1f}" text-anchor="end" class="sans" font-size="9.3" fill="{T["muted"]}">{esc(lbl2)}</text>')

        parts.append(f'<line x1="{bx(min(raw_v)):.1f}" y1="{cy:.1f}" x2="{bx(max(raw_v)):.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="1.15" stroke-opacity="0.45" />')
        parts.append(f'<rect x="{bx(q1):.1f}" y="{cy-6.0:.1f}" width="{max(4.0, bx(q3)-bx(q1)):.1f}" height="12.0" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-width="1.05" />')
        parts.append(f'<line x1="{bx(med):.1f}" y1="{cy-7.2:.1f}" x2="{bx(med):.1f}" y2="{cy+7.2:.1f}" stroke="{col}" stroke-width="2.3" />')

        for j, (v, sc) in enumerate(vals):
            jy = cy + ((j % 5) - 2) * 2.5 if len(vals) > 8 else cy + ((j % 3) - 1) * 3.1
            is_monthly = settle_by_st[sc]["is_monthly_converted"] == "true"
            parts.append(
                f'<circle cx="{bx(v):.1f}" cy="{jy:.1f}" r="{3.1 if is_monthly else 2.3}" '
                f'fill="{col}" fill-opacity="0.82" stroke="{T["axis"] if is_monthly else "#FFFFFF"}" stroke-width="{1.35 if is_monthly else 0.6}" />'
            )

        # Open white-centered mean diamond with subtle white outer halo so Spendable 125.6% separates cleanly from Q3 122.0%
        mx = bx(mu)
        d_pts = f"{mx:.1f},{cy-5.3:.1f} {mx+4.5:.1f},{cy:.1f} {mx:.1f},{cy+5.3:.1f} {mx-4.5:.1f},{cy:.1f}"
        parts.append(f'<polygon points="{d_pts}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="3.0" />')
        parts.append(f'<polygon points="{d_pts}" fill="#FFFFFF" stroke="{col}" stroke-width="1.65" />')

        # Strictly clear of the 100% dashed line!
        mu_txt = f"Mean {mu:.1f}%"
        if mu_mode == "right_of_100":
            parts.append(pill_label(x100 + 6.0, cy - 12.8, mu_txt, anchor="start", fill=col, font_size=9.5, bold=True))
        elif mu_mode == "left_of_100":
            parts.append(pill_label(x100 - 6.0, cy - 12.8, mu_txt, anchor="end", fill=col, font_size=9.5, bold=True))
        else:  # spend_right (125.6%, anchored strictly right of x100)
            parts.append(pill_label(x100 + 16.0, cy - 12.8, mu_txt, anchor="start", fill=col, font_size=9.5, bold=True))

    b_notes = [
        ("WA", 88.0, 5, 15.5, "start"),
        ("IA", 136.0, -2, -12.5, "end"),
        ("GA", 136.0, -3, 16.0, "start"),
        ("NY", 182.0, -20, 16.0, "start"),
        ("CA", 182.0, 6, 16.0, "start"),
        ("IA", 258.0, -2, -12.5, "end"),
    ]
    for sc, cy, dx, dy, anc in b_notes:
        v = float(saww_by_st[sc]["ttd_cap_to_bls_saww_pct"])
        parts.append(pill_label(bx(v) + dx, cy + dy, f"{sc} {v:.1f}%", anchor=anc, fill=T["ink"], font_size=9.4, bold=True, pad_x=1.6, pad_y=0.7))

    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y0"]}" x2="{pb["x0"]}" y2="{pb["y_mid1"]}" stroke="{T["axis"]}" stroke-width="1.2" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y_mid2"]}" x2="{pb["x0"]}" y2="{pb["y1"]}" stroke="{T["axis"]}" stroke-width="1.2" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y1"]}" x2="{pb["x1"]}" y2="{pb["y1"]}" stroke="{T["axis"]}" stroke-width="1.2" />')
    parts.append(f'<text x="{(pb["x0"]+pb["x1"])/2:.1f}" y="{pb["y1"]+34}" text-anchor="middle" class="axlbl">Statutory TTD cap (% of 2026 Q2 SAWW)</text>')

    # Orthogonal symbol legend across bottom (NEUTRAL white/ice fill + dark ring for Monthly-converted!)
    ly = 378.0
    parts.append(f'<rect x="346" y="{ly-6.5:.1f}" width="14" height="8.5" fill="{T["slate"]}" fill-opacity="0.22" stroke="{T["slate"]}" stroke-width="1.0" />')
    parts.append(f'<text x="364" y="{ly+1:.1f}" class="sans" font-size="9.5" fill="{T["ink2"]}">IQR</text>')
    parts.append(f'<line x1="392" y1="{ly-7.5:.1f}" x2="392" y2="{ly+2.5:.1f}" stroke="{T["navy"]}" stroke-width="2.3" />')
    parts.append(f'<text x="398" y="{ly+1:.1f}" class="sans" font-size="9.5" fill="{T["ink2"]}">Median</text>')
    parts.append(f'<polygon points="444,{ly-7.0:.1f} 448.5,{ly-2.5:.1f} 444,{ly+2.0:.1f} 439.5,{ly-2.5:.1f}" fill="#FFFFFF" stroke="{T["navy"]}" stroke-width="1.6" />')
    parts.append(f'<text x="453" y="{ly+1:.1f}" class="sans" font-size="9.5" fill="{T["ink2"]}">Mean</text>')
    parts.append(f'<circle cx="493" cy="{ly-2.5:.1f}" r="3.3" fill="{T["neutral_bg"]}" stroke="{T["axis"]}" stroke-width="1.6" />')
    parts.append(f'<text x="501" y="{ly+1:.1f}" class="sans" font-size="9.5" fill="{T["ink2"]}">Monthly-converted (AZ, NV, WA, WY)</text>')

    return svg_shell(w, h, "\n".join(parts), extra_defs=extra_defs)


# ---------------------------------------------------------------------------
# Figure 3: CIPSEA Suppression Matrix & 46-NAICS SOII Profile (680 x 418 px)
# ---------------------------------------------------------------------------

def build_fig3_quality(metrics: Dict[str, Any], repo_root: Path) -> str:
    w, h = 680, 418
    qc = metrics["qcew_panel"]
    so = metrics["soii_and_bridge"]
    with (repo_root / "data/bls-soii-injury-rates-2021-2025.csv").open(encoding="utf-8") as f:
        soii_rows = list(csv.DictReader(f))

    periods = ["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026 Q1", "2026 Q2"]
    sup_by_p = qc["cipsea_by_period"]
    affected_states = sorted({st for sts in sup_by_p.values() for st in sts})
    affected_states.sort(key=lambda s: (-sum(1 for p in periods if s in sup_by_p[p]), s))

    parts: List[str] = []

    # ---------------- PANEL a: CIPSEA Suppression Matrix ----------------
    parts.append('<text x="6" y="20" class="plabel">a</text>')
    parts.append('<text x="21" y="20" class="psub">BLS QCEW CIPSEA suppression (NAICS 23; 40 nulls)</text>')

    gx0 = 36.0
    gy0 = 58.0
    cell_w = 27.6
    cell_h = 12.6

    short_p = ["'19", "'20", "'21", "'22", "'23", "'24", "'25", "'26Q1", "'26Q2"]
    for ci, (p, plbl) in enumerate(zip(periods, short_p)):
        cx = gx0 + ci * cell_w + cell_w / 2.0
        n_sup = len(sup_by_p[p])
        parts.append(f'<text x="{cx:.1f}" y="{gy0 - 16}" text-anchor="middle" class="sans" font-size="9.4" font-weight="600" fill="{T["ink"]}">{plbl}</text>')
        parts.append(
            f'<text x="{cx:.1f}" y="{gy0 - 4.5}" text-anchor="middle" class="sans" font-size="9.1" font-weight="600" '
            f'fill="{T["vermilion"] if n_sup > 0 else T["muted"]}">{n_sup}/51</text>'
        )

    for ri, sc in enumerate(affected_states):
        ry = gy0 + ri * cell_h
        cnt = sum(1 for p in periods if sc in sup_by_p[p])
        parts.append(f'<text x="{gx0 - 5}" y="{ry + 9.6:.1f}" text-anchor="end" class="sans" font-size="9.4" font-weight="600" fill="{T["ink"]}">{sc}</text>')
        for ci, p in enumerate(periods):
            rx = gx0 + ci * cell_w
            if sc in sup_by_p[p]:
                parts.append(f'<rect x="{rx+1.2:.1f}" y="{ry+1.1:.1f}" width="{cell_w-2.4:.1f}" height="{cell_h-2.2:.1f}" rx="1" fill="url(#hatch-vermilion)" stroke="{T["vermilion"]}" stroke-width="0.9" />')
            else:
                parts.append(f'<rect x="{rx+1.2:.1f}" y="{ry+1.1:.1f}" width="{cell_w-2.4:.1f}" height="{cell_h-2.2:.1f}" rx="1" fill="#F1F5F9" stroke="#E2E8F0" stroke-width="0.6" />')
        parts.append(f'<text x="{gx0 + len(periods)*cell_w + 4.5:.1f}" y="{ry + 9.6:.1f}" class="sans" font-size="9.2" fill="{T["muted"]}">{cnt}/9</text>')

    always_n = 51 - len(affected_states)
    sum_y = gy0 + len(affected_states) * cell_h + 7
    parts.append(f'<rect x="{gx0:.1f}" y="{sum_y:.1f}" width="{len(periods)*cell_w:.1f}" height="20" rx="2" fill="{T["teal_soft"]}" stroke="{T["teal"]}" stroke-width="0.8" />')
    parts.append(f'<text x="{gx0 - 5}" y="{sum_y + 13.5:.1f}" text-anchor="end" class="sans" font-size="9.3" font-weight="700" fill="{T["teal"]}">+{always_n}</text>')
    parts.append(f'<text x="{gx0 + len(periods)*cell_w/2:.1f}" y="{sum_y + 13.5:.1f}" text-anchor="middle" class="sans" font-size="9.6" font-weight="600" fill="{T["teal"]}">{always_n} remaining jurisdictions: 100% disclosed</text>')

    leg_y = sum_y + 34
    parts.append(f'<rect x="8" y="{leg_y:.1f}" width="13" height="10" rx="1" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="0.8" />')
    parts.append(f'<text x="25" y="{leg_y + 8.5:.1f}" class="sans" font-size="9.5" fill="{T["ink2"]}">Disclosed (419)</text>')
    parts.append(f'<rect x="108" y="{leg_y:.1f}" width="13" height="10" rx="1" fill="url(#hatch-vermilion)" stroke="{T["vermilion"]}" stroke-width="0.9" />')
    parts.append(f'<text x="125" y="{leg_y + 8.5:.1f}" class="sans" font-size="9.5" font-weight="600" fill="{T["vermilion"]}">CIPSEA \u2192 null (40; never $0)</text>')

    # ---------------- PANEL b: 2025 BLS SOII Frequency–Severity (Dual Color + Shape!) ----------------
    # ymin=12 leaves >=16px clear white breathing room below 6221 Hospitals (38.8%) above the stat box!
    pb = {"x0": 376.0, "x1": 668.0, "y0": 38.0, "y1": 324.0, "xmin": 0.0, "xmax": 9.2, "ymin": 12.0, "ymax": 98.0}
    sx = lambda v: pb["x0"] + (v - pb["xmin"]) / (pb["xmax"] - pb["xmin"]) * (pb["x1"] - pb["x0"])
    sy = lambda v: pb["y1"] - (v - pb["ymin"]) / (pb["ymax"] - pb["ymin"]) * (pb["y1"] - pb["y0"])
    extra_defs = f'<clipPath id="clip-pb"><rect x="{pb["x0"]}" y="{pb["y0"]}" width="{pb["x1"]-pb["x0"]}" height="{pb["y1"]-pb["y0"]}" /></clipPath>'

    parts.append('<text x="328" y="20" class="plabel">b</text>')
    parts.append('<text x="343" y="20" class="psub">2025 BLS SOII frequency vs. severity (43 leaf + 3 parent)</text>')

    for yt in [30, 50, 70, 90]:
        gy = sy(yt)
        parts.append(f'<line x1="{pb["x0"]}" y1="{gy:.1f}" x2="{pb["x1"]}" y2="{gy:.1f}" stroke="{T["grid"]}" stroke-width="0.75" />')
        parts.append(f'<line x1="{pb["x0"]-4.2}" y1="{gy:.1f}" x2="{pb["x0"]}" y2="{gy:.1f}" stroke="{T["axis"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{pb["x0"]-7.5}" y="{gy+3.6:.1f}" text-anchor="end" class="tick">{yt}%</text>')
    for xt in [0, 2, 4, 6, 8]:
        gx = sx(xt)
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y1"]}" x2="{gx:.1f}" y2="{pb["y1"]+4.2}" stroke="{T["axis"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{gx:.1f}" y="{pb["y1"]+16.5}" text-anchor="middle" class="tick">{xt}.0</text>')

    # Clipped 95% HC3 CI ribbon + Full-sample OLS (solid) + De-leveraged OLS excl. 492 & 481 (dashed)
    fs_ols = so["freq_severity_2025_ols"]
    fs_no2 = so["freq_severity_robustness"]["excl_492_481"]["ols"]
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
        f'<line x1="{sx(0.4):.1f}" y1="{sy(fs_no2["intercept"]+fs_no2["slope"]*0.4):.1f}" '
        f'x2="{sx(8.5):.1f}" y2="{sy(fs_no2["intercept"]+fs_no2["slope"]*8.5):.1f}" '
        f'stroke="{T["slate"]}" stroke-width="1.5" stroke-dasharray="4.8,3.2" />'
    )
    parts.append(
        f'<line x1="{sx(0.4):.1f}" y1="{sy(fs_ols["intercept"]+fs_ols["slope"]*0.4):.1f}" '
        f'x2="{sx(8.5):.1f}" y2="{sy(fs_ols["intercept"]+fs_ols["slope"]*8.5):.1f}" '
        f'stroke="{T["navy"]}" stroke-width="1.75" />'
    )
    parts.append("</g>")

    def sector_encoding(naics: str) -> Tuple[str, str]:
        if naics.startswith(("48", "49")):
            return T["vermilion"], "circle"
        if naics.startswith("62"):
            return T["ochre"], "triangle"
        if naics.startswith("23"):
            return T["navy"], "diamond"
        return T["teal"], "square"

    rows_2025 = [r for r in soii_rows if r["year"] == "2025"]
    row_by_naics = {r["naics_code"]: r for r in rows_2025}
    for r in rows_2025:
        trc = float(r["trc_rate_per_100_fte"])
        dart_pct = (float(r["dart_rate_per_100_fte"]) / trc) * 100.0
        cx, cy = sx(trc), sy(dart_pct)
        if r["is_leaf_industry"] == "true":
            col, shp = sector_encoding(r["naics_code"])
            if shp == "circle":
                parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.7" fill="{col}" fill-opacity="0.88" stroke="#FFFFFF" stroke-width="0.75" />')
            elif shp == "triangle":
                parts.append(f'<polygon points="{cx:.1f},{cy-4.3:.1f} {cx-4.0:.1f},{cy+3.3:.1f} {cx+4.0:.1f},{cy+3.3:.1f}" fill="{col}" fill-opacity="0.90" stroke="#FFFFFF" stroke-width="0.75" />')
            elif shp == "diamond":
                parts.append(f'<polygon points="{cx:.1f},{cy-4.3:.1f} {cx+4.0:.1f},{cy:.1f} {cx:.1f},{cy+4.3:.1f} {cx-4.0:.1f},{cy:.1f}" fill="{col}" fill-opacity="0.86" stroke="#FFFFFF" stroke-width="0.75" />')
            else:
                parts.append(f'<rect x="{cx-3.2:.1f}" y="{cy-3.2:.1f}" width="6.4" height="6.4" fill="{col}" fill-opacity="0.86" stroke="#FFFFFF" stroke-width="0.75" />')
        else:
            parts.append(f'<rect x="{cx-3.7:.1f}" y="{cy-3.7:.1f}" width="7.4" height="7.4" fill="#FFFFFF" stroke="{T["slate"]}" stroke-width="1.6" />')

    # ZERO-CROSSING CALLOUTS:
    # 1. Top logistics trio (strictly ABOVE OLS lines & CI band)
    for code, nm, tx, ty, anc in [
        ("493", "493 Warehousing", 3.90, 94.8, "end"),
        ("481", "481 Air Transp.", 5.95, 94.8, "middle"),
        ("492", "492 Couriers", 9.15, 94.8, "end"),
    ]:
        r = row_by_naics[code]
        trc = float(r["trc_rate_per_100_fte"])
        dpct = (float(r["dart_rate_per_100_fte"]) / trc) * 100.0
        px, py = sx(trc), sy(dpct)
        lx, ly = sx(tx), sy(ty)
        ex = lx if anc == "middle" else (lx - 12 if anc == "end" else lx + 12)
        parts.append(f'<line x1="{px:.1f}" y1="{py-4.3:.1f}" x2="{ex:.1f}" y2="{ly+14.5:.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
        parts.append(pill_label_2line(lx, ly, nm, f"({trc:.1f}, {dpct:.1f}%)", anchor=anc, fill=T["ink"], font_size=9.4))

    # 2. Healthcare & Parent aggregate (000000 All Private sits BELOW both OLS lines -> ZERO line crossings!)
    r6231 = row_by_naics["6231"]
    parts.append(pill_label(sx(5.30), sy(64.0) + 3.2, f"6231 Nursing ({float(r6231['trc_rate_per_100_fte']):.1f})", anchor="start", fill=T["ink"], font_size=9.4, bold=True))

    r6221 = row_by_naics["6221"]
    t6221 = float(r6221["trc_rate_per_100_fte"])
    d6221 = (float(r6221["dart_rate_per_100_fte"]) / t6221) * 100.0
    parts.append(f'<line x1="{sx(t6221)+4.5:.1f}" y1="{sy(d6221)-2.5:.1f}" x2="{sx(5.35):.1f}" y2="{sy(44.5):.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
    parts.append(pill_label(sx(5.38), sy(44.5) + 2.8, f"6221 Hospitals ({t6221:.1f}, {d6221:.1f}%)", anchor="start", fill=T["ink"], font_size=9.4, bold=True))

    r000 = row_by_naics["000000"]
    t000 = float(r000["trc_rate_per_100_fte"])
    d000 = (float(r000["dart_rate_per_100_fte"]) / t000) * 100.0
    parts.append(f'<line x1="{sx(t000)+4.4:.1f}" y1="{sy(d000)+0.8:.1f}" x2="{sx(3.48):.1f}" y2="{sy(55.5):.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
    parts.append(pill_label(sx(3.52), sy(55.5) + 3.0, "000000 All Private [Parent]", anchor="start", fill=T["ink2"], font_size=9.3, bold=True))

    # 3. Left low-TRC callouts (strictly below OLS lines, zero crossings, zero stat-box overlap)
    r522 = row_by_naics["522"]
    t522 = float(r522["trc_rate_per_100_fte"])
    d522 = (float(r522["dart_rate_per_100_fte"]) / t522) * 100.0
    parts.append(f'<line x1="{sx(t522):.1f}" y1="{sy(d522)+4.2:.1f}" x2="{sx(0.40):.1f}" y2="{sy(19.5)-9:.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
    parts.append(pill_label(sx(0.14), sy(19.5), f"522 Finance ({t522:.1f})", anchor="start", fill=T["ink"], font_size=9.3, bold=True))

    r2362 = row_by_naics["2362"]
    t2362 = float(r2362["trc_rate_per_100_fte"])
    d2362 = (float(r2362["dart_rate_per_100_fte"]) / t2362) * 100.0
    parts.append(f'<line x1="{sx(t2362):.1f}" y1="{sy(d2362)+4.5:.1f}" x2="{sx(1.10):.1f}" y2="{sy(35.0)-9:.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
    parts.append(pill_label(sx(0.66), sy(35.0), f"2362 Nonres. ({t2362:.1f})", anchor="start", fill=T["ink"], font_size=9.3, bold=True))

    # Stat box: top at y=252 (>=17px below 6221 Hospitals at y=234.8!) with generous 11px right inner margin!
    fe = so["panel_fe_trc"]
    p_fe_html = fmt_sci_tspans(fe["p_cluster"], 2)
    parts.append(f'<rect x="466" y="252" width="199" height="67" rx="2" fill="#FFFFFF" fill-opacity="0.96" stroke="{T["border"]}" stroke-width="0.85" />')
    parts.append(
        f'<text x="473" y="266" class="sans" font-size="9.3" fill="{T["navy"]}">'
        f'<tspan font-weight="600">All 43:</tspan> <tspan class="it">r</tspan> = {fs_ols["r"]:.3f} '
        f'(<tspan class="it">p</tspan><tspan dy="2.1" font-size="74%">HC3</tspan><tspan dy="-2.1"> = {fs_ols["p_hc3_slope"]:.4f})</tspan></text>'
    )
    parts.append(
        f'<text x="473" y="280" class="sans" font-size="9.1" fill="{T["muted"]}">'
        f'Excl. 492 &amp; 481: <tspan class="it">r</tspan> = {fs_no2["r"]:.3f} '
        f'(<tspan class="it">p</tspan><tspan dy="2.1" font-size="74%">HC3</tspan><tspan dy="-2.1"> = {fs_no2["p_hc3_slope"]:.3f}, n.s.)</tspan></text>'
    )
    parts.append(
        f'<text x="473" y="295" class="sans" font-size="9.2" fill="{T["teal"]}">'
        f'<tspan font-weight="600">2021\u201325 FE:</tspan> <tspan class="it">\u03b2</tspan> = {fmt_minus(fe["beta_per_year"], ".3f")}/yr '
        f'(<tspan class="it">p</tspan> = {p_fe_html})</text>'
    )
    parts.append(
        f'<text x="473" y="310" class="sans" font-size="8.9" fill="{T["vermilion"]}">'
        f'Suppressed: 1/230 (238320, 2022 DAFW)</text>'
    )

    # Open axes on Panel b
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y0"]}" x2="{pb["x0"]}" y2="{pb["y1"]}" stroke="{T["axis"]}" stroke-width="1.2" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y1"]}" x2="{pb["x1"]}" y2="{pb["y1"]}" stroke="{T["axis"]}" stroke-width="1.2" />')
    parts.append(f'<text x="{(pb["x0"]+pb["x1"])/2:.1f}" y="{pb["y1"]+34}" text-anchor="middle" class="axlbl">2025 total recordable rate (TRC per 100 FTE)</text>')
    parts.append(f'<text x="336" y="{(pb["y0"]+pb["y1"])/2:.1f}" text-anchor="middle" transform="rotate(-90 336 {(pb["y0"]+pb["y1"])/2:.1f})" class="axlbl">Severe injury share (DART / TRC, %)</text>')

    # Dual-encoded shape + color bottom legend for Panel b (colorblind & B/W accessible!)
    ly1 = 385.0
    parts.append(f'<circle cx="336" cy="{ly1-3:.1f}" r="3.4" fill="{T["vermilion"]}" />')
    parts.append(f'<text x="343" y="{ly1:.1f}" class="sans" font-size="9.3" fill="{T["ink2"]}">Transport (48\u201349)</text>')

    parts.append(f'<polygon points="432,{ly1-6.5:.1f} 428.3,{ly1+0.5:.1f} 435.7,{ly1+0.5:.1f}" fill="{T["ochre"]}" />')
    parts.append(f'<text x="439" y="{ly1:.1f}" class="sans" font-size="9.3" fill="{T["ink2"]}">Healthcare (62)</text>')

    parts.append(f'<polygon points="520,{ly1-6.8:.1f} 523.6,{ly1-3:.1f} 520,{ly1+0.8:.1f} 516.4,{ly1-3:.1f}" fill="{T["navy"]}" />')
    parts.append(f'<text x="527" y="{ly1:.1f}" class="sans" font-size="9.3" fill="{T["ink2"]}">Construction (23)</text>')

    parts.append(f'<rect x="612" y="{ly1-6.0:.1f}" width="6.2" height="6.2" fill="{T["teal"]}" />')
    parts.append(f'<text x="622" y="{ly1:.1f}" class="sans" font-size="9.3" fill="{T["ink2"]}">Other leaf</text>')

    ly2 = 403.0
    parts.append(f'<rect x="332.5" y="{ly2-6.4:.1f}" width="6.8" height="6.8" fill="#FFFFFF" stroke="{T["slate"]}" stroke-width="1.5" />')
    parts.append(f'<text x="343" y="{ly2:.1f}" class="sans" font-size="9.3" fill="{T["ink2"]}">Parent aggregate</text>')
    parts.append(f'<line x1="432" y1="{ly2-3:.1f}" x2="450" y2="{ly2-3:.1f}" stroke="{T["navy"]}" stroke-width="1.75" />')
    parts.append(f'<text x="455" y="{ly2:.1f}" class="sans" font-size="9.3" fill="{T["ink2"]}">OLS all 43 (95% HC3 CI)</text>')
    parts.append(f'<line x1="566" y1="{ly2-3:.1f}" x2="584" y2="{ly2-3:.1f}" stroke="{T["slate"]}" stroke-width="1.45" stroke-dasharray="4.5,3" />')
    parts.append(f'<text x="589" y="{ly2:.1f}" class="sans" font-size="9.3" fill="{T["ink2"]}">Excl. 492 &amp; 481</text>')

    return svg_shell(w, h, "\n".join(parts), extra_defs=extra_defs)


# ---------------------------------------------------------------------------
# Chrome Rasterizer (366-DPI PNG + Vector PDF)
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
        # 3.5x scale on 680px = 2380px wide (~366 DPI at 6.5 in print width)
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--force-device-scale-factor=3.5",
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
    specs: List[Tuple[str, int, int, str]] = [
        ("fig1_relational_er_epistemic_architecture", 680, 496, build_fig1_architecture(metrics)),
        ("fig2_cross_table_validation_adequacy_dcbs", 680, 396, build_fig2_validation(metrics, repo_root)),
        ("fig3_missingness_cipsea_soii_coverage", 680, 418, build_fig3_quality(metrics, repo_root)),
    ]
    chrome = find_chrome()
    for name, w, h, svg_content in specs:
        svg_path = figures_dir / f"{name}.svg"
        svg_path.write_text(svg_content, encoding="utf-8")
        if chrome:
            export_png_and_pdf(chrome, svg_path, w, h)
            png_kb = svg_path.with_suffix(".png").stat().st_size / 1024.0
            pdf_kb = svg_path.with_suffix(".pdf").stat().st_size / 1024.0
            print(f"Rendered {name}: SVG ({w}x{h}) + 366-DPI PNG ({int(w*3.5)}x{int(h*3.5)}, {png_kb:.1f} KB) + Vector PDF ({pdf_kb:.1f} KB)")
        else:
            print(f"Rendered {name}: SVG only (Chrome not found for PNG/PDF rasterization)")
