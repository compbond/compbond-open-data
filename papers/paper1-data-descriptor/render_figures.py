#!/usr/bin/env python3
"""
Publication-Grade Vector Figure Renderer for CompBond Paper 1
=============================================================
Nature Scientific Data / AER / RDJ visual specification:
  - Native print canvas width 760 px (printed at 6.5 in -> 1 px = 0.616 pt),
    ensuring every text element prints >= 6.5–8.5 pt with zero micro-labels.
  - Pure white #FFFFFF canvas, open left/bottom axes, zero redundant internal
    headers/DOIs/footers/KPI scoreboards (managed by journal captions).
  - Unified sans-serif typography (Helvetica Neue / Arial) with proper
    mathematical italics, subscripts, superscripts, and true minus signs.
  - Strictly data-driven from live compbond-open-data CSVs & paper1_metrics.json.

Outputs per figure:
  - Lossless standalone SVG (`fig*.svg`)
  - 350-DPI (2280px-wide) PNG (`fig*.png`) via Headless Chrome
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
    "navy": "#1B365D",
    "navy_soft": "#EEF2F7",
    "teal": "#0D7360",
    "teal_soft": "#E9F5F2",
    "vermilion": "#C0392B",
    "vermilion_soft": "#FCECEB",
    "ochre": "#B06A12",
    "ochre_soft": "#FDF4E6",
    "slate": "#5B7083",
    "slate_soft": "#F1F5F9",
}

MINUS = "\u2212"  # True mathematical minus sign (−)


def esc(s: Any) -> str:
    return html.escape(str(s), quote=True)


def fmt_minus(val: float, fmt: str) -> str:
    s = format(val, fmt)
    return s.replace("-", MINUS)


def fmt_sci_tspans(val: float, sig: int = 2) -> str:
    """Format scientific p-value as SVG tspans: 4.36 × 10⁻⁹ (no ugly e-09)."""
    s = f"{val:.{sig}e}"
    mant, exp_s = s.split("e")
    exp_i = int(exp_s)
    exp_txt = f"{MINUS}{abs(exp_i)}" if exp_i < 0 else str(exp_i)
    return (
        f'{mant} \u00d7 10'
        f'<tspan dy="-3.6" font-size="76%">{exp_txt}</tspan>'
        f'<tspan dy="3.6" font-size="100%"></tspan>'
    )


def pill_label(
    x: float,
    y: float,
    text: str,
    anchor: str = "start",
    fill: str = T["ink"],
    font_size: float = 10.6,
    cls: str = "sans",
    bold: bool = False,
    pad_x: float = 2.4,
    pad_y: float = 1.2,
) -> str:
    """Crisp text with subtle white background halo (no SVG paint-order PDF bug)."""
    char_w = font_size * (0.60 if cls == "mono" else 0.51)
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
        f'rx="1.8" fill="#FFFFFF" fill-opacity="0.92" />'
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
    font_size: float = 10.4,
    pad_x: float = 2.4,
    pad_y: float = 1.4,
) -> str:
    """Compact two-line haloed callout label for dense scatter plots."""
    w1 = len(line1) * font_size * 0.52
    w2 = len(line2) * (font_size - 0.6) * 0.50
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
        f'rx="1.8" fill="#FFFFFF" fill-opacity="0.93" />'
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="sans" '
        f'font-size="{font_size}" font-weight="600" fill="{fill}">{esc(line1)}</text>'
        f'<text x="{x:.1f}" y="{y + lh:.1f}" text-anchor="{anchor}" class="sans" '
        f'font-size="{font_size - 0.5:.1f}" fill="{T["ink2"]}">{esc(line2)}</text>'
    )


def svg_shell(w: int, h: int, body: str, extra_defs: str = "") -> str:
    """Clean Nature/AER pure-white SVG wrapper with zero banner/footer bloat."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <style>
      .sans {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "SFMono-Regular", Menlo, Consolas, monospace; }}
      .plabel {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 15.5px; font-weight: 700; fill: {T['ink']}; }}
      .psub {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 11.6px; font-weight: 500; fill: {T['ink2']}; }}
      .axlbl {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 12.0px; font-weight: 600; fill: {T['ink']}; }}
      .tick {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 10.8px; fill: {T['ink2']}; }}
      .it {{ font-style: italic; }}
    </style>
    <pattern id="hatch-vermilion" width="5.5" height="5.5" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
      <rect width="5.5" height="5.5" fill="{T['vermilion_soft']}" />
      <line x1="0" y1="0" x2="0" y2="5.5" stroke="{T['vermilion']}" stroke-width="1.35" stroke-opacity="0.72" />
    </pattern>
    <marker id="arr-solid" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['navy']}" />
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['teal']}" />
    </marker>
    <marker id="arr-ochre" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['ochre']}" />
    </marker>
    <marker id="arr-vermilion" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['vermilion']}" />
    </marker>
    <marker id="arr-dashed" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.4 L 8.6 5 L 0 8.6 z" fill="{T['slate']}" />
    </marker>
    {extra_defs}
  </defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{T['bg']}" />
  {body}
</svg>
"""


# ---------------------------------------------------------------------------
# Figure 1: Four-Tier Epistemic Taxonomy & Relational Schema (760 x 512 px)
# ---------------------------------------------------------------------------

def build_fig1_architecture(metrics: Dict[str, Any]) -> str:
    w, h = 760, 512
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
        # Scale monospace name cleanly so even 31-char table names fit comfortably >= 6.2pt
        name_fs = 9.7 if len(name) > 28 else 10.3
        out = [
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="2.5" fill="#FFFFFF" stroke="{T["border"]}" stroke-width="1.05" />',
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="3.0" rx="1" fill="{accent}" />',
            f'<text x="{x + 8:.1f}" y="{y + 17.5:.1f}" class="mono" font-size="{name_fs}" font-weight="700" fill="{accent}">{esc(name)}</text>',
            f'<text x="{x + 8:.1f}" y="{y + 32.5:.1f}" class="sans" font-size="10.0" fill="{T["ink"]}"><tspan font-weight="700">PK:</tspan> <tspan class="mono" font-size="9.1">{esc(pk)}</tspan></text>',
            f'<text x="{x + cw - 8:.1f}" y="{y + 32.5:.1f}" text-anchor="end" class="sans" font-size="10.2" font-weight="600" fill="{T["muted"]}">{dims}</text>',
            f'<text x="{x + 8:.1f}" y="{y + 47.5:.1f}" class="sans" font-size="10.4" fill="{T["ink2"]}">{esc(note1)}</text>',
        ]
        if note2:
            out.append(f'<text x="{x + 8:.1f}" y="{y + 62.0:.1f}" class="sans" font-size="10.0" fill="{T["muted"]}">{esc(note2)}</text>')
        return "\n".join(out)

    parts: List[str] = []

    # Minimalist left tier labels (pure white canvas + clean 3px accent strip; no loud BI swimlanes)
    tiers = [
        (12, 82, "Tier 1", ["Federal APIs", "BLS QCEW & SOII"], T["teal"]),
        (118, 170, "Tier 2", ["Primary Statutes", "& Regulations", "(2026 .gov texts)"], T["navy"]),
        (308, 72, "Tier 3", ["Agency Benchmark", "Oregon DCBS"], T["ochre"]),
        (398, 76, "Tier 4", ["Heuristic Ranges", "& 1NF Bridge"], T["vermilion"]),
    ]
    for ty, th, tname, tlines, tcol in tiers:
        parts.append(f'<rect x="10" y="{ty}" width="3.5" height="{th}" rx="1" fill="{tcol}" />')
        parts.append(f'<text x="20" y="{ty + 17}" class="sans" font-size="12.2" font-weight="700" fill="{tcol}">{tname}</text>')
        for idx, ln in enumerate(tlines):
            parts.append(f'<text x="20" y="{ty + 33 + idx * 14}" class="sans" font-size="10.4" fill="{T["ink2"]}">{esc(ln)}</text>')

    # Subtle tier separator rules across the entity grid
    for sep_y in [106, 298, 389]:
        parts.append(f'<line x1="10" y1="{sep_y}" x2="750" y2="{sep_y}" stroke="{T["grid"]}" stroke-width="1.0" />')

    # Generous left FK routing gutter x=104..136 (tracks at x=112 and x=126 -> 14px apart!)
    # Entity cards span x=138..734 (596 px); right gutter x=734..754 (dashed programmatic rail at x=745)

    # --- Tier 1 (y=14, h=76): 3 cards (panel-bls-qcew widened to 216px so composite PK & 459x25 have crisp margin) ---
    parts.append(card(138, 14, 216, 76, "panel-bls-qcew-2019-2026", T["teal"],
                      "51 jur. \u00d7 9 periods; 40 CIPSEA nulls", "1 FK: state_code \u2192 oregon-dcbs"))
    parts.append(card(362, 14, 148, 76, "bls-saww-2026", T["teal"],
                      "2026 Q2 bonus-free SAWW", "2 FKs \u2192 state-wc-2026"))
    parts.append(card(518, 14, 216, 76, "bls-soii-injury-rates-2021-2025", T["teal"],
                      "46 NAICS \u00d7 5 yrs (43 leaf + 3 parent)", "1 RSE null (NAICS 238320, 2022)"))

    # --- Tier 2 Row 1 (y=124, h=76): 3 cards ---
    parts.append(card(138, 124, 198, 76, "state-wc-2026", T["navy"],
                      "Hub: bureaus (T2), DCBS (T3), mult (T4)", "1 FK: state_code \u2192 oregon-dcbs"))
    parts.append(card(346, 124, 186, 76, "state-settlement-2026", T["navy"],
                      f"Exact 52/12; {ad['spendable_n']} spendable / {ad['gross_n']} gross", "2 FKs \u2192 state-wc-2026"))
    parts.append(card(542, 124, 192, 76, "state-bonds-2026", T["navy"],
                      "49 fixed-USD + DE 6%; 7 null URLs", "2 FKs \u2192 state-wc-2026"))

    # --- Tier 2 Row 2 (y=212, h=74): 2 wide cards ---
    parts.append(card(138, 212, 290, 74, "federal-and-intl-statutes-2026", T["navy"],
                      "14 U.S. federal (91 FR 45661, ERISA, SBA) & UK rules", "ISO 3166-1: US / GB \u00b7 no state FK"))
    parts.append(card(438, 212, 296, 74, "compliance-enforcement-2026", T["navy"],
                      "25 statutory clocks & fines (13 state + 12 fed./UK)", "Strict iso_3166_1 + nullable iso_3166_2"))

    # --- Tier 3 (y=310, h=68): Oregon DCBS + concise epistemic boundary note ---
    parts.append(card(138, 310, 324, 68, "oregon-dcbs-wc-rate-ranking-2024", T["ochre"],
                      "51 jurisdictions (ND $0.50 to HI $2.52; med. $1.09 / $100)"))
    parts.append(
        f'<rect x="474" y="310" width="260" height="68" rx="2.5" fill="{T["ochre_soft"]}" stroke="{T["ochre"]}" stroke-width="0.9" stroke-opacity="0.55" />'
        f'<text x="484" y="327" class="sans" font-size="10.6" font-weight="700" fill="{T["ochre"]}">Epistemic boundary &amp; join keys</text>'
        f'<text x="484" y="344" class="sans" font-size="10.2" fill="{T["ink2"]}">All 6 state tables join on state_fips &amp; state_code.</text>'
        f'<text x="484" y="360" class="sans" font-size="10.2" fill="{T["ink2"]}">Use Tier 3 DCBS (not Tier 4) in causal models.</text>'
    )

    # --- Tier 4 (y=400, h=72): 2 cards ---
    parts.append(card(138, 400, 286, 72, "class-codes-2026", T["vermilion"],
                      f"50 public classes (med. ${sb['class_code_median_mid']:.2f}; $0.22\u2013$22.15)", "Non-copyright ranges \u00b7 zero NCCI manuals"))
    parts.append(card(438, 400, 296, 72, "naics-class-code-bridge-2026", T["vermilion"],
                      "46 atomic 1NF pairs (32 NAICS \u2194 31 classes)", "1 FK \u2192 class-codes; validates SOII naics_code"))

    # =====================================================================
    # STRICT ARROW SEMANTICS:
    #   SOLID  = All 9 formally declared Frictionless FKs (datapackage.json)
    #   DASHED = Programmatic NAICS membership check (validate_datasets.py)
    # =====================================================================
    # 1. panel-bls-qcew -> oregon-dcbs (1 declared FK, SOLID left rail x=112)
    parts.append(f'<path d="M 138 52 L 112 52 L 112 332 L 135 332" fill="none" stroke="{T["teal"]}" stroke-width="1.45" marker-end="url(#arr-teal)" />')
    # 2. state-wc -> oregon-dcbs (1 declared FK, SOLID left rail x=126)
    parts.append(f'<path d="M 138 162 L 126 162 L 126 356 L 135 356" fill="none" stroke="{T["ochre"]}" stroke-width="1.45" marker-end="url(#arr-ochre)" />')
    # 3. bls-saww -> state-wc (2 declared FKs, SOLID corridor y=102)
    parts.append(f'<path d="M 412 90 L 412 101 L 210 101 L 210 121" fill="none" stroke="{T["teal"]}" stroke-width="1.45" marker-end="url(#arr-teal)" />')
    # 4. state-settlement -> state-wc (2 declared FKs, SOLID horizontal)
    parts.append(f'<line x1="346" y1="162" x2="339" y2="162" stroke="{T["navy"]}" stroke-width="1.5" marker-end="url(#arr-solid)" />')
    # 5. state-bonds -> state-wc (2 declared FKs, SOLID corridor y=112 — NO LONGER DASHED!)
    parts.append(f'<path d="M 638 124 L 638 112 L 280 112 L 280 121" fill="none" stroke="{T["navy"]}" stroke-width="1.45" marker-end="url(#arr-solid)" />')
    # 6. naics-class-code-bridge -> class-codes (1 declared FK, SOLID horizontal)
    parts.append(f'<line x1="438" y1="436" x2="427" y2="436" stroke="{T["vermilion"]}" stroke-width="1.5" marker-end="url(#arr-vermilion)" />')
    # 7. naics-class-code-bridge -> bls-soii (Programmatic membership check ONLY, DASHED right rail x=745)
    parts.append(f'<path d="M 734 436 L 746 436 L 746 52 L 737 52" fill="none" stroke="{T["slate"]}" stroke-width="1.35" stroke-dasharray="4.5,3" marker-end="url(#arr-dashed)" />')

    # Clean bottom line-style legend (y=486..504 — replaces commercial KPI strip!)
    parts.append(f'<line x1="10" y1="483" x2="750" y2="483" stroke="{T["grid"]}" stroke-width="1.0" />')
    parts.append(f'<line x1="14" y1="498" x2="42" y2="498" stroke="{T["navy"]}" stroke-width="1.6" marker-end="url(#arr-solid)" />')
    parts.append(f'<text x="50" y="502" class="sans" font-size="10.6" fill="{T["ink"]}">Solid arrows: 9 declared Frictionless foreign keys (datapackage.json)</text>')
    parts.append(f'<line x1="418" y1="498" x2="446" y2="498" stroke="{T["slate"]}" stroke-width="1.4" stroke-dasharray="4.5,3" marker-end="url(#arr-dashed)" />')
    parts.append(f'<text x="454" y="502" class="sans" font-size="10.6" fill="{T["ink2"]}">Dashed arrow: programmatic naics_code membership check</text>')

    return svg_shell(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# Figure 2: Tier 4–Tier 3 Concordance & 2026 Q2 Benefit Adequacy (760 x 405)
# ---------------------------------------------------------------------------

def build_fig2_validation(metrics: Dict[str, Any], repo_root: Path) -> str:
    w, h = 760, 405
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

    # ---------------- PANEL a: Concordance scatter (n = 50) ----------------
    pa = {"x0": 58.0, "x1": 356.0, "y0": 38.0, "y1": 324.0, "xmin": 0.45, "xmax": 1.65, "ymin": 0.35, "ymax": 2.75}
    sx = lambda v: pa["x0"] + (v - pa["xmin"]) / (pa["xmax"] - pa["xmin"]) * (pa["x1"] - pa["x0"])
    sy = lambda v: pa["y1"] - (v - pa["ymin"]) / (pa["ymax"] - pa["ymin"]) * (pa["y1"] - pa["y0"])
    extra_defs = f'<clipPath id="clip-pa"><rect x="{pa["x0"]}" y="{pa["y0"]}" width="{pa["x1"]-pa["x0"]}" height="{pa["y1"]-pa["y0"]}" /></clipPath>'

    parts: List[str] = []
    parts.append('<text x="8" y="21" class="plabel">a</text>')
    parts.append('<text x="24" y="21" class="psub">Tier 4 rate multiplier vs. Tier 3 Oregon DCBS (<tspan class="it">n</tspan> = 50)</text>')

    # Subtle horizontal gridlines only (classic Nature/AER Tufte minimalism)
    for yt in [0.5, 1.0, 1.5, 2.0, 2.5]:
        gy = sy(yt)
        parts.append(f'<line x1="{pa["x0"]}" y1="{gy:.1f}" x2="{pa["x1"]}" y2="{gy:.1f}" stroke="{T["grid"]}" stroke-width="0.75" />')
        parts.append(f'<line x1="{pa["x0"]-4.5}" y1="{gy:.1f}" x2="{pa["x0"]}" y2="{gy:.1f}" stroke="{T["axis"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{pa["x0"]-8}" y="{gy+3.8:.1f}" text-anchor="end" class="tick">${yt:.2f}</text>')
    for xt in [0.6, 0.8, 1.0, 1.2, 1.4, 1.6]:
        gx = sx(xt)
        parts.append(f'<line x1="{gx:.1f}" y1="{pa["y1"]}" x2="{gx:.1f}" y2="{pa["y1"]+4.5}" stroke="{T["axis"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{gx:.1f}" y="{pa["y1"]+17}" text-anchor="middle" class="tick">{xt:.1f}\u00d7</text>')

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
        f'stroke="{T["navy"]}" stroke-width="1.75" />'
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
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.8" fill="{col}" fill-opacity="0.86" stroke="#FFFFFF" stroke-width="0.8" />')
        elif shp == "triangle":
            parts.append(f'<polygon points="{cx:.1f},{cy-4.6:.1f} {cx-4.2:.1f},{cy+3.5:.1f} {cx+4.2:.1f},{cy+3.5:.1f}" fill="{col}" fill-opacity="0.90" stroke="#FFFFFF" stroke-width="0.8" />')
        else:
            parts.append(f'<rect x="{cx-3.7:.1f}" y="{cy-3.7:.1f}" width="7.4" height="7.4" fill="{col}" fill-opacity="0.92" stroke="#FFFFFF" stroke-width="0.8" />')

    callouts_a = {
        "HI": (-8, 3.8, "end"),
        "NJ": (7, -5, "start"),
        "NY": (-8, 3.8, "end"),
        "CA": (7, 4, "start"),
        "CT": (7, -6, "start"),
        "WA": (0, -10, "middle"),
        "TX": (-8, 3.8, "end"),
        "OH": (7, 11, "start"),
        "ND": (8, 4, "start"),
        "AR": (0, 14, "middle"),
    }
    wc_by_st = {r["state_code"]: r for r in wc_rows}
    for sc, (dx, dy, anc) in callouts_a.items():
        r = wc_by_st[sc]
        cx, cy = sx(float(r["rate_multiplier"])), sy(float(r["oregon_dcbs_2024_index_usd"]))
        parts.append(pill_label(cx + dx, cy + dy, sc, anchor=anc, fill=T["ink"], font_size=10.0, bold=True, pad_x=1.6, pad_y=0.8))

    # Open axes (left + bottom only)
    parts.append(f'<line x1="{pa["x0"]}" y1="{pa["y0"]}" x2="{pa["x0"]}" y2="{pa["y1"]}" stroke="{T["axis"]}" stroke-width="1.25" />')
    parts.append(f'<line x1="{pa["x0"]}" y1="{pa["y1"]}" x2="{pa["x1"]}" y2="{pa["y1"]}" stroke="{T["axis"]}" stroke-width="1.25" />')
    parts.append(f'<text x="{(pa["x0"]+pa["x1"])/2:.1f}" y="{pa["y1"]+36}" text-anchor="middle" class="axlbl">Tier 4 rate multiplier (1.00 = baseline)</text>')
    parts.append(f'<text x="16" y="{(pa["y0"]+pa["y1"])/2:.1f}" text-anchor="middle" transform="rotate(-90 16 {(pa["y0"]+pa["y1"])/2:.1f})" class="axlbl">Tier 3 Oregon DCBS index ($ per $100)</text>')

    # Proper mathematical stat block (top-left, borderless clean academic typography)
    p_html_a = fmt_sci_tspans(ols["p_hc3_slope"], 2)
    parts.append(
        f'<text x="68" y="54" class="sans" font-size="10.6" fill="{T["ink"]}">'
        f'<tspan class="it" font-weight="600">r</tspan> = {ols["r"]:.3f} (<tspan class="it">R</tspan><tspan dy="-3.5" font-size="76%">2</tspan><tspan dy="3.5"> = {ols["r2"]:.3f}), </tspan>'
        f'<tspan class="it" font-weight="600">\u03c1</tspan> = {rho:.3f}</text>'
    )
    parts.append(
        f'<text x="68" y="70" class="sans" font-size="10.4" fill="{T["ink2"]}">'
        f'<tspan class="it">\u03b2</tspan> = {ols["slope"]:.2f} (<tspan class="it">SE</tspan><tspan dy="2.5" font-size="74%">HC3</tspan><tspan dy="-2.5"> = {ols["se_hc3_slope"]:.2f})</tspan></text>'
    )
    parts.append(
        f'<text x="68" y="86" class="sans" font-size="10.4" fill="{T["ink2"]}">'
        f'<tspan class="it">t</tspan><tspan dy="2.5" font-size="74%">HC3</tspan><tspan dy="-2.5"> = {ols["t_hc3_slope"]:.2f}, </tspan>'
        f'<tspan class="it">p</tspan> = {p_html_a}</text>'
    )

    # Compact legend (bottom-right inside Panel a, clean white bg)
    parts.append(f'<circle cx="242" cy="279" r="3.6" fill="{T["teal"]}" />')
    parts.append(f'<text x="251" y="282.5" class="sans" font-size="10.2" fill="{T["ink2"]}">NCCI (<tspan class="it">n</tspan> = 35)</text>')
    parts.append(f'<polygon points="242,291.5 238,299 246,299" fill="{T["vermilion"]}" />')
    parts.append(f'<text x="251" y="299" class="sans" font-size="10.2" fill="{T["ink2"]}">Independent (<tspan class="it">n</tspan> = 11)</text>')
    parts.append(f'<rect x="238.5" y="308" width="7.2" height="7.2" fill="{T["ochre"]}" />')
    parts.append(f'<text x="251" y="315" class="sans" font-size="10.2" fill="{T["ink2"]}">Monopolistic (<tspan class="it">n</tspan> = 4)</text>')

    # ---------------- PANEL b: 2026 Q2 Adequacy (n = 50) ----------------
    pb = {"x0": 476.0, "x1": 746.0, "y0": 38.0, "y_mid1": 206.0, "y_mid2": 236.0, "y1": 324.0, "xmin": 45.0, "xmax": 215.0}
    bx = lambda v: pb["x0"] + (v - pb["xmin"]) / (pb["xmax"] - pb["xmin"]) * (pb["x1"] - pb["x0"])

    parts.append('<text x="380" y="21" class="plabel">b</text>')
    parts.append('<text x="396" y="21" class="psub">2026 Q2 benefit adequacy by regime &amp; wage base</text>')

    x100 = bx(100.0)
    for xt in [50, 100, 150, 200]:
        gx = bx(xt)
        is100 = xt == 100
        dash_attr = 'stroke-dasharray="4,3"' if is100 else ""
        stroke_c = T["navy"] if is100 else T["grid"]
        sw = 1.25 if is100 else 0.75
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y0"]}" x2="{gx:.1f}" y2="{pb["y_mid1"]}" stroke="{stroke_c}" stroke-width="{sw}" {dash_attr} />')
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y_mid2"]}" x2="{gx:.1f}" y2="{pb["y1"]}" stroke="{stroke_c}" stroke-width="{sw}" {dash_attr} />')
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y1"]}" x2="{gx:.1f}" y2="{pb["y1"]+4.5}" stroke="{T["axis"]}" stroke-width="1.1" />')
        fw = f' font-weight="700" fill="{T["navy"]}"' if is100 else ""
        parts.append(f'<text x="{gx:.1f}" y="{pb["y1"]+17}" text-anchor="middle" class="tick"{fw}>{xt}%</text>')
    # Minor ticks at 75, 125, 175
    for xt in [75, 125, 175]:
        gx = bx(xt)
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y1"]}" x2="{gx:.1f}" y2="{pb["y1"]+3.0}" stroke="{T["axis"]}" stroke-width="0.9" />')
    parts.append(f'<text x="{x100 + 5:.1f}" y="{pb["y0"] + 6}" class="sans" font-size="9.8" font-weight="600" fill="{T["navy"]}">100% SAWW</text>')

    # Subheader separating bureau split from wage-base split (proper mathematical typography)
    parts.append(f'<line x1="386" y1="212" x2="746" y2="212" stroke="{T["grid"]}" stroke-width="1.0" />')
    parts.append(
        f'<text x="386" y="228" class="sans" font-size="10.4" font-weight="600" fill="{T["ink"]}">'
        f'Wage base \u00b7 Mann\u2013Whitney <tspan class="it">U</tspan> = {mw["U1"]:.1f} '
        f'(exact <tspan class="it">p</tspan> = {mw["p_exact_permutation"]:.4f}, n.s.)</text>'
    )

    gross_states = [r["state_code"] for r in wc_rows if settle_by_st[r["state_code"]]["wage_base_type"] == "gross_aww"]
    lanes_b = [
        ("Monopolistic", "(n = 4)", ad["bureau_stats"]["Monopolistic State Fund"]["states"], T["ochre"], 78.0, "mono_clear"),
        ("NCCI states", "(n = 35)", ad["bureau_stats"]["NCCI"]["states"], T["teal"], 130.0, "right_of_100"),
        ("Independent", "(n = 11)", ad["bureau_stats"]["Independent Bureau"]["states"], T["vermilion"], 180.0, "left_of_100"),
        ("Spendable / net", f"(n = {ad['spendable_n']})", ad["spendable_states"], T["navy"], 260.0, "spend_clear"),
        ("Gross AWW", f"(n = {ad['gross_n']})", gross_states, T["slate"], 302.0, "left_of_100"),
    ]

    for lbl1, lbl2, states_list, col, cy, mu_mode in lanes_b:
        vals = sorted((float(saww_by_st[s]["ttd_cap_to_bls_saww_pct"]), s) for s in states_list)
        raw_v = [v for v, _ in vals]
        mu = sum(raw_v) / len(raw_v)
        # R/Matplotlib/Tukey inclusive quartiles (prevents n=5 Weibull extrapolation to 161.7%!)
        q1, med, q3 = statistics.quantiles(raw_v, n=4, method="inclusive")

        parts.append(f'<text x="{pb["x0"]-9}" y="{cy-2:.1f}" text-anchor="end" class="sans" font-size="10.6" font-weight="600" fill="{col}">{esc(lbl1)}</text>')
        parts.append(f'<text x="{pb["x0"]-9}" y="{cy+10.5:.1f}" text-anchor="end" class="sans" font-size="9.8" fill="{T["muted"]}">{esc(lbl2)}</text>')

        # Whisker min..max + IQR box + crisp vertical MEDIAN bar
        parts.append(f'<line x1="{bx(min(raw_v)):.1f}" y1="{cy:.1f}" x2="{bx(max(raw_v)):.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="1.15" stroke-opacity="0.45" />')
        parts.append(f'<rect x="{bx(q1):.1f}" y="{cy-6.5:.1f}" width="{max(4.0, bx(q3)-bx(q1)):.1f}" height="13.0" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-width="1.1" />')
        parts.append(f'<line x1="{bx(med):.1f}" y1="{cy-7.5:.1f}" x2="{bx(med):.1f}" y2="{cy+7.5:.1f}" stroke="{col}" stroke-width="2.4" />')

        # Individual state jitter dots
        for j, (v, sc) in enumerate(vals):
            jy = cy + ((j % 5) - 2) * 2.8 if len(vals) > 8 else cy + ((j % 3) - 1) * 3.4
            is_monthly = settle_by_st[sc]["is_monthly_converted"] == "true"
            parts.append(
                f'<circle cx="{bx(v):.1f}" cy="{jy:.1f}" r="{3.2 if is_monthly else 2.5}" '
                f'fill="{col}" fill-opacity="0.82" stroke="{T["ink"] if is_monthly else "#FFFFFF"}" stroke-width="{1.2 if is_monthly else 0.65}" />'
            )

        # Open white-centered mean diamond
        mx = bx(mu)
        parts.append(f'<polygon points="{mx:.1f},{cy-6.0:.1f} {mx+5.2:.1f},{cy:.1f} {mx:.1f},{cy+6.0:.1f} {mx-5.2:.1f},{cy:.1f}" fill="#FFFFFF" stroke="{col}" stroke-width="1.8" />')

        # Zero-collision mean labels (clear of 100% line and state callouts!)
        mu_txt = f"Mean {mu:.1f}%"
        if mu_mode == "mono_clear":
            parts.append(pill_label(mx, cy - 13.5, mu_txt, anchor="middle", fill=col, font_size=9.8, bold=True))
        elif mu_mode == "right_of_100":
            parts.append(pill_label(x100 + 6.0, cy - 13.5, mu_txt, anchor="start", fill=col, font_size=9.8, bold=True))
        elif mu_mode == "left_of_100":
            parts.append(pill_label(x100 - 6.0, cy - 13.5, mu_txt, anchor="end", fill=col, font_size=9.8, bold=True))
        else:  # spend_clear (mu=125.6%, sits well right of 100% line)
            parts.append(pill_label(mx + 6.0, cy - 13.5, mu_txt, anchor="middle", fill=col, font_size=9.8, bold=True))

    # Crisp non-overlapping outlier & benchmark labels (NY strictly inside y-axis; WA below-right!)
    b_notes = [
        ("WA", 78.0, 5, 17, "start"),
        ("IA", 130.0, -2, -13, "end"),
        ("GA", 130.0, -4, 17.5, "start"),
        ("NY", 180.0, -22, 17.5, "start"),
        ("CA", 180.0, 6, 17.5, "start"),
        ("IA", 260.0, -2, -13, "end"),
    ]
    for sc, cy, dx, dy, anc in b_notes:
        v = float(saww_by_st[sc]["ttd_cap_to_bls_saww_pct"])
        parts.append(pill_label(bx(v) + dx, cy + dy, f"{sc} {v:.1f}%", anchor=anc, fill=T["ink"], font_size=9.7, bold=True, pad_x=1.8, pad_y=0.8))

    # Open axes on Panel b
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y0"]}" x2="{pb["x0"]}" y2="{pb["y_mid1"]}" stroke="{T["axis"]}" stroke-width="1.25" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y_mid2"]}" x2="{pb["x0"]}" y2="{pb["y1"]}" stroke="{T["axis"]}" stroke-width="1.25" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y1"]}" x2="{pb["x1"]}" y2="{pb["y1"]}" stroke="{T["axis"]}" stroke-width="1.25" />')
    parts.append(f'<text x="{(pb["x0"]+pb["x1"])/2:.1f}" y="{pb["y1"]+36}" text-anchor="middle" class="axlbl">Statutory TTD cap (% of 2026 Q2 SAWW)</text>')

    # Graphical symbol key across bottom of Panel b (IQR + Median bar + Mean diamond + Monthly-converted ring!)
    ly = 388.0
    parts.append(f'<rect x="386" y="{ly-7:.1f}" width="16" height="9" fill="{T["slate"]}" fill-opacity="0.22" stroke="{T["slate"]}" stroke-width="1.0" />')
    parts.append(f'<text x="406" y="{ly+1:.1f}" class="sans" font-size="9.9" fill="{T["ink2"]}">IQR</text>')
    parts.append(f'<line x1="436" y1="{ly-8:.1f}" x2="436" y2="{ly+3:.1f}" stroke="{T["navy"]}" stroke-width="2.4" />')
    parts.append(f'<text x="442" y="{ly+1:.1f}" class="sans" font-size="9.9" fill="{T["ink2"]}">Median</text>')
    parts.append(f'<polygon points="494,{ly-7.5:.1f} 499,{ly-2.5:.1f} 494,{ly+2.5:.1f} 489,{ly-2.5:.1f}" fill="#FFFFFF" stroke="{T["navy"]}" stroke-width="1.6" />')
    parts.append(f'<text x="503" y="{ly+1:.1f}" class="sans" font-size="9.9" fill="{T["ink2"]}">Mean</text>')
    parts.append(f'<circle cx="546" cy="{ly-2.5:.1f}" r="3.4" fill="{T["ochre"]}" stroke="{T["ink"]}" stroke-width="1.3" />')
    parts.append(f'<text x="554" y="{ly+1:.1f}" class="sans" font-size="9.9" fill="{T["ink2"]}">Monthly-converted (AZ, NV, WA, WY)</text>')

    return svg_shell(w, h, "\n".join(parts), extra_defs=extra_defs)


# ---------------------------------------------------------------------------
# Figure 3: CIPSEA Suppression Matrix & 46-NAICS SOII Profile (760 x 422 px)
# ---------------------------------------------------------------------------

def build_fig3_quality(metrics: Dict[str, Any], repo_root: Path) -> str:
    w, h = 760, 422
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
    parts.append('<text x="8" y="21" class="plabel">a</text>')
    parts.append('<text x="24" y="21" class="psub">BLS QCEW CIPSEA suppression (NAICS 23; 40 nulls)</text>')

    gx0 = 42.0
    gy0 = 60.0
    cell_w = 31.2
    cell_h = 12.8

    short_p = ["'19", "'20", "'21", "'22", "'23", "'24", "'25", "'26Q1", "'26Q2"]
    for ci, (p, plbl) in enumerate(zip(periods, short_p)):
        cx = gx0 + ci * cell_w + cell_w / 2.0
        n_sup = len(sup_by_p[p])
        parts.append(f'<text x="{cx:.1f}" y="{gy0 - 17}" text-anchor="middle" class="sans" font-size="9.9" font-weight="600" fill="{T["ink"]}">{plbl}</text>')
        parts.append(
            f'<text x="{cx:.1f}" y="{gy0 - 5}" text-anchor="middle" class="sans" font-size="9.4" font-weight="600" '
            f'fill="{T["vermilion"] if n_sup > 0 else T["muted"]}">{n_sup}/51</text>'
        )

    for ri, sc in enumerate(affected_states):
        ry = gy0 + ri * cell_h
        cnt = sum(1 for p in periods if sc in sup_by_p[p])
        parts.append(f'<text x="{gx0 - 6}" y="{ry + 9.8:.1f}" text-anchor="end" class="sans" font-size="9.9" font-weight="600" fill="{T["ink"]}">{sc}</text>')
        for ci, p in enumerate(periods):
            rx = gx0 + ci * cell_w
            if sc in sup_by_p[p]:
                # High-contrast hatched vermilion tile with NO cluttered tiny "null" text!
                parts.append(f'<rect x="{rx+1.3:.1f}" y="{ry+1.1:.1f}" width="{cell_w-2.6:.1f}" height="{cell_h-2.2:.1f}" rx="1" fill="url(#hatch-vermilion)" stroke="{T["vermilion"]}" stroke-width="0.9" />')
            else:
                parts.append(f'<rect x="{rx+1.3:.1f}" y="{ry+1.1:.1f}" width="{cell_w-2.6:.1f}" height="{cell_h-2.2:.1f}" rx="1" fill="#F1F5F9" stroke="#E2E8F0" stroke-width="0.6" />')
        parts.append(f'<text x="{gx0 + len(periods)*cell_w + 5:.1f}" y="{ry + 9.8:.1f}" class="sans" font-size="9.5" fill="{T["muted"]}">{cnt}/9</text>')

    always_n = 51 - len(affected_states)
    sum_y = gy0 + len(affected_states) * cell_h + 7
    parts.append(f'<rect x="{gx0:.1f}" y="{sum_y:.1f}" width="{len(periods)*cell_w:.1f}" height="20" rx="2" fill="{T["teal_soft"]}" stroke="{T["teal"]}" stroke-width="0.8" />')
    parts.append(f'<text x="{gx0 - 6}" y="{sum_y + 13.5:.1f}" text-anchor="end" class="sans" font-size="9.5" font-weight="700" fill="{T["teal"]}">+{always_n}</text>')
    parts.append(f'<text x="{gx0 + len(periods)*cell_w/2:.1f}" y="{sum_y + 13.5:.1f}" text-anchor="middle" class="sans" font-size="10.2" font-weight="600" fill="{T["teal"]}">{always_n} remaining jurisdictions: 100% disclosed (0 nulls)</text>')

    # Clean two-item legend under Panel a
    leg_y = sum_y + 34
    parts.append(f'<rect x="12" y="{leg_y:.1f}" width="14" height="10.5" rx="1" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="0.8" />')
    parts.append(f'<text x="31" y="{leg_y + 8.8:.1f}" class="sans" font-size="10.2" fill="{T["ink2"]}">Disclosed (419/459)</text>')
    parts.append(f'<rect x="140" y="{leg_y:.1f}" width="14" height="10.5" rx="1" fill="url(#hatch-vermilion)" stroke="{T["vermilion"]}" stroke-width="0.9" />')
    parts.append(f'<text x="159" y="{leg_y + 8.8:.1f}" class="sans" font-size="10.2" font-weight="600" fill="{T["vermilion"]}">CIPSEA suppressed \u2192 null (40; never $0)</text>')

    # ---------------- PANEL b: 2025 BLS SOII Frequency–Severity ----------------
    pb = {"x0": 428.0, "x1": 748.0, "y0": 38.0, "y1": 330.0, "xmin": 0.0, "xmax": 9.2, "ymin": 18.0, "ymax": 98.0}
    sx = lambda v: pb["x0"] + (v - pb["xmin"]) / (pb["xmax"] - pb["xmin"]) * (pb["x1"] - pb["x0"])
    sy = lambda v: pb["y1"] - (v - pb["ymin"]) / (pb["ymax"] - pb["ymin"]) * (pb["y1"] - pb["y0"])
    extra_defs = f'<clipPath id="clip-pb"><rect x="{pb["x0"]}" y="{pb["y0"]}" width="{pb["x1"]-pb["x0"]}" height="{pb["y1"]-pb["y0"]}" /></clipPath>'

    parts.append('<text x="378" y="21" class="plabel">b</text>')
    parts.append('<text x="394" y="21" class="psub">2025 BLS SOII frequency vs. severity (43 leaf + 3 parent)</text>')

    for yt in [30, 50, 70, 90]:
        gy = sy(yt)
        parts.append(f'<line x1="{pb["x0"]}" y1="{gy:.1f}" x2="{pb["x1"]}" y2="{gy:.1f}" stroke="{T["grid"]}" stroke-width="0.75" />')
        parts.append(f'<line x1="{pb["x0"]-4.5}" y1="{gy:.1f}" x2="{pb["x0"]}" y2="{gy:.1f}" stroke="{T["axis"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{pb["x0"]-8}" y="{gy+3.8:.1f}" text-anchor="end" class="tick">{yt}%</text>')
    for xt in [0, 2, 4, 6, 8]:
        gx = sx(xt)
        parts.append(f'<line x1="{gx:.1f}" y1="{pb["y1"]}" x2="{gx:.1f}" y2="{pb["y1"]+4.5}" stroke="{T["axis"]}" stroke-width="1.1" />')
        parts.append(f'<text x="{gx:.1f}" y="{pb["y1"]+17}" text-anchor="middle" class="tick">{xt}.0</text>')

    # Clipped 95% HC3 CI ribbon + Full-sample OLS (solid) + De-leveraged OLS excl. 492 & 481 (dashed!)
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
    # Dashed de-leveraged OLS line (excl. NAICS 492 & 481) showing flattened non-significant slope!
    parts.append(
        f'<line x1="{sx(0.4):.1f}" y1="{sy(fs_no2["intercept"]+fs_no2["slope"]*0.4):.1f}" '
        f'x2="{sx(8.5):.1f}" y2="{sy(fs_no2["intercept"]+fs_no2["slope"]*8.5):.1f}" '
        f'stroke="{T["slate"]}" stroke-width="1.55" stroke-dasharray="5,3.5" />'
    )
    # Full 43-leaf OLS line
    parts.append(
        f'<line x1="{sx(0.4):.1f}" y1="{sy(fs_ols["intercept"]+fs_ols["slope"]*0.4):.1f}" '
        f'x2="{sx(8.5):.1f}" y2="{sy(fs_ols["intercept"]+fs_ols["slope"]*8.5):.1f}" '
        f'stroke="{T["navy"]}" stroke-width="1.8" />'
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
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.0" fill="{col}" fill-opacity="0.86" stroke="#FFFFFF" stroke-width="0.8" />')
        else:
            parts.append(f'<rect x="{cx-4.0:.1f}" y="{cy-4.0:.1f}" width="8" height="8" fill="#FFFFFF" stroke="{T["slate"]}" stroke-width="1.6" />')

    # Dynamically populated callouts (ZERO line crossings, ZERO long drops!)
    # 1. Top logistics trio (strictly ABOVE OLS line & CI band; crisp horizontal clearance)
    for code, nm, tx, ty, anc in [
        ("493", "493 Warehousing", 3.95, 94.5, "end"),
        ("481", "481 Air Transp.", 5.95, 94.5, "middle"),
        ("492", "492 Couriers", 9.15, 94.5, "end"),
    ]:
        r = row_by_naics[code]
        trc = float(r["trc_rate_per_100_fte"])
        dpct = (float(r["dart_rate_per_100_fte"]) / trc) * 100.0
        px, py = sx(trc), sy(dpct)
        lx, ly = sx(tx), sy(ty)
        # Leader terminates cleanly at bottom edge of 2-line label
        ex = lx if anc == "middle" else (lx - 14 if anc == "end" else lx + 14)
        parts.append(f'<line x1="{px:.1f}" y1="{py-4.5:.1f}" x2="{ex:.1f}" y2="{ly+15.0:.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
        parts.append(pill_label_2line(lx, ly, nm, f"({trc:.1f}, {dpct:.1f}%)", anchor=anc, fill=T["ink"], font_size=9.7))

    # 2. Mid/right healthcare & parent callouts (strictly BELOW OLS lines!)
    r6231 = row_by_naics["6231"]
    parts.append(pill_label(sx(5.28), sy(64.0) + 3.5, f"6231 Nursing ({float(r6231['trc_rate_per_100_fte']):.1f})", anchor="start", fill=T["ink"], font_size=9.8, bold=True))

    r6221 = row_by_naics["6221"]
    t6221 = float(r6221["trc_rate_per_100_fte"])
    d6221 = (float(r6221["dart_rate_per_100_fte"]) / t6221) * 100.0
    parts.append(f'<line x1="{sx(t6221)+4:.1f}" y1="{sy(d6221)-2:.1f}" x2="{sx(5.32):.1f}" y2="{sy(44.0):.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
    parts.append(pill_label(sx(5.35), sy(44.0) + 3.0, f"6221 Hospitals ({t6221:.1f}, {d6221:.1f}%)", anchor="start", fill=T["ink"], font_size=9.8, bold=True))

    r2381 = row_by_naics["2381"]
    t2381 = float(r2381["trc_rate_per_100_fte"])
    d2381 = (float(r2381["dart_rate_per_100_fte"]) / t2381) * 100.0
    parts.append(f'<line x1="{sx(t2381)+4:.1f}" y1="{sy(d2381)+4:.1f}" x2="{sx(3.70):.1f}" y2="{sy(50.5)-4:.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
    parts.append(pill_label(sx(3.72), sy(50.5) + 3.0, "2381 Exterior [Parent]", anchor="start", fill=T["ink2"], font_size=9.6, bold=True))

    # 3. Left low-TRC callouts (ZERO leader-to-text crossings, ZERO stat-box overlap, ZERO line crossings!)
    r522 = row_by_naics["522"]
    t522 = float(r522["trc_rate_per_100_fte"])
    d522 = (float(r522["dart_rate_per_100_fte"]) / t522) * 100.0
    parts.append(f'<line x1="{sx(t522):.1f}" y1="{sy(d522)+4.5:.1f}" x2="{sx(0.40):.1f}" y2="{sy(23.5)-9:.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
    parts.append(pill_label(sx(0.15), sy(23.5), f"522 Finance ({t522:.1f})", anchor="start", fill=T["ink"], font_size=9.6, bold=True))

    r2362 = row_by_naics["2362"]
    t2362 = float(r2362["trc_rate_per_100_fte"])
    d2362 = (float(r2362["dart_rate_per_100_fte"]) / t2362) * 100.0
    parts.append(f'<line x1="{sx(t2362):.1f}" y1="{sy(d2362)+4.5:.1f}" x2="{sx(1.10):.1f}" y2="{sy(35.5)-9:.1f}" stroke="{T["slate"]}" stroke-width="0.85" />')
    parts.append(pill_label(sx(0.70), sy(35.5), f"2362 Nonres. ({t2362:.1f})", anchor="start", fill=T["ink"], font_size=9.6, bold=True))

    # Clean mathematical stat block (bottom-right inside Panel b, strictly clear of all labels & 6221)
    fe = so["panel_fe_trc"]
    p_fe_html = fmt_sci_tspans(fe["p_cluster"], 2)
    parts.append(f'<rect x="544" y="256" width="201" height="68" rx="2" fill="#FFFFFF" fill-opacity="0.94" stroke="{T["border"]}" stroke-width="0.8" />')
    parts.append(
        f'<text x="551" y="270" class="sans" font-size="9.6" fill="{T["navy"]}">'
        f'<tspan font-weight="700">All 43:</tspan> <tspan class="it">r</tspan> = {fs_ols["r"]:.3f} '
        f'(<tspan class="it">p</tspan><tspan dy="2.2" font-size="74%">HC3</tspan><tspan dy="-2.2"> = {fs_ols["p_hc3_slope"]:.4f})</tspan></text>'
    )
    parts.append(
        f'<text x="551" y="284" class="sans" font-size="9.4" fill="{T["muted"]}">'
        f'Excl. 492 &amp; 481: <tspan class="it">r</tspan> = {fs_no2["r"]:.3f} '
        f'(<tspan class="it">p</tspan><tspan dy="2.2" font-size="74%">HC3</tspan><tspan dy="-2.2"> = {fs_no2["p_hc3_slope"]:.3f}, n.s.)</tspan></text>'
    )
    parts.append(
        f'<text x="551" y="300" class="sans" font-size="9.6" fill="{T["teal"]}">'
        f'<tspan font-weight="700">2021\u201325 FE:</tspan> <tspan class="it">\u03b2</tspan> = {fmt_minus(fe["beta_per_year"], ".3f")}/yr '
        f'(<tspan class="it">p</tspan> = {p_fe_html})</text>'
    )
    parts.append(
        f'<text x="551" y="315" class="sans" font-size="9.1" fill="{T["vermilion"]}">'
        f'Suppressed: 1/230 rows (238320, 2022 DAFW)</text>'
    )

    # Open axes on Panel b
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y0"]}" x2="{pb["x0"]}" y2="{pb["y1"]}" stroke="{T["axis"]}" stroke-width="1.25" />')
    parts.append(f'<line x1="{pb["x0"]}" y1="{pb["y1"]}" x2="{pb["x1"]}" y2="{pb["y1"]}" stroke="{T["axis"]}" stroke-width="1.25" />')
    parts.append(f'<text x="{(pb["x0"]+pb["x1"])/2:.1f}" y="{pb["y1"]+35}" text-anchor="middle" class="axlbl">2025 total recordable rate (TRC per 100 FTE)</text>')
    parts.append(f'<text x="387" y="{(pb["y0"]+pb["y1"])/2:.1f}" text-anchor="middle" transform="rotate(-90 387 {(pb["y0"]+pb["y1"])/2:.1f})" class="axlbl">Severe injury share (DART / TRC, %)</text>')

    # Clean horizontal legend strip below Panel b (zero crowding of scatter data!)
    # Row 1 (y=390): Sector markers
    ly1 = 390.0
    sec_leg = [
        (384, T["vermilion"], "circle", "Transport (48\u201349)"),
        (482, T["ochre"], "circle", "Healthcare (62)"),
        (574, T["navy"], "circle", "Construction (23)"),
        (672, T["teal"], "circle", "Other leaf"),
    ]
    for lx, lcol, lshp, ltxt in sec_leg:
        parts.append(f'<circle cx="{lx}" cy="{ly1-3:.1f}" r="3.4" fill="{lcol}" />')
        parts.append(f'<text x="{lx+7}" y="{ly1:.1f}" class="sans" font-size="9.6" fill="{T["ink2"]}">{ltxt}</text>')

    # Row 2 (y=407): Parent aggregate + Full OLS vs. De-leveraged OLS lines
    ly2 = 407.0
    parts.append(f'<rect x="380.5" y="{ly2-6.5:.1f}" width="7" height="7" fill="#FFFFFF" stroke="{T["slate"]}" stroke-width="1.5" />')
    parts.append(f'<text x="391" y="{ly2:.1f}" class="sans" font-size="9.6" fill="{T["ink2"]}">Parent aggregate</text>')
    parts.append(f'<line x1="484" y1="{ly2-3:.1f}" x2="504" y2="{ly2-3:.1f}" stroke="{T["navy"]}" stroke-width="1.8" />')
    parts.append(f'<text x="509" y="{ly2:.1f}" class="sans" font-size="9.6" fill="{T["ink2"]}">OLS all 43 (95% HC3 CI)</text>')
    parts.append(f'<line x1="628" y1="{ly2-3:.1f}" x2="648" y2="{ly2-3:.1f}" stroke="{T["slate"]}" stroke-width="1.5" stroke-dasharray="4.5,3" />')
    parts.append(f'<text x="653" y="{ly2:.1f}" class="sans" font-size="9.6" fill="{T["ink2"]}">Excl. 492 &amp; 481</text>')

    return svg_shell(w, h, "\n".join(parts), extra_defs=extra_defs)


# ---------------------------------------------------------------------------
# Chrome Rasterizer (350-DPI PNG + Vector PDF)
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
        # 3x scale on 760px = 2280px wide (~350 DPI at 6.5 in print width)
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--force-device-scale-factor=3",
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
        ("fig1_relational_er_epistemic_architecture", 760, 512, build_fig1_architecture(metrics)),
        ("fig2_cross_table_validation_adequacy_dcbs", 760, 405, build_fig2_validation(metrics, repo_root)),
        ("fig3_missingness_cipsea_soii_coverage", 760, 422, build_fig3_quality(metrics, repo_root)),
    ]
    chrome = find_chrome()
    for name, w, h, svg_content in specs:
        svg_path = figures_dir / f"{name}.svg"
        svg_path.write_text(svg_content, encoding="utf-8")
        if chrome:
            export_png_and_pdf(chrome, svg_path, w, h)
            png_kb = svg_path.with_suffix(".png").stat().st_size / 1024.0
            pdf_kb = svg_path.with_suffix(".pdf").stat().st_size / 1024.0
            print(f"Rendered {name}: SVG ({w}x{h}) + 350-DPI PNG ({w*3}x{h*3}, {png_kb:.1f} KB) + Vector PDF ({pdf_kb:.1f} KB)")
        else:
            print(f"Rendered {name}: SVG only (Chrome not found for PNG/PDF rasterization)")
