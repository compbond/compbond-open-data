#!/usr/bin/env python3
"""
Publication Vector Figure Renderer — Sister Paper B (JLE / AEJ: Economic Policy)
================================================================================
Reads `../paper4-surety-asymmetry/outputs/paper4_metrics.json` and renders 3 crisp
multi-panel vector figures (.svg, .pdf, 366-DPI .png):
  - Fig 1 (`fig1_shavell_50state_and_fisher`): 50-State Shavell Taxonomy + Exact
      Fisher Exact Tests (Board-34 p=0.2137, All-50 p=0.6624) & Cross-Sector 50/50
      Auto Dealers vs. 9/50 Contractors Political Economy Asymmetry
  - Fig 2 (`fig2_ca_100k_llc_lockin_all3_sectors`): California $100,000 LLC Steady-State
      Organizational Lock-In (2023 cross-section in Panel a) AND Complete 2010-2023
      Longitudinal Trajectories Explicitly Plotting ALL THREE Benchmarks (Auto #7/50,
      Wholesale #19/51, AND Retail #33/51 +0.046!) in Panel b
  - Fig 3 (`fig3_dealer_inverse_breakeven_frontier`): Zero-Hardcode Auto-Dealer Inverse
      Break-Even Tax Frontier Omega*_tax(c_cap, lambda_tax) for Paper vs. API (Panel a)
      & Shared-Cap Consumer Crowding-Out (66.0%) vs. Public Dealer Recovery Funds (Panel b)
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple

PAPER5_DIR = Path(__file__).resolve().parent
METRICS_PATH = PAPER5_DIR.parent / "paper4-surety-asymmetry" / "outputs" / "paper4_metrics.json"
FIG_DIR = PAPER5_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1D3557"
TEAL = "#0F766E"
VERM = "#C0392B"
OCHRE = "#C97A10"
PURPLE = "#6D28D9"
SLATE = "#475569"
MUTED = "#64748B"
GRID = "#E2E8F0"
DARK = "#0F172A"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def poly_svg(pts: List[Tuple[float, float]], stroke: str, width: str = "1.8", dash: str = "") -> str:
    d_attr = f' stroke-dasharray="{dash}"' if dash else ""
    p_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polyline fill="none" stroke="{stroke}" stroke-width="{width}"{d_attr} points="{p_str}"/>'


def svg_wrap(w: int, h: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f'<defs><style>text{{font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;}}</style></defs>\n'
        f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>\n'
        f'{body}\n</svg>\n'
    )


def find_chrome() -> str:
    for c in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ]:
        if c and Path(c).exists():
            return str(c)
    raise RuntimeError("Chrome/Chromium not found.")


def render_triplet(stem: str, svg_text: str) -> None:
    svg_p = FIG_DIR / f"{stem}.svg"
    pdf_p = FIG_DIR / f"{stem}.pdf"
    png_p = FIG_DIR / f"{stem}.png"
    svg_p.write_text(svg_text, encoding="utf-8")
    m_wh = re.search(r'viewBox="0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)"', svg_text)
    vw, vh = (float(m_wh.group(1)), float(m_wh.group(2))) if m_wh else (680.0, 344.0)
    chrome = find_chrome()
    with tempfile.TemporaryDirectory() as td:
        html_p = Path(td) / f"{stem}.html"
        html_p.write_text(
            f'<!DOCTYPE html><html><head><meta charset="utf-8">'
            f'<style>@page{{size:{vw}px {vh}px;margin:0;}}html,body{{margin:0;padding:0;width:{vw}px;height:{vh}px;overflow:hidden;background:#fff;}}svg{{display:block;width:{vw}px;height:{vh}px;}}</style>'
            f'</head><body>{svg_text}</body></html>',
            encoding="utf-8",
        )
        subprocess.run(
            [chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
             "--print-to-pdf-no-header", f"--print-to-pdf={pdf_p}", html_p.as_uri()],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        swift_code = (
            'import Foundation; import PDFKit; import AppKit\n'
            'let args = CommandLine.arguments\n'
            'guard let doc = PDFDocument(url: URL(fileURLWithPath: args[1])), let page = doc.page(at: 0) else { exit(1) }\n'
            'let bounds = page.bounds(for: .mediaBox)\n'
            'let scale: CGFloat = 366.0 / 72.0\n'
            'let w = Int(round(bounds.width * scale)), h = Int(round(bounds.height * scale))\n'
            'guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .calibratedRGB, bytesPerRow: 0, bitsPerPixel: 0) else { exit(2) }\n'
            'NSGraphicsContext.saveGraphicsState()\n'
            'NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)\n'
            'let ctx = NSGraphicsContext.current!.cgContext\n'
            'ctx.setFillColor(NSColor.white.cgColor); ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))\n'
            'ctx.scaleBy(x: scale, y: scale)\n'
            'page.draw(with: .mediaBox, to: ctx)\n'
            'NSGraphicsContext.restoreGraphicsState()\n'
            'try rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[2]))\n'
        )
        swift_p = Path(td) / "pdf2png.swift"
        swift_p.write_text(swift_code, encoding="utf-8")
        subprocess.run(["swift", str(swift_p), str(pdf_p), str(png_p)], check=True)
    print(f"Rendered {stem} (.svg, .pdf {pdf_p.stat().st_size/1024:.1f} KB, .png {png_p.stat().st_size/1024:.1f} KB)")


# ---------------------------------------------------------------------------
# FIGURE 1: 50-State Shavell Taxonomy, Exact Fisher Tests & Cross-Sector Asymmetry
# ---------------------------------------------------------------------------
def build_fig1(m: dict) -> str:
    w, h = 680, 344
    m12 = m["module1_2_shavell_and_political_economy"]
    rs = m12["shavell_4regime_summary"]
    fe = m["paper_a_b_gold_standard_upgrades"]["paper_b_exact_fixes"]["fisher_exact_tests"]
    exp = m12["exposure_and_fiscal_benchmarks"]

    parts: List[str] = []
    # Panel a: 50-State Residential Regimes + Exact Fisher Summary Box
    parts.append(f'<text x="12" y="18" font-size="10.0" font-weight="700" fill="{DARK}">a   50-State Residential Regimes &amp; Exact Fisher Tests</text>')
    parts.append(f'<text x="24" y="31" font-size="7.0" fill="{MUTED}">Shavell (2005) taxonomy (N=50) &amp; finite-sample Fisher exact independence checks</text>')

    ax0, ay0, aw, ah = 136, 48, 174, 152
    regs = [
        ("Universal Surety Bond", rs["universal_bond"]["n_states"], NAVY, "9/50 (Med $15k)"),
        ("State NW / FICO Screen", rs["asset_credit_screening"]["n_states"], TEAL, "10/50 (Med $0)"),
        ("Pure Public Recovery Fund", rs["pure_recovery_fund"]["n_states"], OCHRE, "4/50 (Med $0)"),
        ("Decentralized / Local / CGL", rs["decentralized_or_tax"]["n_states"], SLATE, "27/50 (11 boards)"),
    ]
    def ax(v: float) -> float: return ax0 + aw * min(30.0, v) / 30.0
    for xv in (0, 10, 20, 30):
        gx = ax(xv)
        parts.append(f'<line x1="{gx:.1f}" y1="{ay0}" x2="{gx:.1f}" y2="{ay0+ah}" stroke="{GRID}" stroke-width="0.65"/>')
        parts.append(f'<text x="{gx:.1f}" y="{ay0+ah+11}" font-size="6.4" fill="{SLATE}" text-anchor="middle">{xv}</text>')
    parts.append(f'<line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.9"/>')
    rh = ah / len(regs)
    for i, (lbl, nst, col, tag) in enumerate(regs):
        cy = ay0 + (i + 0.5) * rh
        parts.append(f'<text x="{ax0-6}" y="{cy+2.5:.1f}" font-size="6.7" font-weight="600" fill="{DARK}" text-anchor="end">{esc(lbl)}</text>')
        parts.append(f'<rect x="{ax0:.1f}" y="{cy-9.0:.1f}" width="{ax(nst)-ax0:.1f}" height="18.0" rx="2.0" fill="{col}" opacity="0.86"/>')
        tx = ax(nst) + 4 if nst < 21 else ax(nst) - 5
        anch = "start" if nst < 21 else "end"
        tcol = DARK if nst < 21 else "#FFFFFF"
        parts.append(f'<text x="{tx:.1f}" y="{cy+2.4:.1f}" font-size="6.1" font-weight="700" fill="{tcol}" text-anchor="{anch}">{tag}</text>')
    parts.append(f'<text x="{ax0+aw/2:.1f}" y="{ay0+ah+23}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle">Number of U.S. States (Total N = 50)</text>')

    # Exact Fisher Diagnostic Card at Bottom of Panel a
    parts.append(f'<rect x="16" y="238" width="312" height="86" rx="4" fill="#F8FAFC" stroke="{GRID}" stroke-width="0.9"/>')
    parts.append(f'<text x="26" y="253" font-size="6.8" font-weight="700" fill="{NAVY}">Exact Finite-Sample Fisher Tests (Replaces Saturated 9-Param Biprobit)</text>')
    parts.append(f'<text x="26" y="268" font-size="6.2" fill="{DARK}">• Board-34 Univ. Bond × NW/FICO Screen: 1/9 vs 10/25 (OR = 0.19, exact p = {fe["board34_univ_vs_networth_fico"]["p_fisher_two_sided"]:.4f})</text>')
    parts.append(f'<text x="26" y="281" font-size="6.2" fill="{DARK}">• All-50 Univ. Bond × NW/FICO Screen: 1/9 vs 10/41 (OR = 0.39, exact p = {fe["all50_univ_vs_networth_fico"]["p_fisher_two_sided"]:.4f})</text>')
    parts.append(f'<text x="26" y="294" font-size="6.2" fill="{DARK}">• Board-34 Univ. Bond × Active Public RF: 3/9 vs 9/25 (OR = 0.89, exact p = {fe["board34_univ_vs_active_rf2026"]["p_fisher_two_sided"]:.4f})</text>')
    parts.append(f'<text x="26" y="311" font-size="5.9" fill="{MUTED}">Takeaway: Directional substitution exists, but N=34 cannot reject exact independence.</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: Cross-Sector 50/50 Auto Dealers vs 9/50 Contractors Political Economy Asymmetry
    parts.append(f'<text x="354" y="18" font-size="10.0" font-weight="700" fill="{DARK}">b   Cross-Sector Political Economy: Dealers vs. Trades</text>')
    parts.append(f'<text x="366" y="31" font-size="7.0" fill="{MUTED}">Auto dealers face 100% bonding even in zero-sales-tax states (AK, MT, NH)</text>')

    bx0, by0, bw, bh = 382, 54, 276, 152
    groups = [
        ("Mandate Share\n(% of 50 States)", 100.0, 18.0, "100%", "18%"),
        ("Median Bond\n($k, All 50)", 50.0, 0.0, "$50k", "$0"),
        ("Zero-Tax States\n(Mean $k, AK/MT/NH)", 41.7, 3.3, "$41.7k", "1/3 St."),
        ("Estab. Scale\n(Payroll $100k)", 18.2, 6.4, "$1.82M", "$0.64M"),
    ]
    gw = bw / len(groups)
    for yv in (0, 25, 50, 75, 100):
        gy = by0 + bh * (100 - yv) / 100.0
        parts.append(f'<line x1="{bx0}" y1="{gy:.1f}" x2="{bx0+bw}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="0.6"/>')
        if yv in (0, 50, 100):
            parts.append(f'<text x="{bx0-5}" y="{gy+2.3:.1f}" font-size="6.1" fill="{SLATE}" text-anchor="end">{yv}</text>')
    parts.append(f'<line x1="{bx0}" y1="{by0+bh}" x2="{bx0+bw}" y2="{by0+bh}" stroke="{DARK}" stroke-width="0.9"/>')

    # Normalize each metric pair to its own intuitive 0-100 visual bar height while labeling exact units cleanly
    norm_max = [100.0, 60.0, 60.0, 22.0]
    for i, (lbl, vd, vc, td, tc) in enumerate(groups):
        cx = bx0 + (i + 0.5) * gw
        hd = bh * min(1.0, vd / norm_max[i])
        hc = bh * min(1.0, vc / norm_max[i])
        parts.append(f'<rect x="{cx-21:.1f}" y="{by0+bh-hd:.1f}" width="19" height="{max(2.0, hd):.1f}" rx="1.8" fill="{VERM}" opacity="0.86"/>')
        parts.append(f'<rect x="{cx+2:.1f}" y="{by0+bh-hc:.1f}" width="19" height="{max(2.0, hc):.1f}" rx="1.8" fill="{NAVY}" opacity="0.86"/>')
        parts.append(f'<text x="{cx-11.5:.1f}" y="{by0+bh-hd-3.5:.1f}" font-size="5.8" font-weight="700" fill="{VERM}" text-anchor="middle">{td}</text>')
        parts.append(f'<text x="{cx+11.5:.1f}" y="{by0+bh-hc-3.5:.1f}" font-size="5.8" font-weight="700" fill="{NAVY}" text-anchor="middle">{tc}</text>')
        l1, l2 = lbl.split("\n")
        parts.append(f'<text x="{cx:.1f}" y="{by0+bh+11}" font-size="6.0" font-weight="600" fill="{DARK}" text-anchor="middle">{esc(l1)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{by0+bh+19.5}" font-size="5.4" fill="{MUTED}" text-anchor="middle">{esc(l2)}</text>')

    parts.append(f'<rect x="382" y="240" width="8" height="8" rx="1.5" fill="{VERM}" opacity="0.86"/><text x="394" y="246.5" font-size="6.4" font-weight="600" fill="{DARK}">Retail Auto Dealers (50/50 States)</text>')
    parts.append(f'<rect x="536" y="240" width="8" height="8" rx="1.5" fill="{NAVY}" opacity="0.86"/><text x="548" y="246.5" font-size="6.4" font-weight="600" fill="{DARK}">Residential Contractors (9/50)</text>')

    parts.append(f'<rect x="358" y="258" width="308" height="66" rx="4" fill="#FEF2F2" stroke="#FECACA" stroke-width="0.85"/>')
    parts.append(f'<text x="368" y="272" font-size="6.6" font-weight="700" fill="{VERM}">Why 50/50 Auto Dealers vs. 9/50 Contractors? (Not Sales Tax Alone)</text>')
    parts.append(f'<text x="368" y="285" font-size="6.0" fill="{DARK}">• Dealer bonds > contractor bonds in 48/50 states (Wilcoxon z = 6.12, p &lt; 0.0001).</text>')
    parts.append(f'<text x="368" y="297" font-size="6.0" fill="{DARK}">• Spearman(Dealer Bond, MV Sales Tax) = {exp["spearman_dealer_bond_vs_mv_tax"]["rho"]:+.3f} (p = {exp["spearman_dealer_bond_vs_mv_tax"]["p"]:.3f}); zero-tax states avg $41.7k.</text>')
    parts.append(f'<text x="368" y="309" font-size="6.0" fill="{DARK}">• 2.85× larger firm scale &amp; franchise-ban lobbying (13 ban states: $45.0k vs $41.6k).</text>')
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# FIGURE 2: California $100k LLC Steady-State Lock-In + ALL 3 Longitudinal Benchmarks
# ---------------------------------------------------------------------------
def build_fig2(m: dict) -> str:
    w, h = 680, 344
    ca = m["module5_binding_micro_margins"]["ca_llc_100k_organizational_arbitrage"]
    c23 = ca["cbp_2023_all_sizes"]
    ls = ca["longitudinal_sb392_2010_2023"]
    tr = m["paper_a_b_gold_standard_upgrades"]["paper_b_exact_fixes"]["ca_sb392_true_longitudinal_ranks"]

    parts: List[str] = []
    # Panel a: 2023 Cross-Sectional Steady-State Lock-In (CA vs 49-State Median)
    parts.append(f'<text x="12" y="18" font-size="10.0" font-weight="700" fill="{DARK}">a   2023 Steady-State Organizational Lock-In (Levels)</text>')
    parts.append(f'<text x="24" y="31" font-size="7.0" fill="{MUTED}">Partnership/LLC share (%) in California vs. Other-49 median across benchmark sectors</text>')

    ax0, ay0, aw, ah = 104, 48, 212, 218
    secs = [
        ("Construction (238)", c23["naics_238"]["ca_p_share_pct"], c23["naics_238"]["other49_med_p_share_pct"], "#1/50"),
        ("Auto Dealers (4411)", c23["naics_4411"]["ca_p_share_pct"], c23["naics_4411"]["other49_med_p_share_pct"], "#19/50"),
        ("Retail Trade (44–45)", c23["naics_44-45"]["ca_p_share_pct"], c23["naics_44-45"]["other49_med_p_share_pct"], "#11/50"),
        ("Prof. Services (541)", c23["naics_541"]["ca_p_share_pct"], c23["naics_541"]["other49_med_p_share_pct"], "#15/50"),
        ("Wholesale (42)", c23["naics_42"]["ca_p_share_pct"], c23["naics_42"]["other49_med_p_share_pct"], "#1/50"),
        ("All Sectors (00)", c23["naics_00"]["ca_p_share_pct"], c23["naics_00"]["other49_med_p_share_pct"], "#5/50"),
    ]
    def ax(v: float) -> float: return ax0 + aw * min(16.0, v) / 16.0
    for xv in (0, 4, 8, 12, 16):
        gx = ax(xv)
        parts.append(f'<line x1="{gx:.1f}" y1="{ay0}" x2="{gx:.1f}" y2="{ay0+ah}" stroke="{GRID}" stroke-width="0.65"/>')
        parts.append(f'<text x="{gx:.1f}" y="{ay0+ah+11}" font-size="6.4" fill="{SLATE}" text-anchor="middle">{xv}%</text>')
    parts.append(f'<line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.9"/>')
    rh = ah / len(secs)
    for i, (lbl, vca, v49, rnk) in enumerate(secs):
        cy = ay0 + (i + 0.5) * rh
        is_c = (i == 0)
        parts.append(f'<text x="{ax0-6}" y="{cy+2.5:.1f}" font-size="6.4" font-weight="{"700" if is_c else "500"}" fill="{VERM if is_c else DARK}" text-anchor="end">{esc(lbl)}</text>')
        parts.append(f'<rect x="{ax0:.1f}" y="{cy-8.5:.1f}" width="{ax(vca)-ax0:.1f}" height="7.5" rx="1.2" fill="{VERM if is_c else NAVY}" opacity="0.88"/>')
        parts.append(f'<rect x="{ax0:.1f}" y="{cy+1.0:.1f}" width="{ax(v49)-ax0:.1f}" height="7.5" rx="1.2" fill="#94A3B8" opacity="0.72"/>')
        parts.append(f'<text x="{ax(vca)+3:.1f}" y="{cy-2.6:.1f}" font-size="5.6" font-weight="700" fill="{VERM if is_c else NAVY}">{vca:.2f}% ({rnk})</text>')
        parts.append(f'<text x="{ax(v49)+3:.1f}" y="{cy+7.0:.1f}" font-size="5.4" fill="{SLATE}">{v49:.2f}%</text>')
    parts.append(f'<text x="{ax0+aw/2:.1f}" y="{ay0+ah+24}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle">Partnership / LLC Share of Employer Establishments (CBP 2023)</text>')
    parts.append(f'<rect x="20" y="{h-16}" width="7" height="7" rx="1" fill="{VERM}"/><text x="30" y="{h-10}" font-size="6.0" fill="{DARK}">CA Constr. (2.63%, #1/50)</text>')
    parts.append(f'<rect x="148" y="{h-16}" width="7" height="7" rx="1" fill="{NAVY}"/><text x="158" y="{h-10}" font-size="6.0" fill="{DARK}">CA Benchmarks</text>')
    parts.append(f'<rect x="234" y="{h-16}" width="7" height="7" rx="1" fill="#94A3B8"/><text x="244" y="{h-10}" font-size="6.0" fill="{SLATE}">49-State Median</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: Complete 2010-2023 Longitudinal Trajectories INCLUDING Retail (44-45)!
    parts.append(f'<text x="354" y="18" font-size="10.0" font-weight="700" fill="{DARK}">b   Longitudinal Trajectories (2010–2023, All 3 Sectors)</text>')
    parts.append(f'<text x="366" y="31" font-size="6.9" fill="{MUTED}">CA minus Other-49 median log P/Z double-ratio (indexed to 2010–11 = 0): honest ranks</text>')

    bx0, by0, bw, bh = 394, 48, 270, 218
    yrs = [2010, 2011, 2012, 2014, 2016, 2019, 2021, 2023]
    def bx(yr: int) -> float: return bx0 + bw * (yr - 2009.6) / (2023.4 - 2009.6)
    ymin, ymax = -0.48, 0.18
    def by(v: float) -> float: return by0 + bh * (ymax - max(ymin, min(ymax, v))) / (ymax - ymin)

    for yv in (-0.45, -0.30, -0.15, 0.0, 0.15):
        gy = by(yv)
        is0 = abs(yv) < 1e-6
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{bx0}" y1="{gy:.1f}" x2="{bx0+bw}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.9" if is0 else "0.6"}"{dash}/>')
        parts.append(f'<text x="{bx0-5}" y="{gy+2.4:.1f}" font-size="6.4" fill="{SLATE}" text-anchor="end">{yv:+.2f}</text>')
    parts.append(f'<line x1="{bx(2012):.1f}" y1="{by0}" x2="{bx(2012):.1f}" y2="{by0+bh}" stroke="{VERM}" stroke-width="1.1" stroke-dasharray="3.5,2"/>')
    parts.append(f'<text x="{bx(2012)+4:.1f}" y="{by0+11}" font-size="5.8" font-weight="700" fill="{VERM}">SB 392 (2012: Ban → $100k)</text>')
    parts.append(f'<line x1="{bx0}" y1="{by0+bh}" x2="{bx0+bw}" y2="{by0+bh}" stroke="{DARK}" stroke-width="0.9"/>')
    parts.append(f'<line x1="{bx0}" y1="{by0}" x2="{bx0}" y2="{by0+bh}" stroke="{DARK}" stroke-width="0.9"/>')

    import math
    series_cfg = [
        ("vs Auto Dealers (4411)", "dr_238_over_4411_ca", "dr_238_over_4411_oth49_med", VERM, f"#7/50, p={tr['vs_naics_4411']['exact_one_sided_p_lowest']:.2f}", bx(2020.8), by(-0.34)),
        ("vs Wholesale (42)", "dr_238_over_42_ca", "dr_238_over_42_oth49_med", NAVY, f"#19/51, p={tr['vs_naics_42']['exact_one_sided_p_lowest']:.2f}", bx(2023.1), by(-0.145)),
        ("vs Retail (44–45)", "dr_238_over_44_45_ca", "dr_238_over_44_45_oth49_med", TEAL, f"#33/51, p={tr['vs_naics_44-45']['exact_one_sided_p_lowest']:.2f}", bx(2023.1), by(0.145)),
    ]
    for lbl, k_ca, k_49, col, rnk_lbl, lx, ly in series_cfg:
        raw_d = [math.log(ls[str(y)][k_ca]) - math.log(ls[str(y)][k_49]) for y in yrs]
        base0 = 0.5 * (raw_d[0] + raw_d[1])
        pts = [(bx(y), by(d - base0)) for y, d in zip(yrs, raw_d)]
        parts.append(poly_svg(pts, col, "2.1"))
        for px_, py_ in pts:
            parts.append(f'<circle cx="{px_:.1f}" cy="{py_:.1f}" r="2.6" fill="{col}"/>')
        parts.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="5.6" font-weight="700" fill="{col}" text-anchor="end" paint-order="stroke" stroke="#FFFFFF" stroke-width="2.4">{lbl.replace("vs ", "")}: {raw_d[-1]-base0:+.2f} ({rnk_lbl})</text>')

    for y in (2010, 2012, 2014, 2016, 2019, 2021, 2023):
        parts.append(f'<text x="{bx(y):.1f}" y="{by0+bh+11}" font-size="6.3" fill="{SLATE}" text-anchor="middle">{y}</text>')
    parts.append(f'<text x="357" y="{by0+bh/2:.1f}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 357 {by0+bh/2:.1f})">Log DDD vs. 2010–11 Baseline</text>')
    parts.append(f'<text x="{bx0+bw/2:.1f}" y="{by0+bh+24}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle">Census County Business Patterns Year (2010–2023)</text>')
    parts.append(f'<text x="354" y="{h-10}" font-size="5.8" fill="{MUTED}">Steady-state lock-in: 2012 lifted an absolute LLC ban into a $100k hurdle (Retail +0.046).</text>')
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# FIGURE 3: Zero-Hardcode Auto-Dealer Inverse Break-Even Frontier & Crowding Out
# ---------------------------------------------------------------------------
def build_fig3(m: dict) -> str:
    w, h = 680, 344
    df = m["paper_a_b_gold_standard_upgrades"]["sufficient_statistics_welfare_frontier"]["dealer_zero_hardcode_inverse_breakeven_frontier"]
    gmap = {(r["lambda_tax"], r["c_cap_bps"], r["rho_insolv"]): r for r in df["grid"]}
    ad = m["module6_wa_li_micro_admin_and_welfare"]["structural_welfare_calibration"]["auto_dealer_shared_cap_fiscal_rent_audit"]

    parts: List[str] = []
    # Panel a: Zero-Hardcode Inverse Break-Even Tax Frontier Omega*_tax across c_cap (5-25 bps)
    parts.append(f'<text x="12" y="18" font-size="10.0" font-weight="700" fill="{DARK}">a   Zero-Hardcode Break-Even Tax Frontier (Ω*_tax)</text>')
    parts.append(f'<text x="24" y="31" font-size="6.9" fill="{MUTED}">Break-even annual sales-tax risk ($/dealer-yr) for $50k bond (λ_tax = 1.30)</text>')

    ax0, ay0, aw, ah = 52, 48, 274, 218
    bpss = [5, 10, 15, 25]
    def ax(b: float) -> float: return ax0 + aw * (b - 3.5) / (26.5 - 3.5)
    ymax = 1350.0
    def ay(v: float) -> float: return ay0 + ah * (ymax - max(0.0, min(ymax, v))) / ymax

    for yv in (0, 300, 600, 900, 1200):
        gy = ay(yv)
        parts.append(f'<line x1="{ax0}" y1="{gy:.1f}" x2="{ax0+aw}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="0.65"/>')
        parts.append(f'<text x="{ax0-5}" y="{gy+2.4:.1f}" font-size="6.4" fill="{SLATE}" text-anchor="end">${yv:,}</text>')
    for b in bpss:
        gx = ax(b)
        parts.append(f'<line x1="{gx:.1f}" y1="{ay0}" x2="{gx:.1f}" y2="{ay0+ah}" stroke="{GRID}" stroke-width="0.5"/>')
        parts.append(f'<text x="{gx:.1f}" y="{ay0+ah+11}" font-size="6.5" font-weight="600" fill="{DARK}" text-anchor="middle">{b} bps</text>')
    parts.append(f'<line x1="{ax0}" y1="{ay0+ah}" x2="{ax0+aw}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.9"/>')
    parts.append(f'<line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.9"/>')

    curves = [
        ("Paper, δ=0%", [gmap[(1.30, b, 1.0)]["omega_tax_star_paper_d0_usd"] for b in bpss], VERM, "3,2"),
        ("API, δ=0%", [gmap[(1.30, b, 1.0)]["omega_tax_star_api_d0_usd"] for b in bpss], OCHRE, "3,2"),
        ("Paper, δ=5%", [gmap[(1.30, b, 1.0)]["omega_tax_star_paper_d5_usd"] for b in bpss], NAVY, ""),
        ("API, δ=5%", [gmap[(1.30, b, 1.0)]["omega_tax_star_api_d5_usd"] for b in bpss], TEAL, ""),
    ]
    for lbl, vals, col, dash in curves:
        pts = [(ax(b), ay(v)) for b, v in zip(bpss, vals)]
        parts.append(poly_svg(pts, col, "2.0", dash))
        for (px_, py_), v in zip(pts, vals):
            parts.append(f'<circle cx="{px_:.1f}" cy="{py_:.1f}" r="2.7" fill="{col}"/>')
        lx, ly = pts[-1]
        dy = -8 if "Paper, δ=0%" in lbl else (-8 if "API, δ=0%" in lbl else (12 if "API, δ=5%" in lbl else 12))
        parts.append(f'<text x="{lx-2:.1f}" y="{ly+dy:.1f}" font-size="5.7" font-weight="700" fill="{col}" text-anchor="end" paint-order="stroke" stroke="#FFFFFF" stroke-width="2.4">{lbl}: ${vals[-1]:,.0f}</text>')
    # Also label 5 bps anchors cleanly
    parts.append(f'<text x="{ax(5)+5:.1f}" y="{ay(gmap[(1.30, 5, 1.0)]["omega_tax_star_api_d5_usd"])+10:.1f}" font-size="5.7" font-weight="700" fill="{TEAL}">$134</text>')
    parts.append(f'<text x="{ax(5)+4:.1f}" y="{ay(gmap[(1.30, 5, 1.0)]["omega_tax_star_paper_d5_usd"])-7:.1f}" font-size="5.7" font-weight="700" fill="{NAVY}">$329</text>')

    parts.append(f'<text x="14" y="{ay0+ah/2:.1f}" font-size="6.9" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 14 {ay0+ah/2:.1f})">Break-Even Tax Risk Ω*_tax ($/dealer-yr)</text>')
    parts.append(f'<text x="{ax0+aw/2:.1f}" y="{ay0+ah+24}" font-size="6.9" font-weight="600" fill="{DARK}" text-anchor="middle">Private Surety Marginal Capital Cost c_cap (bps/yr)</text>')
    parts.append(f'<text x="14" y="{h-10}" font-size="5.8" fill="{MUTED}">No hardcoded tax assumption: bond breaks even iff true unremitted tax risk exceeds Ω*_tax.</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: Multi-Obligee Shared-Cap Crowding Out & Audited CA CMVRC Comparison
    parts.append(f'<text x="354" y="18" font-size="10.0" font-weight="700" fill="{DARK}">b   Shared-Cap Crowding Out &amp; Dealer Recovery Funds</text>')
    parts.append(f'<text x="366" y="31" font-size="6.9" fill="{MUTED}">CVC § 11711 multi-obligee insolvency crowding out vs. audited CA CMVRC payouts</text>')

    # Top half: Stacked bar of $50k shared cap exhaustion vs Segregated Architecture
    sx0, sy0, sw = 368, 56, 294
    parts.append(f'<text x="{sx0}" y="{sy0-4}" font-size="6.8" font-weight="700" fill="{DARK}">Shared $50,000 Multi-Obligee Cap Under Joint Dealer Insolvency (ρ = 1.0)</text>')
    w_cr = sw * 0.66
    w_rm = sw * 0.34
    parts.append(f'<rect x="{sx0}" y="{sy0+4}" width="{w_cr:.1f}" height="28" rx="2.5" fill="{VERM}" opacity="0.86"/>')
    parts.append(f'<rect x="{sx0+w_cr+2:.1f}" y="{sy0+4}" width="{w_rm-2:.1f}" height="28" rx="2.5" fill="{TEAL}" opacity="0.86"/>')
    parts.append(f'<text x="{sx0+w_cr/2:.1f}" y="{sy0+16}" font-size="6.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">66.0% Crowded Out</text>')
    parts.append(f'<text x="{sx0+w_cr/2:.1f}" y="{sy0+26}" font-size="5.6" fill="#FFFFFF" text-anchor="middle">Tax Authorities + Floorplan Lenders</text>')
    parts.append(f'<text x="{sx0+w_cr+w_rm/2:.1f}" y="{sy0+16}" font-size="6.3" font-weight="700" fill="#FFFFFF" text-anchor="middle">34.0% Left</text>')
    parts.append(f'<text x="{sx0+w_cr+w_rm/2:.1f}" y="{sy0+26}" font-size="5.4" fill="#FFFFFF" text-anchor="middle">Retail Buyers</text>')

    # Bottom half: Horizontal comparison of Audited Consumer Exposure vs Break-Even Hurdles
    by1, bh1 = 128, 138
    bx1, bw1 = 468, 176
    parts.append(f'<text x="354" y="{by1-8}" font-size="6.8" font-weight="700" fill="{DARK}">Audited Consumer Exposure vs. $50k Bond Break-Even (λ_tax=1.30)</text>')
    rows = [
        ("CA CMVRC Paid Risk", ad["pure_consumer_exposure_paid_usd_yr"], TEAL, "$110/yr"),
        ("CA CMVRC Filed Upper", ad["pure_consumer_exposure_filed_usd_yr"], OCHRE, "$274/yr"),
        ("Break-Even API (10 bps)", gmap[(1.30, 10, 1.0)]["omega_tax_star_api_d5_usd"], NAVY, "$273/yr"),
        ("Break-Even Paper (10 bps)", gmap[(1.30, 10, 1.0)]["omega_tax_star_paper_d5_usd"], PURPLE, "$468/yr"),
        ("Break-Even Paper (25 bps)", gmap[(1.30, 25, 1.0)]["omega_tax_star_paper_d5_usd"], VERM, "$886/yr"),
    ]
    def bx_r(v: float) -> float: return bx1 + bw1 * min(950.0, v) / 950.0
    for xv in (0, 300, 600, 900):
        gx = bx_r(xv)
        parts.append(f'<line x1="{gx:.1f}" y1="{by1}" x2="{gx:.1f}" y2="{by1+bh1}" stroke="{GRID}" stroke-width="0.6"/>')
        parts.append(f'<text x="{gx:.1f}" y="{by1+bh1+11}" font-size="6.1" fill="{SLATE}" text-anchor="middle">${xv}</text>')
    parts.append(f'<line x1="{bx1}" y1="{by1}" x2="{bx1}" y2="{by1+bh1}" stroke="{DARK}" stroke-width="0.85"/>')
    rh1 = bh1 / len(rows)
    for i, (lbl, val, col, tag) in enumerate(rows):
        cy = by1 + (i + 0.5) * rh1
        parts.append(f'<text x="{bx1-5}" y="{cy+2.4:.1f}" font-size="6.1" font-weight="600" fill="{DARK}" text-anchor="end">{esc(lbl)}</text>')
        parts.append(f'<rect x="{bx1:.1f}" y="{cy-6.5:.1f}" width="{max(2.0, bx_r(val)-bx1):.1f}" height="13.0" rx="1.6" fill="{col}" opacity="0.86"/>')
        parts.append(f'<text x="674" y="{cy+2.4:.1f}" font-size="5.9" font-weight="700" fill="{col}" text-anchor="end">{tag}</text>')

    parts.append(f'<text x="{bx1+bw1/2:.1f}" y="{by1+bh1+24}" font-size="6.7" font-weight="600" fill="{DARK}" text-anchor="middle">Annual Dollars per Licensed Dealer ($/yr)</text>')
    parts.append(f'<text x="354" y="{h-10}" font-size="5.8" fill="{MUTED}">Policy reform: decouple consumer recovery funds from state tax &amp; floorplan liens.</text>')
    return svg_wrap(w, h, "\n".join(parts))


def main() -> None:
    m = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    for stem, builder in [
        ("fig1_shavell_50state_and_fisher", build_fig1),
        ("fig2_ca_100k_llc_lockin_all3_sectors", build_fig2),
        ("fig3_dealer_inverse_breakeven_frontier", build_fig3),
    ]:
        render_triplet(stem, builder(m))


if __name__ == "__main__":
    main()
