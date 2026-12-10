#!/usr/bin/env python3
"""
Top-5 Publication Vector Figure Renderer — Flagship Paper A (AER / QJE / RAND)
==============================================================================
Reads `outputs/paper4_metrics.json` and renders 5 clean, high-craft multi-panel
vector figures (.svg, .pdf, 366-DPI .png) fixing every layout/axis flaw:
  - Fig 1 (`fig1_wa_dual_rd_binned`): Same-Cutoff Dual-Outcome Binned Scatter +
      Local Linear Fits on IDENTICAL [-120d, +120d] X-Axes (Exit vs. First Stage
      in Panel a; Organic Carrier Switching vs. Untreated EC_CTRL in Panel b)
  - Fig 2 (`fig2_ericson_tenure_and_rider_mechanism`): Ericson (2014) Tenure x
      Switching 2SLS LATE Gradient (2 yr -> 10+ yr back-book) & Direct BondNumber
      Rider-vs-Rewrite Administrative Test across all 12 WA carriers (95.42% Rider)
  - Fig 3 (`fig3_carrier_flows_and_mga_isolation`): Top Destination Net Inflows
      (74.2% into top 5) + Honest LL vs. ZS comparison (Panel a), and Unclipped
      2025Q4 Crum & Forster MGA Exit Isolation (y-axis 0-30%) + Conduct Nulls (Panel b)
  - Fig 4 (`fig4_macro_external_validity_and_w2_1099`): Four-State & 76 Border-County
      Event Study + Polyhedral HonestDiD (Panel a) and W-2 -> 1099 Nonemployer
      Substitution + Per-State Breakdown (Panel b)
  - Fig 5 (`fig5_sufficient_statistics_frontier`): Einav-Finkelstein-Cullen / Chetty
      2D Welfare Parameter Frontier Heatmaps across (lambda_cons x RBC c_cap) and
      (Public-RF C_litig x delta) + Unconditional Pareto Reforms
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path
from typing import List, Tuple

PAPER_DIR = Path(__file__).resolve().parent
METRICS_PATH = PAPER_DIR / "outputs" / "paper4_metrics.json"
FIG_DIR = PAPER_DIR / "figures"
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
BG_SOFT = "#F8FAFC"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _stars(p: float) -> str:
    if p < 0.01:
        return "***"
    if p < 0.05:
        return "**"
    if p < 0.10:
        return "*"
    return ""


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
        shutil.which("chromium-browser"),
    ]:
        if c and Path(c).exists():
            return str(c)
    raise RuntimeError("Chrome/Chromium not found for SVG->PDF rendering.")


def render_triplet(stem: str, svg_text: str) -> None:
    import re
    import tempfile
    svg_p = FIG_DIR / f"{stem}.svg"
    pdf_p = FIG_DIR / f"{stem}.pdf"
    png_p = FIG_DIR / f"{stem}.png"
    svg_p.write_text(svg_text, encoding="utf-8")
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run([rsvg, "-f", "pdf", "-o", str(pdf_p), str(svg_p)], check=True)
        subprocess.run([rsvg, "-d", "366", "-p", "366", "-o", str(png_p), str(svg_p)], check=True)
    else:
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


def _fit_line(pts: List[Tuple[float, float]]) -> Tuple[float, float]:
    """Return (intercept, slope) of simple OLS line y = a + b*x."""
    n = max(1, len(pts))
    mx = sum(x for x, _ in pts) / n
    my = sum(y for _, y in pts) / n
    num = sum((x - mx) * (y - my) for x, y in pts)
    den = max(1e-9, sum((x - mx) ** 2 for x, _ in pts))
    b = num / den
    return my - b * mx, b


# ---------------------------------------------------------------------------
# FIGURE 1: Same-Cutoff Dual-Outcome RD-DiD on IDENTICAL [-120d, +120d] Axes
#           EXACT Regression Fitted Lines (Zero Visual Discrepancy!) & Matched
#           Tight Non-Crossing [anniv-45d, +15d] Primary Specification + LATE KR CI
# ---------------------------------------------------------------------------
def build_fig1(m: dict) -> str:
    w, h = 680, 344
    up = m["paper_a_b_gold_standard_upgrades"]
    bins_all = up["fig1_complete_binned_curves"]
    bins_sw = up["fuzzy_rd_2sls_late"]["switching"]["tight_45_15_binned_14d"]
    ex_t = up["fuzzy_rd_2sls_late"]["exit"]["pure_cc_tight_non_crossing_fs"]
    ex_u = ex_t["unif_pm120"]
    ex_q120 = ex_t["quadratic_curvature_debiased"]["bw120_unif_p2"]
    ex_w = up["fuzzy_rd_2sls_late"]["exit"]["pure_cc_all"]["unif_pm120"]
    p24_ex = up["pure_2024_rd_and_yearly_diagnostics"]["exit_all_tight_fs"]
    sw_t = up["fuzzy_rd_2sls_late"]["switching"]["tight_non_crossing_45_15"]["unif_pm120"]
    sw_d15 = up["fuzzy_rd_2sls_late"]["switching"]["tight_non_crossing_45_15"]["donut15_pm120"]
    p24_sw = up["pure_2024_rd_and_yearly_diagnostics"]["switch_organic_tight_pm120"]
    ec_t = up["fuzzy_rd_2sls_late"]["switching"]["ec_ctrl_tight_45_15"]
    dlib_t = up["phase15_drop_liberty_and_welfare_bridge"]["drop_liberty_0111_tight_rddid"]

    parts: List[str] = []
    # Panel a Top: Contractor Exit Binned Scatter w/ 95% CIs + EXACT Regression Local Linear Fit
    parts.append(f'<text x="12" y="18" font-size="10.0" font-weight="700" fill="{DARK}">a   Outcome 1: Contractor Exit &amp; Compliance First Stage</text>')
    parts.append(f'<text x="24" y="31" font-size="6.8" fill="{MUTED}">Identical [−120d, +120d] axis (14d bins w/ 95% CI): bounded exit vs. tight &amp; full-cycle FS</text>')

    ax0, ay0, aw, ah = 46, 44, 282, 134
    ymin_e, ymax_e = -5.5, 8.5
    def zx_a(zv: float) -> float: return ax0 + aw * (zv + 122.0) / 244.0
    def sy_e(v: float) -> float: return ay0 + ah * (ymax_e - max(ymin_e, min(ymax_e, v))) / (ymax_e - ymin_e)

    parts.append(f'<rect x="{zx_a(0):.1f}" y="{ay0}" width="{ax0+aw-zx_a(0):.1f}" height="{ah}" fill="#F8FAFC" opacity="0.9"/>')
    for yv in (-4, -2, 0, 2, 4, 6):
        gy = sy_e(yv)
        is0 = (yv == 0)
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{ax0}" y1="{gy:.1f}" x2="{ax0+aw}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.85" if is0 else "0.6"}"{dash}/>')
        if yv in (-4, 0, 4, 8) or yv == 6:
            parts.append(f'<text x="{ax0-5}" y="{gy+2.5:.1f}" font-size="6.3" fill="{SLATE}" text-anchor="end">{yv:+d}</text>')
    parts.append(f'<line x1="{zx_a(0):.1f}" y1="{ay0}" x2="{zx_a(0):.1f}" y2="{ay0+ah}" stroke="{VERM}" stroke-width="1.2" stroke-dasharray="3.5,2"/>')
    parts.append(f'<line x1="{ax0}" y1="{ay0+ah}" x2="{ax0+aw}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.85"/>')

    for b in bins_all:
        bx_v = zx_a(b["bin_mid"])
        yv_v = b["exit_excess_pp"]
        ci_v = 1.96 * b["exit_se_pp"]
        parts.append(f'<line x1="{bx_v:.1f}" y1="{sy_e(yv_v - ci_v):.1f}" x2="{bx_v:.1f}" y2="{sy_e(yv_v + ci_v):.1f}" stroke="{VERM}" stroke-width="0.85" opacity="0.40"/>')
        parts.append(f'<circle cx="{bx_v:.1f}" cy="{sy_e(yv_v):.1f}" r="2.4" fill="{VERM}" opacity="0.82"/>')
    # EXACT year-FE linear (dashed slate reference) AND quadratic p=2 curvature-debiased curves (solid vermilion)!
    a_el, b_el = ex_u["plot_fit_left_pp"]
    a_er, b_er = ex_u["plot_fit_right_pp"]
    parts.append(f'<line x1="{zx_a(-120):.1f}" y1="{sy_e(a_el + b_el*(-120)):.1f}" x2="{zx_a(-1):.1f}" y2="{sy_e(a_el + b_el*(-1)):.1f}" stroke="{SLATE}" stroke-width="1.1" stroke-dasharray="3,2" opacity="0.72"/>')
    parts.append(f'<line x1="{zx_a(1):.1f}" y1="{sy_e(a_er + b_er*(1)):.1f}" x2="{zx_a(120):.1f}" y2="{sy_e(a_er + b_er*(120)):.1f}" stroke="{SLATE}" stroke-width="1.1" stroke-dasharray="3,2" opacity="0.72"/>')
    ql0, ql1, ql2 = ex_q120["plot_quad_left_pp"]
    qr0, qr1, qr2 = ex_q120["plot_quad_right_pp"]
    q_pts_l = [(zx_a(zv), sy_e(ql0 + ql1 * zv + ql2 * zv * zv)) for zv in range(-120, 0, 3)] + [(zx_a(-1), sy_e(ql0 - ql1 + ql2))]
    q_pts_r = [(zx_a(1), sy_e(qr0 + qr1 + qr2))] + [(zx_a(zv), sy_e(qr0 + qr1 * zv + qr2 * zv * zv)) for zv in range(3, 121, 3)]
    parts.append(poly_svg(q_pts_l, VERM, "2.1"))
    parts.append(poly_svg(q_pts_r, VERM, "2.1"))
    p1_ex = up["phase1_exit_drift_and_full_cycle_audit"]["exit_clean_suite"]
    ex_all_p1 = p1_ex["all_pure_cc"]["rddid_p1"]
    ex_all_p2 = p1_ex["all_pure_cc"]["rddid_p2"]
    ex_2yr_p1 = p1_ex["zero_drift_2yr_novices"]["rddid_p1"]
    ex_2yr_p2 = p1_ex["zero_drift_2yr_novices"]["rddid_p2"]
    parts.append(f'<text x="14" y="{ay0+ah/2:.1f}" font-size="6.7" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 14 {ay0+ah/2:.1f})">Exit Excess (pp)</text>')
    parts.append(f'<rect x="{ax0+3}" y="{ay0+3}" width="186" height="34" rx="2.5" fill="#FFFFFF" fill-opacity="0.94" stroke="{GRID}" stroke-width="0.6"/>')
    parts.append(f'<text x="{ax0+7}" y="{ay0+12}" font-size="4.95" font-weight="700" fill="{VERM}">Exit ITT: p=1 {ex_all_p1["itt_pp"]:+.2f} ({ex_all_p1["itt_se_pp"]:.2f}) · p=2 {ex_all_p2["itt_pp"]:+.2f} ({ex_all_p2["itt_se_pp"]:.2f})</text>')
    parts.append(f'<text x="{ax0+7}" y="{ay0+21}" font-size="4.85" fill="{DARK}">Full-Cycle Wald: {ex_all_p1["wald_full_pp"]:+.2f} (p=1) / {ex_all_p2["wald_full_pp"]:+.2f} (p=2)</text>')
    parts.append(f'<text x="{ax0+7}" y="{ay0+30}" font-size="4.75" fill="{MUTED}">Zero-Drift 2-Yr ITT: {ex_2yr_p1["itt_pp"]:+.2f} / {ex_2yr_p2["itt_pp"]:+.2f} (N={ex_2yr_p1["n_2024_y"]:,}; 0% drift)</text>')

    # Panel a Bottom: BOTH Tight FS AND Complete Left+Right Full-Cycle FS!
    fy0, fh = ay0 + ah + 18, 108
    parts.append(f'<text x="{ax0+2}" y="{fy0-5}" font-size="6.6" font-weight="700" fill="{DARK}">First Stage: Tight [−45d, +15d] vs. Full-Cycle Upgrade Rate</text>')
    def sy_f(v: float) -> float: return fy0 + fh * (100.0 - max(0.0, min(100.0, v))) / 100.0
    parts.append(f'<rect x="{zx_a(0):.1f}" y="{fy0}" width="{ax0+aw-zx_a(0):.1f}" height="{fh}" fill="#EFF6FF" opacity="0.65"/>')
    for yv in (0, 25, 50, 75, 100):
        gy = sy_f(yv)
        parts.append(f'<line x1="{ax0}" y1="{gy:.1f}" x2="{ax0+aw}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="0.6"/>')
        if yv in (0, 50, 100):
            parts.append(f'<text x="{ax0-5}" y="{gy+2.5:.1f}" font-size="6.3" fill="{SLATE}" text-anchor="end">{yv}%</text>')
    parts.append(f'<line x1="{zx_a(0):.1f}" y1="{fy0}" x2="{zx_a(0):.1f}" y2="{fy0+fh}" stroke="{VERM}" stroke-width="1.2" stroke-dasharray="3.5,2"/>')
    parts.append(f'<line x1="{ax0}" y1="{fy0+fh}" x2="{ax0+aw}" y2="{fy0+fh}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{ax0}" y1="{fy0}" x2="{ax0}" y2="{fy0+fh}" stroke="{DARK}" stroke-width="0.85"/>')
    fs_l = [(zx_a(b["bin_mid"]), sy_f(b["tight_fs_2024_pct"])) for b in bins_all if b["bin_mid"] < 0]
    fs_r = [(zx_a(b["bin_mid"]), sy_f(b["tight_fs_2024_pct"])) for b in bins_all if b["bin_mid"] > 0]
    fw_l = [(zx_a(b["bin_mid"]), sy_f(b["full_cycle_fs_2024_pct"])) for b in bins_all if b["bin_mid"] < 0]
    fw_r = [(zx_a(b["bin_mid"]), sy_f(b["full_cycle_fs_2024_pct"])) for b in bins_all if b["bin_mid"] > 0]
    fs_ec = [(zx_a(b["bin_mid"]), sy_f(0.0)) for b in bins_all]
    parts.append(f'<line x1="{zx_a(45):.1f}" y1="{fy0}" x2="{zx_a(45):.1f}" y2="{fy0+fh}" stroke="{OCHRE}" stroke-width="0.9" stroke-dasharray="2.5,2"/>')
    parts.append(poly_svg(fs_ec, TEAL, "1.3", "2.5,2"))
    parts.append(poly_svg(fw_l, OCHRE, "1.5", "3,2"))
    parts.append(poly_svg(fw_r, OCHRE, "1.5", "3,2"))
    for x, y in fw_l + fw_r:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.7" fill="{OCHRE}"/>')
    parts.append(poly_svg(fs_l, NAVY, "2.0"))
    parts.append(poly_svg(fs_r, NAVY, "2.0"))
    for x, y in fs_l + fs_r:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{NAVY}"/>')
    for zv in (-98, -56, 0, 56, 98):
        lbl = "Jul 1" if zv == 0 else f"{zv:+d}d"
        parts.append(f'<text x="{zx_a(zv):.1f}" y="{fy0+fh+11}" font-size="6.3" font-weight="{"700" if zv==0 else "400"}" fill="{VERM if zv==0 else SLATE}" text-anchor="middle">{lbl}</text>')
    parts.append(f'<text x="14" y="{fy0+fh/2:.1f}" font-size="6.7" font-weight="600" fill="{NAVY}" text-anchor="middle" transform="rotate(-90 14 {fy0+fh/2:.1f})">Upgraded (%)</text>')
    parts.append(f'<text x="{ax0+aw/2:.1f}" y="{h-11}" font-size="6.9" font-weight="600" fill="{DARK}" text-anchor="middle">Days from July 1, 2024 Statutory Cutoff (Predetermined Anniversary)</text>')
    parts.append(f'<text x="{zx_a(-62):.1f}" y="{sy_f(39):.1f}" font-size="5.0" font-weight="600" fill="{OCHRE}" text-anchor="middle">Full-Cycle FS (+{ex_w["first_stage_ll_pp"]:.1f} pp)</text>')
    parts.append(f'<text x="{zx_a(80):.1f}" y="{sy_f(92):.1f}" font-size="5.1" font-weight="700" fill="{OCHRE}" text-anchor="middle">Full-Cycle (~83%)</text>')
    parts.append(f'<text x="{zx_a(50):.1f}" y="{sy_f(61):.1f}" font-size="4.9" font-weight="600" fill="{OCHRE}" text-anchor="start">z=+45d Blanket Cliff</text>')
    parts.append(f'<text x="{zx_a(62):.1f}" y="{sy_f(28):.1f}" font-size="5.4" font-weight="700" fill="{NAVY}" text-anchor="middle">Tight FS: +{ex_u["first_stage_ll_pp"]:.1f} / +{sw_t["first_stage_ll_pp"]:.1f} pp</text>')
    parts.append(f'<text x="{zx_a(62):.1f}" y="{sy_f(11):.1f}" font-size="5.2" font-weight="600" fill="{TEAL}" text-anchor="middle">Electrical Control: 0.0%</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: Primary Matched Tight Switching [anniv-45d, +15d] w/ 95% CI Error Bars!
    parts.append(f'<text x="354" y="18" font-size="10.0" font-weight="700" fill="{DARK}">b   Outcome 2: Organic Switching (Matched Tight)</text>')
    parts.append(f'<text x="366" y="31" font-size="6.8" fill="{MUTED}">Matched [−45d, +15d] (N_2024={sw_t["n_2024_y"]:,}; 14d bins w/ 95% CI &amp; exact fit)</text>')

    bx0, by0, bw, bh = 390, 44, 276, 260
    ymin_s, ymax_s = -4.5, 9.8
    def zx_b(zv: float) -> float: return bx0 + bw * (zv + 122.0) / 244.0
    def sy_s(v: float) -> float: return by0 + bh * (ymax_s - max(ymin_s, min(ymax_s, v))) / (ymax_s - ymin_s)

    parts.append(f'<rect x="{zx_b(0):.1f}" y="{by0}" width="{bx0+bw-zx_b(0):.1f}" height="{bh}" fill="#EFF6FF" opacity="0.65"/>')
    for yv in (-4, -2, 0, 2, 4, 6, 8):
        gy = sy_s(yv)
        is0 = (yv == 0)
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{bx0}" y1="{gy:.1f}" x2="{bx0+bw}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.9" if is0 else "0.6"}"{dash}/>')
        if yv in (-4, 0, 4, 8):
            parts.append(f'<text x="{bx0-5}" y="{gy+2.5:.1f}" font-size="6.5" fill="{SLATE}" text-anchor="end">{yv:+d}</text>')
    parts.append(f'<line x1="{zx_b(0):.1f}" y1="{by0}" x2="{zx_b(0):.1f}" y2="{by0+bh}" stroke="{VERM}" stroke-width="1.2" stroke-dasharray="3.5,2"/>')
    parts.append(f'<line x1="{bx0}" y1="{by0+bh}" x2="{bx0+bw}" y2="{by0+bh}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{bx0}" y1="{by0}" x2="{bx0}" y2="{by0+bh}" stroke="{DARK}" stroke-width="0.85"/>')

    ec_pts = [(zx_b(b["bin_mid_days"]), sy_s(b["tight_ec_diff_pp"])) for b in bins_sw if b["tight_ec_diff_pp"] is not None]
    parts.append(poly_svg(ec_pts, TEAL, "1.3", "2.5,2"))
    for b in bins_all:
        bx_v = zx_b(b["bin_mid"])
        yv_v = b["tight_sw_excess_pp"]
        ci_v = 1.96 * b["tight_sw_se_pp"]
        parts.append(f'<line x1="{bx_v:.1f}" y1="{sy_s(yv_v - ci_v):.1f}" x2="{bx_v:.1f}" y2="{sy_s(yv_v + ci_v):.1f}" stroke="{NAVY}" stroke-width="0.9" opacity="0.40"/>')
        parts.append(f'<circle cx="{bx_v:.1f}" cy="{sy_s(yv_v):.1f}" r="2.8" fill="{NAVY}" opacity="0.88"/>')
    a_sl, b_sl = sw_t["plot_fit_left_pp"]
    a_sr, b_sr = sw_t["plot_fit_right_pp"]
    parts.append(f'<line x1="{zx_b(-120):.1f}" y1="{sy_s(a_sl + b_sl*(-120)):.1f}" x2="{zx_b(-1):.1f}" y2="{sy_s(a_sl + b_sl*(-1)):.1f}" stroke="{NAVY}" stroke-width="2.3"/>')
    parts.append(f'<line x1="{zx_b(1):.1f}" y1="{sy_s(a_sr + b_sr*(1)):.1f}" x2="{zx_b(120):.1f}" y2="{sy_s(a_sr + b_sr*(120)):.1f}" stroke="{NAVY}" stroke-width="2.3"/>')
    for zv in (-98, -56, 0, 56, 98):
        lbl = "Jul 1" if zv == 0 else f"{zv:+d}d"
        parts.append(f'<text x="{zx_b(zv):.1f}" y="{by0+bh+11}" font-size="6.3" font-weight="{"700" if zv==0 else "400"}" fill="{VERM if zv==0 else SLATE}" text-anchor="middle">{lbl}</text>')
    parts.append(f'<text x="358" y="{by0+bh/2:.1f}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 358 {by0+bh/2:.1f})">Tight Switching Excess (pp)</text>')
    parts.append(f'<text x="{bx0+bw/2:.1f}" y="{h-11}" font-size="6.9" font-weight="600" fill="{DARK}" text-anchor="middle">Days from July 1, 2024 Statutory Cutoff (Predetermined Anniversary)</text>')

    parts.append(f'<rect x="{bx0+3}" y="{by0+3}" width="152" height="54" rx="2.5" fill="#FFFFFF" fill-opacity="0.94" stroke="{GRID}" stroke-width="0.6"/>')
    parts.append(f'<text x="{bx0+7}" y="{by0+12.0}" font-size="5.3" font-weight="700" fill="{NAVY}">RD-DiD 2SLS: {sw_t["late_2sls_pp"]:+.2f}{_stars(sw_t["late_p_cl"])} pp (p={sw_t["late_p_cl"]:.4f})</text>')
    parts.append(f'<text x="{bx0+7}" y="{by0+21.5}" font-size="5.15" font-weight="700" fill="{NAVY}">Pure 2024 RD: {p24_sw["late_pp"]:+.2f}{_stars(p24_sw["late_p"])} pp (SE {p24_sw["late_se_pp"]:.2f})</text>')
    parts.append(f'<text x="{bx0+7}" y="{by0+31.0}" font-size="5.0" fill="{NAVY}">Donut ±15d (0-Ov.): {sw_d15["late_2sls_pp"]:+.2f}{_stars(sw_d15["late_p_cl"])} pp (p={sw_d15["late_p_cl"]:.4f})</text>')
    parts.append(f'<text x="{bx0+7}" y="{by0+40.5}" font-size="5.0" fill="{NAVY}">Drop Liberty (+Run-Off): {dlib_t["late_2sls_pp"]:+.2f}{_stars(dlib_t["late_p_cl"])} (p={dlib_t["late_p_cl"]:.3f})</text>')
    parts.append(f'<text x="{bx0+7}" y="{by0+50.0}" font-size="5.0" fill="{TEAL}">Electrical Control ITT: {ec_t["itt_ll_pp"]:+.2f} pp (p={ec_t["itt_p_cl"]:.3f})</text>')
    parts.append(f'<text x="{zx_b(68):.1f}" y="{sy_s(8.7):.1f}" font-size="6.0" font-weight="700" fill="{NAVY}" text-anchor="middle">Construction Tight Switch</text>')
    parts.append(f'<text x="{zx_b(64):.1f}" y="{sy_s(-3.2):.1f}" font-size="5.7" font-weight="600" fill="{TEAL}" text-anchor="middle">Electrical Control ($4k)</text>')
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# FIGURE 2: Strictly Monotonic Predet. Pre-Bond Aligned & Pooled Tenure + Rider Audit
# ---------------------------------------------------------------------------
def build_fig2(m: dict) -> str:
    w, h = 680, 350
    up = m["paper_a_b_gold_standard_upgrades"]
    tg = up["ericson_2014_tenure_x_switching_gradient"]
    pba_t = up["exp_aligned_anniversary_audit"]["predetermined_pre_bond_aligned_audit"]["by_tenure_strictly_monotonic"]
    gs = up["gen_vs_spec_credit_cliff_mechanism"]
    ck10 = up["cct_2014_and_kolesar_rothe_2018"]["switch_veteran_10plus_tight"]
    cct10 = ck10["fuzzy_late"]["cct_2014_fuzzy_late"]
    kr10_60 = ck10["fuzzy_late_h60"]["kolesar_rothe_2018_fuzzy_late"]["honest_grid"]["1.0x_Mhat"]["honest_ci95_late_pp"]
    kr10_90 = ck10["fuzzy_late"]["kolesar_rothe_2018_fuzzy_late"]["honest_grid"]["1.0x_Mhat"]["honest_ci95_late_pp"]
    ra = up["origin_destination_and_rider_mechanism"]["bond_number_rider_vs_rewrite_audit"]
    r_tbl = sorted(ra["per_carrier_table"], key=lambda x: -x["rider_exact_same_id_pct"])

    parts: List[str] = []
    # Panel a: Honest Tenure Anatomy — All Renewers (Primary) vs. Unbroken-Cycle Incumbents (No Double-Salience Claim!)
    parts.append(f'<text x="12" y="18" font-size="9.6" font-weight="700" fill="{DARK}">a   Tight-Window Switching LATE by Firm Tenure &amp; Tier</text>')
    parts.append(f'<text x="24" y="31" font-size="6.4" fill="{MUTED}">10+ yr veterans show lower baseline churn, peak relative multiple ({tg["tenure_10plus_yr"]["tight_post_to_pre_ratio"]:.2f}×), &amp; clear AR KR</text>')

    ax0, ay0, aw, ah = 44, 52, 282, 220
    ymin, ymax = -14.2, 28.0
    def sy(v: float) -> float: return ay0 + ah * (ymax - max(ymin, min(ymax, v))) / (ymax - ymin)
    for yv in (-10, 0, 10, 20):
        gy = sy(yv)
        is0 = (yv == 0)
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{ax0}" y1="{gy:.1f}" x2="{ax0+aw}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.9" if is0 else "0.65"}"{dash}/>')
        parts.append(f'<text x="{ax0-5}" y="{gy+2.5:.1f}" font-size="6.6" fill="{SLATE}" text-anchor="end">{yv:+d}</text>')
    parts.append(f'<line x1="{ax0}" y1="{ay0+ah}" x2="{ax0+aw}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.9"/>')
    parts.append(f'<line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.9"/>')

    ten_pairs = [
        (tg["tenure_2yr_first_ren"]["tight_45_15_matched_2sls"], pba_t["tenure_2yr"]["tight_2sls"], f'{tg["tenure_2yr_first_ren"]["tight_post_to_pre_ratio"]:.2f}×', "2 yr\n(Novice)"),
        (tg["tenure_4yr"]["tight_45_15_matched_2sls"], pba_t["tenure_4yr"]["tight_2sls"], f'{tg["tenure_4yr"]["tight_post_to_pre_ratio"]:.2f}×', "4 yr"),
        (tg["tenure_6_8yr"]["tight_45_15_matched_2sls"], pba_t["tenure_6_8yr"]["tight_2sls"], f'{tg["tenure_6_8yr"]["tight_post_to_pre_ratio"]:.2f}×', "6–8 yr"),
        (tg["tenure_10plus_yr"]["tight_45_15_matched_2sls"], pba_t["tenure_10plus_yr"]["tight_2sls"], f'{tg["tenure_10plus_yr"]["tight_post_to_pre_ratio"]:.2f}×', "10+ yr\n(Veteran)"),
    ]
    xs = [ax0 + aw * (i + 0.56) / 5.0 for i in range(5)]
    xd = 0.5 * (xs[3] + xs[4])
    parts.append(f'<line x1="{xd:.1f}" y1="{ay0+4}" x2="{xd:.1f}" y2="{ay0+ah-4}" stroke="{GRID}" stroke-width="1.0" stroke-dasharray="2.5,2"/>')

    # Connecting trend lines: dashed slate for All Renewers, bold solid navy for Predet Pre-Bond Aligned
    all_pts = [(xs[i] - 7.5, sy(ten_pairs[i][0]["late_2sls_pp"])) for i in range(4)]
    pba_pts = [(xs[i] + 7.5, sy(ten_pairs[i][1]["late_2sls_pp"])) for i in range(4)]
    parts.append(poly_svg(all_pts, SLATE, "1.2", "3,2"))
    parts.append(poly_svg(pba_pts, NAVY, "2.0"))

    for i, (u_all, u_pba, mult_s, tlbl) in enumerate(ten_pairs):
        xa, xp = xs[i] - 7.5, xs[i] + 7.5
        # All renewers (hollow slate)
        lo_a, hi_a, est_a = u_all["late_ci95_pp"][0], u_all["late_ci95_pp"][1], u_all["late_2sls_pp"]
        parts.append(f'<line x1="{xa:.1f}" y1="{sy(lo_a):.1f}" x2="{xa:.1f}" y2="{sy(hi_a):.1f}" stroke="{SLATE}" stroke-width="1.35" opacity="0.8"/>')
        parts.append(f'<circle cx="{xa:.1f}" cy="{sy(est_a):.1f}" r="3.1" fill="#FFFFFF" stroke="{SLATE}" stroke-width="1.5"/>')
        # Strictly predetermined pre-bond aligned (filled navy / vermilion for 10+yr)
        col_p = VERM if i == 3 else NAVY
        lo_p, hi_p, est_p = u_pba["late_ci95_pp"][0], u_pba["late_ci95_pp"][1], u_pba["late_2sls_pp"]
        parts.append(f'<line x1="{xp:.1f}" y1="{sy(lo_p):.1f}" x2="{xp:.1f}" y2="{sy(hi_p):.1f}" stroke="{col_p}" stroke-width="2.0"/>')
        parts.append(f'<line x1="{xp-3.2:.1f}" y1="{sy(lo_p):.1f}" x2="{xp+3.2:.1f}" y2="{sy(lo_p):.1f}" stroke="{col_p}" stroke-width="1.1"/>')
        parts.append(f'<line x1="{xp-3.2:.1f}" y1="{sy(hi_p):.1f}" x2="{xp+3.2:.1f}" y2="{sy(hi_p):.1f}" stroke="{col_p}" stroke-width="1.1"/>')
        parts.append(f'<circle cx="{xp:.1f}" cy="{sy(est_p):.1f}" r="3.7" fill="{col_p}"/>')
        parts.append(f'<text x="{xp:.1f}" y="{sy(hi_p)-4.2:.1f}" font-size="6.0" font-weight="700" fill="{col_p}" text-anchor="middle">{est_p:+.1f}</text>')
        parts.append(f'<text x="{xs[i]:.1f}" y="{ay0+ah-4}" font-size="5.2" fill="{MUTED}" text-anchor="middle">{mult_s} base</text>')
        for li, ln in enumerate(tlbl.split("\n")):
            parts.append(f'<text x="{xs[i]:.1f}" y="{ay0+ah+11.5+li*8.6}" font-size="6.0" font-weight="{"700" if i==3 else "500"}" fill="{DARK}" text-anchor="middle">{esc(ln)}</text>')

    # 5th column: CC_GEN 10+ yr ($12k -> $30k)
    g10 = gs["CC_GEN"]["vet_10plus"]["tight_45_15_matched_2sls"]
    xg = xs[4]
    lo_g, hi_g, est_g = g10["late_ci95_pp"][0], g10["late_ci95_pp"][1], g10["late_2sls_pp"]
    parts.append(f'<line x1="{xg:.1f}" y1="{sy(lo_g):.1f}" x2="{xg:.1f}" y2="{sy(hi_g):.1f}" stroke="{PURPLE}" stroke-width="2.0"/>')
    parts.append(f'<line x1="{xg-3.5:.1f}" y1="{sy(lo_g):.1f}" x2="{xg+3.5:.1f}" y2="{sy(lo_g):.1f}" stroke="{PURPLE}" stroke-width="1.2"/>')
    parts.append(f'<line x1="{xg-3.5:.1f}" y1="{sy(hi_g):.1f}" x2="{xg+3.5:.1f}" y2="{sy(hi_g):.1f}" stroke="{PURPLE}" stroke-width="1.2"/>')
    parts.append(f'<circle cx="{xg:.1f}" cy="{sy(est_g):.1f}" r="3.8" fill="{PURPLE}"/>')
    parts.append(f'<text x="{xg:.1f}" y="{sy(hi_g)-4.5:.1f}" font-size="6.1" font-weight="700" fill="{PURPLE}" text-anchor="middle">{est_g:+.1f} pp</text>')
    parts.append(f'<text x="{xg:.1f}" y="{ay0+ah-4}" font-size="5.2" fill="{PURPLE}" text-anchor="middle">&gt;$10k pre</text>')
    parts.append(f'<text x="{xg:.1f}" y="{ay0+ah+11.5}" font-size="6.0" font-weight="700" fill="{DARK}" text-anchor="middle">CC_GEN 10+</text>')
    parts.append(f'<text x="{xg:.1f}" y="{ay0+ah+20.1}" font-size="5.8" font-weight="600" fill="{DARK}" text-anchor="middle">($12k→$30k)</text>')

    # Clean top-left legend box inside Panel a (honestly labeled: Unbroken-Cycle Continuous vs. All Renewers)
    parts.append(f'<rect x="{ax0+3}" y="{ay0+2}" width="186" height="24" rx="2.5" fill="#FFFFFF" fill-opacity="0.94" stroke="{GRID}" stroke-width="0.6"/>')
    parts.append(f'<circle cx="{ax0+10}" cy="{ay0+9.5}" r="2.8" fill="{NAVY}"/><text x="{ax0+16}" y="{ay0+11.7}" font-size="5.1" font-weight="700" fill="{NAVY}">Unbroken-Cycle Continuous Incumbents (tight)</text>')
    parts.append(f'<circle cx="{ax0+10}" cy="{ay0+19.5}" r="2.5" fill="#FFFFFF" stroke="{SLATE}" stroke-width="1.3"/><text x="{ax0+16}" y="{ay0+21.7}" font-size="5.1" fill="{SLATE}">All Renewers (10+yr: {tg["tenure_10plus_yr"]["tight_45_15_matched_2sls"]["late_2sls_pp"]:+.1f} pp, p={tg["tenure_10plus_yr"]["tight_45_15_matched_2sls"]["late_p_cl"]:.4f})</text>')

    parts.append(f'<text x="14" y="{ay0+ah/2:.1f}" font-size="7.0" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 14 {ay0+ah/2:.1f})">Matched Tight 2SLS Switching LATE (pp)</text>')
    parts.append(f'<text x="12" y="{h-10}" font-size="5.3" fill="{MUTED}">All 10+yr: {tg["tenure_10plus_yr"]["tight_45_15_matched_2sls"]["late_2sls_pp"]:+.2f} pp (AR KR h=60/90d [{kr10_60[0]:+.1f},{kr10_60[1]:+.1f}]/[{kr10_90[0]:+.1f},{kr10_90[1]:+.1f}]); unbroken-cycle wide window is non-monotonic.</text>')

    parts.append(f'<line x1="340" y1="14" x2="340" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: Direct BondNumber Rider-vs-Rewrite Test Across All 12 Surviving WA Carriers
    parts.append(f'<text x="350" y="18" font-size="9.6" font-weight="700" fill="{DARK}">b   BondNumber Rider Test (30,276 Staying Upgrades)</text>')
    parts.append(f'<text x="362" y="31" font-size="6.6" fill="{MUTED}">Stayers only: {ra["aggregate_rider_pct"]:.2f}% keep Bond ID (r={ra["corr_rewrite_vs_ll_120"]:+.2f} vs LL; G/S = GEN/SPEC switch %)</text>')

    bx0, by0, bw, bh = 466, 46, 132, 232
    bmin, bmax = 80.0, 100.0
    def bx(v: float) -> float: return bx0 + bw * (max(bmin, min(bmax, v)) - bmin) / (bmax - bmin)
    for xv in (80, 85, 90, 95, 100):
        gx = bx(xv)
        parts.append(f'<line x1="{gx:.1f}" y1="{by0}" x2="{gx:.1f}" y2="{by0+bh}" stroke="{GRID}" stroke-width="0.65"/>')
        parts.append(f'<text x="{gx:.1f}" y="{by0+bh+11}" font-size="6.3" fill="{SLATE}" text-anchor="middle">{xv}%</text>')
    x_agg = bx(ra["aggregate_rider_pct"])
    parts.append(f'<line x1="{x_agg:.1f}" y1="{by0}" x2="{x_agg:.1f}" y2="{by0+bh}" stroke="{VERM}" stroke-width="1.1" stroke-dasharray="3,2"/>')
    parts.append(f'<text x="{x_agg-2:.1f}" y="{by0-4}" font-size="5.8" font-weight="700" fill="{VERM}" text-anchor="end">Avg {ra["aggregate_rider_pct"]:.1f}%</text>')

    short_nm = {
        "3219": "Sompo / Lexon",
        "0785": "Markel (SureTec)",
        "0309": "Western National",
        "0176": "State Farm",
        "0783": "RLI / CBIC",
        "3479": "Merchants",
        "3098-ACIC": "Tokio Marine ACIC",
        "0218": "CNA / Western Sur.",
        "0111": "Liberty Mutual",
        "0150": "Old Republic",
        "3548": "Travelers",
        "0140": "Nationwide",
    }
    rh = bh / len(r_tbl)
    for i, r in enumerate(r_tbl):
        cy = by0 + (i + 0.5) * rh
        cd = r["naic_code"]
        rid = r["rider_exact_same_id_pct"]
        gsw = r["upgrade_switch_gen_pct"]
        ssw = r["upgrade_switch_spec_pct"]
        col = TEAL if r["true_corporate_type"] == "Monoline Surety" else NAVY
        parts.append(f'<text x="{bx0-5}" y="{cy+2.3:.1f}" font-size="6.2" fill="{DARK}" text-anchor="end">{esc(short_nm.get(cd, cd))}</text>')
        parts.append(f'<rect x="{bx0:.1f}" y="{cy-4.8:.1f}" width="{max(2.0, bx(rid)-bx0):.1f}" height="9.6" rx="1.4" fill="{col}" opacity="0.82"/>')
        parts.append(f'<text x="676" y="{cy+2.2:.1f}" font-size="5.4" font-weight="600" fill="{SLATE}" text-anchor="end">{rid:.1f}% G{gsw:.0f}/S{ssw:.0f}</text>')
    parts.append(f'<text x="{bx0+bw/2:.1f}" y="{by0+bh+24}" font-size="6.6" font-weight="600" fill="{DARK}" text-anchor="middle">Staying Upgrades Keeping Same Bond Number (%)</text>')
    parts.append(f'<rect x="352" y="{h-16}" width="7" height="7" rx="1" fill="{NAVY}" opacity="0.82"/><text x="362" y="{h-10}" font-size="5.9" fill="{DARK}">Multi-Line (8)</text>')
    parts.append(f'<rect x="424" y="{h-16}" width="7" height="7" rx="1" fill="{TEAL}" opacity="0.82"/><text x="434" y="{h-10}" font-size="5.9" fill="{DARK}">Monoline (4)</text>')
    parts.append(f'<text x="676" y="{h-10}" font-size="5.7" fill="{MUTED}" text-anchor="end">Stayers only; Corr(NewID%,UpgSw)={ra["corr_rewrite_vs_upgrade_switch"]:+.2f}</text>')
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# FIGURE 3: July 1 Blanket-Rider Natural Experiment + Destination Concentration & MGA Isolation
# ---------------------------------------------------------------------------
def build_fig3(m: dict) -> str:
    w, h = 680, 348
    up = m["paper_a_b_gold_standard_upgrades"]
    br = up["july1_blanket_rider_natural_experiment"]
    od = up["origin_destination_and_rider_mechanism"]
    m6 = m["module6_wa_li_micro_admin_and_welfare"]
    dc_io = m6["design_c_naic_carrier_io_and_mga_decomposition"]["new_entrant_io_did"]
    qser = dc_io["quarterly_naic_consolidated_series_2023Q1_2026Q2"]
    or_b = dc_io["oregon_ccb_cross_state_benchmark"]
    nr_col = or_b["synchronous_2025Q4_north_river_collapse"]
    or_fresh = or_b["unrenewed_fresh_cohorts_25Q3_26Q3"]

    parts: List[str] = []
    # Panel a: Paired Dumbbell Chart of All 8 Surviving National NAIC Groups
    #          (Balanced Pre-2022 Veterans: Pre 22Q3-24Q2 vs. Post 24Q3-26Q2 Switching % + EC-Adjusted DiD)
    ra = od["bond_number_rider_vs_rewrite_audit"]
    q_ll = od["honest_local_linear_cochran_q"]
    bv_grp = m6["design_c_naic_carrier_io_and_mga_decomposition"]["incumbent_switching_mga_decomposition"]["carrier_group_level_inference_8_surviving_groups_balanced_pre2022"]
    dlib_t = up["phase15_drop_liberty_and_welfare_bridge"]["drop_liberty_0111_tight_rddid"]
    g8_sorted = sorted(bv_grp["by_surviving_naic_group"], key=lambda r: r["carrier_did_pp"], reverse=True)
    parts.append(f'<text x="12" y="18" font-size="9.4" font-weight="700" fill="{DARK}">a   All 8 Surviving Insurer Groups: Pre vs. Post Switching</text>')
    parts.append(f'<text x="24" y="31" font-size="6.1" fill="{MUTED}">Balanced pre-2022 veterans (22Q3–24Q2 vs. 24Q3–26Q2); 8/8 positive EC-adjusted DiDs</text>')

    fx0, fy0, fw, fh = 104, 48, 180, 240
    xmin_f, xmax_f = 0.0, 36.0
    def fx_v(v: float) -> float: return fx0 + fw * (max(xmin_f, min(xmax_f, v)) - xmin_f) / (xmax_f - xmin_f)
    for xv in (0, 10, 20, 30):
        gx = fx_v(xv)
        parts.append(f'<line x1="{gx:.1f}" y1="{fy0}" x2="{gx:.1f}" y2="{fy0+fh}" stroke="{GRID}" stroke-width="0.6"/>')
        parts.append(f'<text x="{gx:.1f}" y="{fy0+fh+10}" font-size="5.8" fill="{SLATE}" text-anchor="middle">{xv}%</text>')
    parts.append(f'<line x1="{fx0}" y1="{fy0+fh}" x2="{fx0+fw}" y2="{fy0+fh}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{fx0}" y1="{fy0}" x2="{fx0}" y2="{fy0+fh}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<text x="{fx0+fw+26:.1f}" y="{fy0-5}" font-size="5.3" font-weight="700" fill="{DARK}" text-anchor="middle">EC-Adj. DiD</text>')

    short_g8 = {
        "3098-ACIC": "Tokio Marine / ACIC",
        "3548": "Travelers Group",
        "0150": "Old Republic",
        "0176": "State Farm (Captive)",
        "3219": "Sompo Intl.",
        "0111": "Liberty Mutual",
        "0218": "CNA / Western Sur.",
        "0783": "RLI / CBIC",
    }
    row_h = fh / len(g8_sorted)
    for i_c, r in enumerate(g8_sorted):
        cy = fy0 + (i_c + 0.5) * row_h
        cd = r["naic_code"]
        pre_p = r["cc_pre_pct"]
        pst_p = r["cc_post_pct"]
        did_p = r["carrier_did_pp"]
        is_cap = (cd == "0176")
        col = TEAL if is_cap else (OCHRE if cd in ("3098-ACIC", "0783") else NAVY)
        if i_c % 2 == 1:
            parts.append(f'<rect x="{fx0}" y="{cy - row_h/2:.1f}" width="{fw+48:.1f}" height="{row_h:.1f}" fill="#F8FAFC" opacity="0.72"/>')
        parts.append(f'<text x="{fx0-5}" y="{cy+2.2:.1f}" font-size="5.65" font-weight="{"700" if is_cap else "600"}" fill="{col if is_cap else DARK}" text-anchor="end">{esc(short_g8.get(cd, r["naic_group"]))}</text>')
        x_pre = fx_v(pre_p)
        x_pst = fx_v(pst_p)
        parts.append(f'<line x1="{x_pre:.1f}" y1="{cy:.1f}" x2="{x_pst:.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="2.3" opacity="0.80"/>')
        parts.append(f'<circle cx="{x_pre:.1f}" cy="{cy:.1f}" r="3.1" fill="#FFFFFF" stroke="{SLATE}" stroke-width="1.35"/>')
        parts.append(f'<circle cx="{x_pst:.1f}" cy="{cy:.1f}" r="3.6" fill="{col}" stroke="#FFFFFF" stroke-width="0.75"/>')
        parts.append(f'<text x="{fx0+fw+26:.1f}" y="{cy+2.1:.1f}" font-size="5.55" font-weight="700" fill="{col}" text-anchor="middle">+{did_p:.1f} pp</text>')

    # Compact legend inside top-right open area of Panel a
    parts.append(f'<circle cx="{fx0+10}" cy="{fy0-7}" r="2.7" fill="#FFFFFF" stroke="{SLATE}" stroke-width="1.2"/>')
    parts.append(f'<text x="{fx0+16}" y="{fy0-5}" font-size="5.1" fill="{SLATE}">Pre (22Q3–24Q2)</text>')
    parts.append(f'<circle cx="{fx0+78}" cy="{fy0-7}" r="3.0" fill="{NAVY}"/>')
    parts.append(f'<text x="{fx0+84}" y="{fy0-5}" font-size="5.1" fill="{NAVY}">Post (24Q3–26Q2)</text>')

    parts.append(f'<text x="{fx0+fw/2:.1f}" y="{fy0+fh+21}" font-size="6.0" font-weight="600" fill="{DARK}" text-anchor="middle">2-Year Veteran Switching Rate (%)</text>')
    # Two-line crisp summary banner addressing both 8/8 breadth and Drop-Liberty robustness!
    parts.append(f'<rect x="12" y="{h-32}" width="322" height="25" rx="2.5" fill="#F8FAFC" stroke="{GRID}" stroke-width="0.65"/>')
    parts.append(f'<text x="173" y="{h-21.5}" font-size="5.0" font-weight="700" fill="{NAVY}" text-anchor="middle">8/8 Positive · Mean DiD +{bv_grp["mean_carrier_group_did_pp"]:.2f}{_stars(bv_grp["p_paired_t"])} pp (SE {bv_grp["se_carrier_group_did_pp"]:.2f}, Wilcoxon p={bv_grp["p_exact_sign_wilcoxon"]:.4f})</text>')
    parts.append(f'<text x="173" y="{h-11.5}" font-size="4.85" fill="{DARK}" text-anchor="middle">Drop Liberty (+GA &amp; AmTrust) Tight RD-DiD: {dlib_t["late_2sls_pp"]:+.2f}{_stars(dlib_t["late_p_cl"])} pp (p={dlib_t["late_p_cl"]:.3f}) · 12-Carrier LL: App. A1</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b Top: Structural One-Step 132-Cell Off-Diagonal PPML Gravity MLE & Revealed-Preference Scatter!
    rp_blk = up["out_of_sample_new_entrant_m1_horse_race"]
    rp12_s = rp_blk["surviving_12_non_mga"]
    ppml_g = rp_blk["ppml_iia_gravity_12x12"]
    p1_132 = ppml_g["one_step_132cell_ppml_post"]
    p1_90 = ppml_g["one_step_90cell_drop_cna_nw_post"]
    rp_pts = [r for r in rp_blk["per_carrier_revealed_preference"] if r["is_surviving_12"]]
    parts.append(f'<text x="354" y="18" font-size="9.5" font-weight="700" fill="{DARK}">b   132-Cell PPML Gravity MLE &amp; MGA Exit Isolation</text>')
    parts.append(f'<text x="366" y="31" font-size="6.4" fill="{MUTED}">Disjoint new entrants (N={rp_blk["n_new_entrants_post_24Q3_25Q3"]:,}) vs. PPML IIA choice shares (top); MGA exit (bottom)</text>')

    dx0, dy0, dw, dh = 392, 43, 274, 108
    ax_max = 30.0
    def rx_p(v: float) -> float: return dx0 + dw * max(0.0, min(ax_max, v)) / ax_max
    def ry_p(v: float) -> float: return dy0 + dh * (ax_max - max(0.0, min(ax_max, v))) / ax_max
    for gv in (0, 10, 20, 30):
        gx = rx_p(gv)
        gy = ry_p(gv)
        parts.append(f'<line x1="{gx:.1f}" y1="{dy0}" x2="{gx:.1f}" y2="{dy0+dh}" stroke="{GRID}" stroke-width="0.55"/>')
        parts.append(f'<line x1="{dx0}" y1="{gy:.1f}" x2="{dx0+dw}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="0.55"/>')
        parts.append(f'<text x="{gx:.1f}" y="{dy0+dh+9.5}" font-size="5.6" fill="{SLATE}" text-anchor="middle">{gv}%</text>')
        parts.append(f'<text x="{dx0-4.5}" y="{gy+2.1:.1f}" font-size="5.6" fill="{SLATE}" text-anchor="end">{gv}%</text>')
    # Exact 45-degree 1:1 structural identity line
    parts.append(f'<line x1="{rx_p(0):.1f}" y1="{ry_p(0):.1f}" x2="{rx_p(28.5):.1f}" y2="{ry_p(28.5):.1f}" stroke="{VERM}" stroke-width="1.05" stroke-dasharray="3.5,2.2"/>')
    parts.append(f'<text x="{rx_p(29.2):.1f}" y="{ry_p(28.9):.1f}" font-size="5.0" font-weight="600" fill="{VERM}" text-anchor="end">45° (1:1)</text>')
    parts.append(f'<line x1="{dx0}" y1="{dy0+dh}" x2="{dx0+dw}" y2="{dy0+dh}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{dx0}" y1="{dy0}" x2="{dx0}" y2="{dy0+dh}" stroke="{DARK}" stroke-width="0.85"/>')
    # Callout pill in open upper-left quadrant — exact One-Step PPML Gravity MLE w/ CV_3J jackknife!
    p1_pre = ppml_g["one_step_132cell_ppml_pre"]
    parts.append(f'<rect x="{dx0+4}" y="{dy0+3}" width="166" height="41" rx="3.0" fill="#F8FAFC" fill-opacity="0.96" stroke="{GRID}" stroke-width="0.75"/>')
    parts.append(f'<text x="{dx0+8}" y="{dy0+12.0}" font-size="4.75" font-weight="700" fill="{TEAL}">132-Cell PPML: β_NE={p1_132["beta_ln_ne"]:+.3f}{_stars(p1_132["p_ne_cv3j"])} (CV3J t={p1_132["t_ne_cv3j"]:+.1f})</text>')
    parts.append(f'<text x="{dx0+8}" y="{dy0+21.0}" font-size="4.65" font-weight="700" fill="{DARK}">β_Inc={p1_132["beta_ln_inc"]:+.3f} (p={p1_132["p_inc_cv3j"]:.2f}) · F(2,{p1_132["wald_H0_betaNE1_betaInc0_cv3j"]["df2"]})={p1_132["wald_H0_betaNE1_betaInc0_cv3j"]["f_stat"]:.2f} (p={p1_132["wald_H0_betaNE1_betaInc0_cv3j"]["p_value"]:.3f})</text>')
    parts.append(f'<text x="{dx0+8}" y="{dy0+30.0}" font-size="4.65" fill="{MUTED}">90-Cell Drop CNA/NW: β_NE={p1_90["beta_ln_ne"]:+.3f} (p={p1_90["p_ne_cv3j"]:.2f}, r={p1_90["corr_ln_ne_ln_inc"]:.2f})</text>')
    parts.append(f'<text x="{dx0+8}" y="{dy0+39.0}" font-size="4.65" fill="{NAVY}">Scatter r={ppml_g["corr_ppml_post_vs_ne_post12"]["r"]:+.3f}{_stars(ppml_g["corr_ppml_post_vs_ne_post12"]["p"])} (R²={ppml_g["corr_ppml_post_vs_ne_post12"]["r2_pct"]:.1f}%, Pre β_NE={p1_pre["beta_ln_ne"]:+.2f}{_stars(p1_pre["p_ne_cv3j"])})</text>')
    rp_lbls = {
        "0218": ("CNA (+27)", 4.0, 12.5, "middle"),
        "0140": ("Nationwide (+53, 0.09×)", -4.0, 28.0, "middle"),
        "3479": ("Merchants (+27)", -5.0, -4.0, "end"),
        "3219": ("Sompo / RLI / ACIC / Lib.", 7.0, -1.5, "start"),
        "3548": ("Travelers (+15)", 7.0, 9.0, "start"),
    }
    for r in rp_pts:
        cd = r["naic"]
        px_v = rx_p(r["ne_post_top12_pct"])
        py_v = ry_p(r["ppml_iia_post_pct"])
        col = TEAL if r["harvest_to_entry_ratio"] < 0.80 else NAVY
        rad = 3.8 if cd in ("0140", "0218") else (3.1 if r["ne_post_top12_pct"] >= 5.0 else 2.3)
        if cd == "0140":
            parts.append(f'<line x1="{px_v:.1f}" y1="{py_v+rad+0.5:.1f}" x2="{px_v-4.0:.1f}" y2="{py_v+22.0:.1f}" stroke="{TEAL}" stroke-width="0.65" opacity="0.75"/>')
        parts.append(f'<circle cx="{px_v:.1f}" cy="{py_v:.1f}" r="{rad:.1f}" fill="{col}" fill-opacity="0.86" stroke="#FFFFFF" stroke-width="0.7"/>')
        if cd in rp_lbls:
            lt, dx_, dy_, anc = rp_lbls[cd]
            parts.append(f'<text x="{px_v+dx_:.1f}" y="{py_v+dy_:.1f}" font-size="5.0" font-weight="{"700" if cd in ("0140","0218","3479","3219") else "500"}" fill="{col}" text-anchor="{anc}" paint-order="stroke" stroke="#FFFFFF" stroke-width="2.0">{esc(lt)}</text>')
    parts.append(f'<text x="357" y="{dy0+dh/2:.1f}" font-size="5.9" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 357 {dy0+dh/2:.1f})">PPML IIA Share ŵ_j (%)</text>')
    parts.append(f'<text x="{dx0+dw/2:.1f}" y="{dy0+dh+19.0}" font-size="5.9" font-weight="600" fill="{DARK}" text-anchor="middle">Post-Reform New-Entrant Share Among Top 12 (%, 24Q3–25Q3)</text>')

    # Panel b Bottom: Unclipped 2025Q4 Crum & Forster MGA Exit Isolation
    qx0, qy0, qw, qh = 390, 190, 276, 122
    parts.append(f'<text x="354" y="{qy0-6}" font-size="6.8" font-weight="700" fill="{DARK}">Exogenous 2025Q4 Crum &amp; Forster MGA Exit (WA &amp; Fresh OR)</text>')
    def qx(idx: int) -> float: return qx0 + qw * idx / max(1, len(qser) - 1)
    def ny(pct: float) -> float: return qy0 + qh * (36.0 - max(0.0, min(36.0, pct))) / 36.0
    for yv in (0, 10, 20, 30):
        gy = ny(yv)
        parts.append(f'<line x1="{qx0}" y1="{gy:.1f}" x2="{qx0+qw}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="0.6"/>')
        parts.append(f'<text x="{qx0-5}" y="{gy+2.4:.1f}" font-size="6.0" fill="{SLATE}" text-anchor="end">{yv}%</text>')
    x_law = 0.5 * (qx(5) + qx(6))
    x_exit = 0.5 * (qx(10) + qx(11))
    parts.append(f'<rect x="{x_exit:.1f}" y="{qy0}" width="{qx0+qw-x_exit:.1f}" height="{qh}" fill="#FEF2F2" opacity="0.72"/>')
    parts.append(f'<line x1="{x_law:.1f}" y1="{qy0}" x2="{x_law:.1f}" y2="{qy0+qh}" stroke="{VERM}" stroke-width="1.0" stroke-dasharray="3.5,2"/>')
    parts.append(f'<line x1="{x_exit:.1f}" y1="{qy0}" x2="{x_exit:.1f}" y2="{qy0+qh}" stroke="{PURPLE}" stroke-width="1.1" stroke-dasharray="2.5,2"/>')
    parts.append(f'<line x1="{qx0}" y1="{qy0+qh}" x2="{qx0+qw}" y2="{qy0+qh}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{qx0}" y1="{qy0}" x2="{qx0}" y2="{qy0+qh}" stroke="{DARK}" stroke-width="0.85"/>')
    cc_nr = [(qx(i), ny(x["cc_crum_forster_pct"])) for i, x in enumerate(qser)]
    ct_nr = [(qx(i), ny(x["ctrl_crum_forster_pct"])) for i, x in enumerate(qser)]
    or_fr_map = {x["quarter"]: x["crum_forster_pct"] for x in or_fresh}
    or_nr_fresh = [(qx(i), ny(or_fr_map[x["quarter"]])) for i, x in enumerate(qser) if x["quarter"] in or_fr_map]
    parts.append(poly_svg(ct_nr, TEAL, "1.5", "2.5,2"))
    parts.append(poly_svg(cc_nr, PURPLE, "2.0"))
    if or_nr_fresh:
        parts.append(poly_svg(or_nr_fresh, OCHRE, "1.8"))
        for ox, oy in or_nr_fresh:
            parts.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="2.2" fill="{OCHRE}"/>')
    for i in range(len(qser)):
        parts.append(f'<circle cx="{cc_nr[i][0]:.1f}" cy="{cc_nr[i][1]:.1f}" r="2.0" fill="{PURPLE}"/>')
        if qser[i]["quarter"] in ("2023Q1", "2024Q1", "2024Q3", "2025Q3", "2026Q2"):
            parts.append(f'<text x="{qx(i):.1f}" y="{qy0+qh+10}" font-size="6.0" fill="{SLATE}" text-anchor="middle">{qser[i]["quarter"][2:]}</text>')
    parts.append(f'<text x="357" y="{qy0+qh/2:.1f}" font-size="6.3" font-weight="600" fill="{PURPLE}" text-anchor="middle" transform="rotate(-90 357 {qy0+qh/2:.1f})">Crum &amp; Forster (%)</text>')
    parts.append(f'<text x="{x_law+2.5:.1f}" y="{qy0+9.5}" font-size="5.5" font-weight="700" fill="{VERM}">WA Law</text>')
    parts.append(f'<text x="{x_exit+2.5:.1f}" y="{qy0+9.5}" font-size="5.5" font-weight="700" fill="{PURPLE}">MGA Exit</text>')
    parts.append(f'<text x="{qx(7.6):.1f}" y="{ny(24.0):.1f}" font-size="5.5" font-weight="700" fill="{PURPLE}" text-anchor="middle" paint-order="stroke" stroke="#FFFFFF" stroke-width="2.2">WA CC: {nr_col["wa_pure_cc_25Q3_to_26Q2_pct"][0]:.1f}%→{nr_col["wa_pure_cc_25Q3_to_26Q2_pct"][1]:.1f}%</text>')
    parts.append(f'<text x="{qx(3.4):.1f}" y="{ny(6.5):.1f}" font-size="5.4" font-weight="600" fill="{TEAL}" text-anchor="middle" paint-order="stroke" stroke="#FFFFFF" stroke-width="2.2">WA EC+PC: {nr_col["wa_untreated_ec_pc_25Q3_to_26Q2_pct"][0]:.1f}%→{nr_col["wa_untreated_ec_pc_25Q3_to_26Q2_pct"][1]:.1f}%</text>')
    or_fr_v = nr_col["or_ccb_unrenewed_fresh_25Q3_to_26Q3_pct"]
    parts.append(f'<text x="{qx(9.1):.1f}" y="{ny(3.8):.1f}" font-size="5.4" font-weight="700" fill="{OCHRE}" text-anchor="end" paint-order="stroke" stroke="#FFFFFF" stroke-width="2.2">Fresh OR: {or_fr_v[0]:.2f}%→{or_fr_v[-1]:.2f}%</text>')
    q_ll = od["honest_local_linear_cochran_q"]
    parts.append(f'<text x="354" y="{h-10}" font-size="5.6" fill="{MUTED}">Carrier LL Cochran Q = {q_ll["Q_stat_ll"]:.2f} (p={q_ll["p_value_ll"]:.3f}); all primary RDs exclude 2025Q4 MGA exit.</text>')
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# FIGURE 4: Four-State External Validity + W-2 -> 1099 Substitution Margin
# ---------------------------------------------------------------------------
def build_fig4(m: dict) -> str:
    w, h = 680, 344
    m3 = m["module3_state_quasi_experimental"]
    m4 = m["module4_border_county_pairs"]
    up = m["paper_a_b_gold_standard_upgrades"]
    es_st = m3["outcomes"]["ratio_estabs_238_10"]["cs_did_e1"]["dynamic_pooled"]
    es_bd = m4["balanced_event_study_all4_e_m6_p4"]["ratio_estabs_238_10"]
    ps_r = m3["outcomes"]["ratio_estabs_238_10"]["sdid"]["per_state"]
    w2s = up["w2_to_1099_substitution_test_2019_2024"]

    parts: List[str] = []
    # Panel a: Balanced Event Study
    parts.append(f'<text x="12" y="18" font-size="10.0" font-weight="700" fill="{DARK}">a   State &amp; 76 Border-County Event Study (238/10)</text>')
    parts.append(f'<text x="24" y="31" font-size="7.1" fill="{MUTED}">State CS-DiD vs. 76 contiguous border pairs (2-way clustered 95% CI, e ∈ [−6, +4])</text>')

    px0, py0, pw, ph = 46, 46, 282, 224
    es_list = list(range(-6, 5))
    ymin, ymax = -0.10, 0.10
    def px(e: int) -> float: return px0 + pw * (e - (-6.3)) / (4.3 - (-6.3))
    def py(v: float) -> float: return py0 + ph * (ymax - v) / (ymax - ymin)
    parts.append(f'<rect x="{px0}" y="{py(0.03):.1f}" width="{pw}" height="{py(-0.03)-py(0.03):.1f}" fill="#ECFDF5" opacity="0.8"/>')
    parts.append(f'<text x="{px0+6}" y="{py(0.03)-4:.1f}" font-size="6.4" font-weight="600" fill="{TEAL}">±3% Equivalence Band</text>')
    for yv in (-0.10, -0.05, 0.0, 0.05, 0.10):
        gy = py(yv)
        is0 = abs(yv) < 1e-6
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{px0}" y1="{gy:.1f}" x2="{px0+pw}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.9" if is0 else "0.65"}"{dash}/>')
        parts.append(f'<text x="{px0-5}" y="{gy+2.5:.1f}" font-size="6.8" fill="{SLATE}" text-anchor="end">{yv:+.2f}</text>')
    for e in es_list:
        gx = px(e)
        parts.append(f'<text x="{gx:.1f}" y="{py0+ph+13}" font-size="6.8" fill="{SLATE}" text-anchor="middle">{e:+d}</text>')
    parts.append(f'<line x1="{px(-0.5):.1f}" y1="{py0}" x2="{px(-0.5):.1f}" y2="{py0+ph}" stroke="{VERM}" stroke-width="1.2" stroke-dasharray="4,2.5"/>')
    parts.append(f'<line x1="{px0}" y1="{py0+ph}" x2="{px0+pw}" y2="{py0+ph}" stroke="{DARK}" stroke-width="0.9"/>')
    parts.append(f'<line x1="{px0}" y1="{py0}" x2="{px0}" y2="{py0+ph}" stroke="{DARK}" stroke-width="0.9"/>')
    up_pts, lo_pts, bd_pts, st_pts = [], [], [], []
    for e in es_list:
        bd_e, st_e = es_bd[str(e)], es_st[str(e)]
        x_e = px(e)
        bd_pts.append((x_e, py(bd_e["att"])))
        up_pts.append((x_e, py(min(ymax, bd_e["att"] + 1.96 * bd_e["se_twoway"]))))
        lo_pts.append((x_e, py(max(ymin, bd_e["att"] - 1.96 * bd_e["se_twoway"]))))
        st_pts.append((x_e, py(st_e["att"])))
    rib = " ".join(f"{x:.1f},{y:.1f}" for x, y in up_pts + list(reversed(lo_pts)))
    parts.append(f'<polygon points="{rib}" fill="{TEAL}" opacity="0.14"/>')
    parts.append(poly_svg(bd_pts, TEAL, "1.6", "4,2"))
    parts.append(poly_svg(st_pts, NAVY, "2.0"))
    for e in es_list:
        st_e = es_st[str(e)]
        x_e = px(e)
        parts.append(f'<line x1="{x_e:.1f}" y1="{py(max(ymin, st_e["att"] - 1.96 * st_e["se_spatial"])):.1f}" x2="{x_e:.1f}" y2="{py(min(ymax, st_e["att"] + 1.96 * st_e["se_spatial"])):.1f}" stroke="{NAVY}" stroke-width="1.1" opacity="0.75"/>')
        parts.append(f'<circle cx="{x_e:.1f}" cy="{py(st_e["att"]):.1f}" r="2.6" fill="{NAVY}"/>')
        parts.append(f'<circle cx="{x_e:.1f}" cy="{py(es_bd[str(e)]["att"]):.1f}" r="2.3" fill="#FFF" stroke="{TEAL}" stroke-width="1.2"/>')
    parts.append(f'<text x="14" y="{py0+ph/2:.1f}" font-size="7.3" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 14 {py0+ph/2:.1f})">Log Ratio ATT (Estabs 238 / Total 10)</text>')
    parts.append(f'<text x="{px0+pw/2:.1f}" y="{py0+ph+26}" font-size="7.1" font-weight="600" fill="{DARK}" text-anchor="middle">Event Quarter Relative to Bond Reform (Ref. e = −1)</text>')
    parts.append(f'<circle cx="28" cy="{h-13}" r="2.7" fill="{NAVY}"/><text x="35" y="{h-10}" font-size="6.5" fill="{DARK}">State CS-DiD (SDID −0.002)</text>')
    parts.append(f'<circle cx="176" cy="{h-13}" r="2.5" fill="#FFF" stroke="{TEAL}" stroke-width="1.2"/><text x="183" y="{h-10}" font-size="6.5" fill="{TEAL}">76 Border Pairs (β=−0.008)</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: Clean Per-State Estabs (Top) + BLOCKBUSTER WA New-Entrant License-Tier Downshifting Event Study (Bottom)!
    # (WA SDID ridge trajectory moved cleanly to Online Appendix Figure A2!)
    ent_d = up["wa_new_entrant_extensive_margin_and_downshifting"]
    q_ent = ent_d["quarterly_series_2021Q1_2026Q2"]
    m60_e = ent_d["monthly_did_calendar_month_fe_nw"]["win_60m_2021_07_2026_06"]
    parts.append(f'<text x="354" y="18" font-size="9.6" font-weight="700" fill="{DARK}">b   Per-State SDID &amp; WA vs. Oregon Entrant Placebo</text>')
    parts.append(f'<text x="366" y="31" font-size="6.6" fill="{MUTED}">Per-state 238/10 SDID (top) &amp; WA vs. OR specialty share 22Q1–26Q2 (bottom)</text>')

    # Top half: Per-State Estabs 238/10 SDID (clean, orphan "+3.8% cliff" removed!)
    bx0, by0, bw, bh = 434, 46, 166, 86
    def bx_s(v: float) -> float: return bx0 + bw * (max(-0.05, min(0.05, v)) + 0.05) / 0.10
    for xv in (-0.04, -0.02, 0.0, 0.02, 0.04):
        gx = bx_s(xv)
        is0 = abs(xv) < 1e-6
        dash = ' stroke-dasharray="2.5,2"' if is0 else ""
        parts.append(f'<line x1="{gx:.1f}" y1="{by0}" x2="{gx:.1f}" y2="{by0+bh}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.9" if is0 else "0.6"}"{dash}/>')
        parts.append(f'<text x="{gx:.1f}" y="{by0+bh+10}" font-size="5.9" fill="{SLATE}" text-anchor="middle">{xv:+.2f}</text>')
    st_rows = [
        ("California (23Q1)", ps_r["CA"]["tau"], NAVY),
        ("Washington (24Q3)", ps_r["WA"]["tau"], VERM),
        ("New Jersey (25Q2)", ps_r["NJ"]["tau"], NAVY),
        ("Oregon (24Q1)", ps_r["OR"]["tau"], OCHRE),
    ]
    rh1 = bh / len(st_rows)
    x0_1 = bx_s(0.0)
    for i, (lbl, val, col) in enumerate(st_rows):
        cy = by0 + (i + 0.5) * rh1
        parts.append(f'<text x="{bx0-5}" y="{cy+2.4:.1f}" font-size="6.2" fill="{DARK}" text-anchor="end">{esc(lbl)}</text>')
        xv = bx_s(val)
        parts.append(f'<rect x="{min(x0_1, xv):.1f}" y="{cy-5.0:.1f}" width="{max(2.0, abs(xv-x0_1)):.1f}" height="10.0" rx="1.4" fill="{col}" opacity="0.82"/>')
        parts.append(f'<text x="672" y="{cy+2.3:.1f}" font-size="5.6" font-weight="600" fill="{col}" text-anchor="end">{val:+.3f} log pts</text>')

    # Bottom half: Cross-State Entrant Specialty Share Shift (WA vs. Oregon CCB Placebo, 2022Q1–2026Q2)!
    p1_or = up["phase1_oregon_ccb_cross_state_placebo"]
    or_ser = p1_or["quarterly_series"]
    or_did = p1_or["regressions_qfe"]["did_wa_act_minus_or_act"]["no_trend"]
    or_only = p1_or["regressions_qfe"]["or_active_only"]["no_trend"]
    wa_act_r = p1_or["regressions_qfe"]["wa_active_only"]["no_trend"]
    by2, bh2 = 172, 130
    bx2, bw2 = 390, 274
    parts.append(f'<text x="354" y="{by2-7}" font-size="6.6" font-weight="700" fill="{DARK}">New-Entrant Specialty Share (Δ pp vs. Pre-Mean): WA vs. Oregon CCB Placebo</text>')
    ymin_q, ymax_q = -2.5, 5.5
    def qx_e(idx: int) -> float: return bx2 + bw2 * idx / max(1, len(or_ser) - 1)
    def qy_e(v: float) -> float: return by2 + bh2 * (ymax_q - max(ymin_q, min(ymax_q, v))) / (ymax_q - ymin_q)
    idx_cut = next(i for i, r in enumerate(or_ser) if r["quarter"] == "2024Q3")
    x_cut = 0.5 * (qx_e(idx_cut - 1) + qx_e(idx_cut))
    parts.append(f'<rect x="{x_cut:.1f}" y="{by2}" width="{bx2+bw2-x_cut:.1f}" height="{bh2}" fill="#FEF2F2" opacity="0.65"/>')
    for yv in (-2, 0, 2, 4):
        gy = qy_e(yv)
        is0 = (yv == 0)
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{bx2}" y1="{gy:.1f}" x2="{bx2+bw2}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.85" if is0 else "0.6"}"{dash}/>')
        parts.append(f'<text x="{bx2-4.5}" y="{gy+2.2:.1f}" font-size="5.8" fill="{SLATE}" text-anchor="end">{yv:+d}</text>')
    parts.append(f'<line x1="{x_cut:.1f}" y1="{by2}" x2="{x_cut:.1f}" y2="{by2+bh2}" stroke="{VERM}" stroke-width="1.2" stroke-dasharray="3.5,2"/>')
    parts.append(f'<line x1="{bx2}" y1="{by2+bh2}" x2="{bx2+bw2}" y2="{by2+bh2}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{bx2}" y1="{by2}" x2="{bx2}" y2="{by2+bh2}" stroke="{DARK}" stroke-width="0.85"/>')

    wa_pre_m = sum(r["wa_act_spec_pct"] for r in or_ser[:idx_cut]) / idx_cut
    or_pre_m = sum(r["or_act_spec_pct"] for r in or_ser[:idx_cut]) / idx_cut
    wa_pts = [(qx_e(i), qy_e(r["wa_act_spec_pct"] - wa_pre_m)) for i, r in enumerate(or_ser)]
    or_pts = [(qx_e(i), qy_e(r["or_act_spec_pct"] - or_pre_m)) for i, r in enumerate(or_ser)]
    parts.append(poly_svg(or_pts, TEAL, "1.6", "3.5,2"))
    parts.append(poly_svg(wa_pts, VERM, "1.9"))
    for i, r in enumerate(or_ser):
        parts.append(f'<circle cx="{qx_e(i):.1f}" cy="{qy_e(r["wa_act_spec_pct"] - wa_pre_m):.1f}" r="2.2" fill="{VERM}"/>')
        parts.append(f'<circle cx="{qx_e(i):.1f}" cy="{qy_e(r["or_act_spec_pct"] - or_pre_m):.1f}" r="2.0" fill="#FFFFFF" stroke="{TEAL}" stroke-width="1.2"/>')
        if r["quarter"] in ("2022Q1", "2023Q1", "2024Q1", "2024Q3", "2025Q3", "2026Q2"):
            parts.append(f'<text x="{qx_e(i):.1f}" y="{by2+bh2+10}" font-size="5.6" font-weight="{"700" if r["quarter"]=="2024Q3" else "400"}" fill="{VERM if r["quarter"]=="2024Q3" else SLATE}" text-anchor="middle">{r["quarter"][2:]}</text>')
    parts.append(f'<rect x="{bx2+4}" y="{by2+3}" width="144" height="30" rx="2.5" fill="#FFFFFF" fill-opacity="0.93" stroke="{GRID}" stroke-width="0.6"/>')
    wa_all_r = p1_or["regressions_qfe"]["wa_untruncated"]["no_trend"]
    parts.append(f'<text x="{bx2+8}" y="{by2+12}" font-size="5.0" font-weight="700" fill="{VERM}">WA Active: {wa_act_r["coef_pp"]:+.2f}{_stars(wa_act_r["p_hc1"])} pp (All {wa_all_r["coef_pp"]:+.2f}{_stars(wa_all_r["p_hc1"])})</text>')
    parts.append(f'<text x="{bx2+8}" y="{by2+20.5}" font-size="5.0" font-weight="700" fill="{TEAL}">OR Placebo: {or_only["coef_pp"]:+.2f}{_stars(or_only["p_hc1"])} pp (22Q1–26Q2)</text>')
    parts.append(f'<text x="{bx2+8}" y="{by2+29.0}" font-size="4.9" font-weight="700" fill="{DARK}">WA − OR DiD: {or_did["coef_pp"]:+.2f} pp (p={or_did["p_hc1"]:.2f})</text>')
    parts.append(f'<text x="{x_cut+4:.1f}" y="{qy_e(4.8):.1f}" font-size="5.0" font-weight="700" fill="{VERM}">Jul 2024 (2SHB 1534)</text>')
    parts.append(f'<text x="357" y="{by2+bh2/2:.1f}" font-size="5.9" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 357 {by2+bh2/2:.1f})">Δ Specialty Share (pp)</text>')
    m60_lt = m60_e["spec_share_pp"]["linear_trend_nw3"]
    m48_lt = ent_d["monthly_did_calendar_month_fe_nw"]["win_48m_2022_07_2026_06"]["spec_share_pp"]["linear_trend_nw3"]
    parts.append(f'<text x="354" y="{h-10}" font-size="5.1" fill="{MUTED}">WA single-state detrended +{m60_lt["coef"]:.2f}{_stars(m60_lt["p"])} (60m)/+{m48_lt["coef"]:.2f}{_stars(m48_lt["p"])} (48m) is matched by OR (+2.23 pp; PNW housing cycle).</text>')
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# ONLINE APPENDIX FIGURE A1: 2019-2024 Census NES 1099-to-W2 Pre-Trend Falsification
# ---------------------------------------------------------------------------
def build_figA1(m: dict) -> str:
    w, h = 680, 290
    w2s = m["paper_a_b_gold_standard_upgrades"]["w2_to_1099_substitution_test_2019_2024"]
    wa, or_, ca = w2s["per_state"]["WA"], w2s["per_state"]["OR"], w2s["per_state"]["CA"]
    parts: List[str] = []

    # Panel a: Annual Event Path of ln(NES_238 / QCEW Emp_238) vs 45 Controls (2019-2024)
    parts.append(f'<text x="12" y="18" font-size="9.8" font-weight="700" fill="{DARK}">a   Annual 1099-to-W2 Log Ratio vs. 45 Controls (2019–2024)</text>')
    parts.append(f'<text x="24" y="31" font-size="6.5" fill="{MUTED}">WA pre-law surge (+0.087 in 21–23) &amp; CA null (p=0.78) falsify 1099 shift</text>')

    ax0, ay0, aw, ah = 46, 46, 282, 198
    yrs = [2019, 2020, 2021, 2022, 2023, 2024]
    def ax_y(yr: float) -> float: return ax0 + aw * (yr - 2018.8) / (2024.4 - 2018.8)
    ymin_w, ymax_w = -0.10, 0.14
    def ay_w(v: float) -> float: return ay0 + ah * (ymax_w - max(ymin_w, min(ymax_w, v))) / (ymax_w - ymin_w)

    parts.append(f'<rect x="{ax_y(2021):.1f}" y="{ay0}" width="{ax_y(2023)-ax_y(2021):.1f}" height="{ah}" fill="#FEF2F2" opacity="0.68"/>')
    for yv in (-0.08, -0.04, 0.0, 0.04, 0.08, 0.12):
        gy = ay_w(yv)
        is0 = abs(yv) < 1e-6
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{ax0}" y1="{gy:.1f}" x2="{ax0+aw}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.9" if is0 else "0.6"}"{dash}/>')
        if yv in (-0.08, 0.0, 0.08, 0.12):
            parts.append(f'<text x="{ax0-5}" y="{gy+2.3:.1f}" font-size="6.3" fill="{SLATE}" text-anchor="end">{yv:+.2f}</text>')
    parts.append(f'<line x1="{ax_y(2023.5):.1f}" y1="{ay0}" x2="{ax_y(2023.5):.1f}" y2="{ay0+ah}" stroke="{VERM}" stroke-width="1.1" stroke-dasharray="3.5,2"/>')
    parts.append(f'<line x1="{ax0}" y1="{ay0+ah}" x2="{ax0+aw}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.9"/>')
    parts.append(f'<line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay0+ah}" stroke="{DARK}" stroke-width="0.9"/>')

    for st_c, col, lbl_s, lx_yr, ly_val, anc in [
        ("WA", VERM, f"WA (+{wa['pre_trend_2021_to_2023_log_pts']:.3f} pre 21–23)", 2022.95, 0.098, "end"),
        ("OR", OCHRE, f"OR (+{or_['pre_trend_2021_to_2023_log_pts']:.3f} pre)", 2022.45, 0.025, "end"),
        ("CA", TEAL, f"CA (23–24 null, p={ca['ri_p_two_sided']:.2f})", 2023.40, -0.086, "end"),
    ]:
        ser = w2s["per_state"][st_c]["annual_rel_ln_ratio_vs_2019"]
        pts = [(ax_y(y), ay_w(ser[str(y)])) for y in yrs]
        parts.append(poly_svg(pts, col, "2.1"))
        for px_, py_ in pts:
            parts.append(f'<circle cx="{px_:.1f}" cy="{py_:.1f}" r="2.6" fill="{col}"/>')
        parts.append(f'<text x="{ax_y(lx_yr):.1f}" y="{ay_w(ly_val):.1f}" font-size="5.8" font-weight="700" fill="{col}" text-anchor="{anc}" paint-order="stroke" stroke="#FFFFFF" stroke-width="2.6">{lbl_s}</text>')
    for y in yrs:
        parts.append(f'<text x="{ax_y(y):.1f}" y="{ay0+ah+12}" font-size="6.4" fill="{SLATE}" text-anchor="middle">{y}</text>')
    parts.append(f'<text x="{ax_y(2022.0):.1f}" y="{ay0+12}" font-size="5.7" font-weight="700" fill="{VERM}" text-anchor="middle">Pre-Law WA Surge (21–23)</text>')
    parts.append(f'<text x="14" y="{ay0+ah/2:.1f}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 14 {ay0+ah/2:.1f})">Relative ln(NES_238 / Emp_238)</text>')
    parts.append(f'<text x="{ax0+aw/2:.1f}" y="{h-12}" font-size="6.6" font-weight="600" fill="{DARK}" text-anchor="middle">Calendar Year (Normalized to 2019 = 0)</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: Level Decomposition — Net Annual 1099 Additions vs W-2 Employment Changes
    parts.append(f'<text x="354" y="18" font-size="9.8" font-weight="700" fill="{DARK}">b   Level Decomposition: 1099 Additions vs. W-2 Jobs</text>')
    parts.append(f'<text x="366" y="31" font-size="6.8" fill="{MUTED}">WA 1099 additions halved in 2024 (+674→+322) while W-2 fell (−3,774): housing cycle</text>')

    bx0, by0, bw, bh = 398, 46, 266, 198
    ymin_d, ymax_d = -4500.0, 4500.0
    def sy_d(v: float) -> float: return by0 + bh * (ymax_d - max(ymin_d, min(ymax_d, v))) / (ymax_d - ymin_d)
    for yv in (-4000, -2000, 0, 2000, 4000):
        gy = sy_d(yv)
        is0 = (yv == 0)
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{bx0}" y1="{gy:.1f}" x2="{bx0+bw}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.9" if is0 else "0.6"}"{dash}/>')
        parts.append(f'<text x="{bx0-5}" y="{gy+2.3:.1f}" font-size="6.1" fill="{SLATE}" text-anchor="end">{yv:+,d}</text>')
    parts.append(f'<line x1="{bx0}" y1="{by0+bh}" x2="{bx0+bw}" y2="{by0+bh}" stroke="{DARK}" stroke-width="0.9"/>')
    parts.append(f'<line x1="{bx0}" y1="{by0}" x2="{bx0}" y2="{by0+bh}" stroke="{DARK}" stroke-width="0.9"/>')

    bars_d = [
        ("WA\n1099 (22–23)", wa["nes_delta_22_23"], TEAL),
        ("WA\n1099 (23–24)", wa["nes_delta_23_24"], TEAL),
        ("WA\nW-2 (23–24)", wa["qcew_emp_delta_23_24"], VERM),
        ("CA\n1099 (22–23)", ca["nes_delta_22_23"], NAVY),
        ("CA\n1099 (23–24)", ca["nes_delta_23_24"], NAVY),
        ("CA\nW-2 (23–24)", ca["qcew_emp_delta_23_24"], OCHRE),
    ]
    y0_d = sy_d(0.0)
    bw_bar = 22.0
    for i, (lbl, val, col) in enumerate(bars_d):
        xc = bx0 + bw * (i + 0.54) / len(bars_d)
        yv = sy_d(val)
        parts.append(f'<rect x="{xc-bw_bar/2:.1f}" y="{min(y0_d, yv):.1f}" width="{bw_bar:.1f}" height="{max(2.0, abs(yv-y0_d)):.1f}" rx="1.5" fill="{col}" opacity="0.84"/>')
        dy_v = -4.5 if val >= 0 else 9.0
        parts.append(f'<text x="{xc:.1f}" y="{yv+dy_v:.1f}" font-size="5.5" font-weight="700" fill="{col}" text-anchor="middle">{val:+,d}</text>')
        for li, ln in enumerate(lbl.split("\n")):
            parts.append(f'<text x="{xc:.1f}" y="{by0+bh+11+li*8.5}" font-size="5.6" font-weight="{"700" if li==0 else "500"}" fill="{DARK}" text-anchor="middle">{esc(ln)}</text>')
    parts.append(f'<line x1="{bx0+bw*0.50:.1f}" y1="{by0+4}" x2="{bx0+bw*0.50:.1f}" y2="{by0+bh-4}" stroke="{GRID}" stroke-width="0.9" stroke-dasharray="2.5,2"/>')
    parts.append(f'<text x="357" y="{by0+bh/2:.1f}" font-size="6.6" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 357 {by0+bh/2:.1f})">Annual Net Headcount / Firms Change</text>')
    parts.append(f'<text x="{bx0+bw/2:.1f}" y="{h-10}" font-size="5.8" fill="{MUTED}" text-anchor="middle">CA+OR 1099 DDD (NAICS 238−541): +0.0059 (p=0.638); U.S. Census NES &amp; BLS QCEW.</text>')
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# FIGURE 5: Sufficient-Statistics Welfare Parameter Frontier Heatmaps (EFC / Chetty)
# ---------------------------------------------------------------------------
def build_fig5(m: dict) -> str:
    w, h = 680, 344
    ss = m["paper_a_b_gold_standard_upgrades"]["sufficient_statistics_welfare_frontier"]
    f_brk = {(r["lambda_cons"], r["c_cap_bps"]): r for r in ss["breakeven_delta_star_contour_mn_034"]}
    api_s = ss["continuous_bond_turnover_api_savings"]

    REG_COLORS = {
        "No Mandate": ("#E2E8F0", DARK, "No Mand."),
        "Pure Public RF": ("#0F766E", "#FFFFFF", "Pure RF"),
        "Private Surety": ("#1D3557", "#FFFFFF", "Surety"),
        "Hybrid (Bond+RF)": ("#C97A10", "#FFFFFF", "Hybrid"),
    }

    parts: List[str] = []
    # Panel a: Break-Even Screening Contour Heatmap delta*(lambda_cons, c_cap) on MN DLI actual theta0=0.34%
    parts.append(f'<text x="12" y="18" font-size="9.8" font-weight="700" fill="{DARK}">a   Break-Even Private Screening Hurdle δ* (λ × c_cap)</text>')
    parts.append(f'<text x="24" y="31" font-size="6.7" fill="{MUTED}">MN DLI actual θ₀=0.34% (C_litig=$0, API): min screening δ* to beat best alternative</text>')

    lams = [2.00, 1.75, 1.65, 1.50, 1.25]
    bpss = [5, 10, 15, 25]
    gx0, gy0, gw, gh = 68, 52, 248, 206
    cw = gw / len(bpss)
    ch = gh / len(lams)

    for r_i, lam in enumerate(lams):
        cy = gy0 + r_i * ch
        parts.append(f'<text x="{gx0-6}" y="{cy+ch/2+2.5:.1f}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="end">λ={lam:.2f}</text>')
        for c_i, bps in enumerate(bpss):
            cx = gx0 + c_i * cw
            res = f_brk[(lam, bps)]
            ds = res["delta_star_pct"]
            # Color gradient by hurdle difficulty: <10% Teal-Navy, 10-20% Ochre, >=20% Vermilion
            if ds is None or ds >= 20.0:
                bg, fg = "#991B1B", "#FFFFFF"
            elif ds >= 10.0:
                bg, fg = "#B45309", "#FFFFFF"
            else:
                bg, fg = "#1D3557", "#FFFFFF"
            parts.append(f'<rect x="{cx+1.5:.1f}" y="{cy+1.5:.1f}" width="{cw-3:.1f}" height="{ch-3:.1f}" rx="3" fill="{bg}"/>')
            d_txt = ">99%" if ds is None else f"δ* = {ds:.1f}%"
            alt_s = "vs Pure RF" if res["best_alt_regime"] == "Pure Public RF" else "vs No Mand."
            parts.append(f'<text x="{cx+cw/2:.1f}" y="{cy+ch/2-1.5:.1f}" font-size="6.6" font-weight="700" fill="{fg}" text-anchor="middle">{d_txt}</text>')
            parts.append(f'<text x="{cx+cw/2:.1f}" y="{cy+ch/2+9.0:.1f}" font-size="5.4" fill="{fg}" opacity="0.90" text-anchor="middle">{alt_s}</text>')
    for c_i, bps in enumerate(bpss):
        cx = gx0 + c_i * cw + cw / 2
        parts.append(f'<text x="{cx:.1f}" y="{gy0+gh+13}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle">{bps} bps</text>')
    parts.append(f'<text x="{gx0+gw/2:.1f}" y="{gy0+gh+26}" font-size="7.0" font-weight="600" fill="{DARK}" text-anchor="middle">Private Surety Marginal Capital Cost c_cap (bps/yr)</text>')
    parts.append(f'<text x="15" y="{gy0+gh/2:.1f}" font-size="7.0" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 15 {gy0+gh/2:.1f})">Consumer Risk Weight λ_cons</text>')
    ds_10_25 = [r["delta_star_pct"] for r in ss["breakeven_delta_star_contour_mn_034"] if r["c_cap_bps"] >= 10 and r["delta_star_pct"] is not None]
    int_rows = {r["c_cap_bps"]: r["breakeven_delta_inc_pct"] for r in ss["intensive_margin_hike_12k_to_30k_breakeven"]}
    parts.append(f'<rect x="12" y="295" width="320" height="36" rx="4" fill="#F8FAFC" stroke="{GRID}" stroke-width="0.9"/>')
    parts.append(f'<text x="172" y="308.0" font-size="5.6" font-weight="700" fill="{VERM}" text-anchor="middle">At 10–25 bps, Surety needs δ* = {min(ds_10_25):.1f}%–{max(ds_10_25):.1f}% (MN 0.34%); VA (0.07%) &gt; 99%</text>')
    parts.append(f'<text x="172" y="321.0" font-size="5.3" fill="{MUTED}" text-anchor="middle">Intensive $12k→$30k hike needs Δδ* = {int_rows[5]:.1f}% (5 bps), {int_rows[10]:.1f}% (10 bps), {int_rows[25]:.1f}% (25 bps).</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: UNIFIED MN 0.34% SYMMETRIC Procedural Litigation Plane (C_litig^RF x C_litig^Bond)
    f_sym = {(r["C_litig_rf_usd"], r["C_litig_bond_usd"]): r["rbc_10bps_api"] for r in ss["frontier_symmetric_litig_rf_x_bond_mn_034"]}
    parts.append(f'<text x="354" y="18" font-size="9.8" font-weight="700" fill="{DARK}">b   Symmetric Procedural Plane: Public vs. Bond Courts</text>')
    parts.append(f'<text x="366" y="31" font-size="6.7" fill="{MUTED}">MN DLI actual θ₀=0.34% (λ=1.75, 10 bps, δ=10%): court barriers dominate</text>')

    clits_rf = [10000, 5000, 2500, 0]
    clits_bd = [0, 2500, 5000, 10000]
    hx0, hy0, hw, hh = 414, 52, 252, 180
    cw2 = hw / len(clits_bd)
    ch2 = hh / len(clits_rf)

    def _clbl(v: int) -> str:
        return "$0" if v == 0 else (f"${v/1000:.1f}k" if v % 1000 else f"${v//1000}k")

    for r_i, c_rf in enumerate(clits_rf):
        cy = hy0 + r_i * ch2
        parts.append(f'<text x="{hx0-6}" y="{cy+ch2/2+2.5:.1f}" font-size="6.5" font-weight="600" fill="{DARK}" text-anchor="end">{_clbl(c_rf)}</text>')
        for c_i, c_bd in enumerate(clits_bd):
            cx = hx0 + c_i * cw2
            res = f_sym[(c_rf, c_bd)]
            bg, fg, short = REG_COLORS[res["winner"]]
            parts.append(f'<rect x="{cx+1.5:.1f}" y="{cy+1.5:.1f}" width="{cw2-3:.1f}" height="{ch2-3:.1f}" rx="3" fill="{bg}"/>')
            tag = ""
            if c_rf == 0 and c_bd == 5000:
                ws_wa = res["W_priv"]
                tag = f"WA RCW (−${abs(ws_wa):.2f})" if ws_wa < 0 else f"WA RCW (+${ws_wa:.2f})"
            elif c_rf == 5000 and c_bd == 0:
                tag = "VA / MN"
            elif c_rf == 0 and c_bd == 0:
                tag = "MD / Clean"
            parts.append(f'<text x="{cx+cw2/2:.1f}" y="{cy+ch2/2-(4.5 if tag else 1.5):.1f}" font-size="6.2" font-weight="700" fill="{fg}" text-anchor="middle">{short}</text>')
            sub_txt = "$0" if res["winner"] == "No Mandate" else f"+${res['W_winner']:.1f}"
            parts.append(f'<text x="{cx+cw2/2:.1f}" y="{cy+ch2/2+(4.5 if tag else 8.5):.1f}" font-size="5.5" fill="{fg}" opacity="0.92" text-anchor="middle">{sub_txt}</text>')
            if tag:
                parts.append(f'<text x="{cx+cw2/2:.1f}" y="{cy+ch2/2+13.5:.1f}" font-size="5.0" font-weight="700" fill="#FDE68A" text-anchor="middle">{tag}</text>')
    for c_i, c_bd in enumerate(clits_bd):
        cx = hx0 + c_i * cw2 + cw2 / 2
        parts.append(f'<text x="{cx:.1f}" y="{hy0+hh+13}" font-size="6.6" font-weight="600" fill="{DARK}" text-anchor="middle">{_clbl(c_bd)}</text>')
    parts.append(f'<text x="{hx0+hw/2:.1f}" y="{hy0+hh+26}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle">Private Bond Judicial Litigation Cost C_bond (WA RCW 18.27.040(3))</text>')
    parts.append(f'<text x="360" y="{hy0+hh/2:.1f}" font-size="6.8" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 360 {hy0+hh/2:.1f})">Public-RF Judgment Cost C_RF</text>')

    # Clean Policy Banner centering on RCW 18.27.040(6) Settlement vs. Fee-Shifting & Type-I Exclusion!
    pr_r = ss["procedural_reform_gains_mn_034"]["range_rounded_usd"]
    rcw100 = next(r for r in ss["rcw_18_27_040_6_settlement_vs_fee_shifting"] if int(r["phi_pct"]) == 100)
    t1_20 = next(r for r in ss["type1_exclusion_sensitivity_mn_034"] if r["false_exclusion_pct"] == 2.0)
    parts.append(f'<rect x="358" y="274" width="310" height="39" rx="4" fill="#ECFDF5" stroke="{TEAL}" stroke-width="0.9"/>')
    parts.append(f'<text x="513" y="285.0" font-size="5.5" font-weight="700" fill="{TEAL}" text-anchor="middle">RCW 18.27.040(6): Pretrial Settlement (+${rcw100["mn_actual_034_pretrial_settlement_W"]:.2f}) vs. Pure Fee-Shifting (−${abs(rcw100["mn_actual_034_pure_fee_shifting_W"]):.2f} at 100%)</text>')
    parts.append(f'<text x="513" y="295.5" font-size="5.35" font-weight="600" fill="{DARK}" text-anchor="middle">Admin. Adjudication Reform: +${pr_r[0]}–${pr_r[1]}/yr · Type-I Exclusion (0.25–2%): 10-bps δ* up to {t1_20["delta_star_10bps_pct"]:.1f}%</text>')
    parts.append(f'<text x="513" y="306.0" font-size="5.15" fill="{MUTED}" text-anchor="middle">Note: Paper-to-API filing saves ~$7/yr before state IT cost; Active-Choice requires risk-rated pricing (Handel, 2013)</text>')

    leg_items = [("No Mandate", "#E2E8F0"), ("Pure Public RF", "#0F766E"), ("Private Surety", "#1D3557")]
    lx = 388
    for lbl, col in leg_items:
        parts.append(f'<rect x="{lx}" y="{h-16}" width="8" height="8" rx="1.5" fill="{col}" stroke="{SLATE}" stroke-width="0.4"/>')
        parts.append(f'<text x="{lx+11}" y="{h-9.5}" font-size="6.1" fill="{DARK}">{lbl}</text>')
        lx += 92
    return svg_wrap(w, h, "\n".join(parts))


# ---------------------------------------------------------------------------
# ONLINE APPENDIX FIGURE A2: WA SDID Ridge Regularization & Lee (2009) Breakdown Frontier
# ---------------------------------------------------------------------------
def build_figA2(m: dict) -> str:
    w, h = 680, 320
    up = m["paper_a_b_gold_standard_upgrades"]
    wr = up["wa_sdid_ridge_sensitivity"]
    rg = wr["ridge_grid"]
    lee = up["fuzzy_rd_2sls_late"]["switching"]["lee_2009_exact_binary_trimming_bounds"]
    brk_c = lee["breakdown_frontier_curve"]
    boot_l = lee["cluster_bootstrap_1000_joint_q"]

    parts: List[str] = []
    # Panel a: WA SDID Ridge Regularization Trajectory (moved cleanly from main Fig 4b!)
    parts.append(f'<text x="12" y="18" font-size="9.6" font-weight="700" fill="{DARK}">a   WA SDID Ridge Regularization Stability (1×→10×)</text>')
    parts.append(f'<text x="24" y="31" font-size="6.6" fill="{MUTED}">Expanding effective donor pool (N_eff) keeps τ_WA stable (pre_rmspe 8.6%→11.7%)</text>')

    bx2, by2, bw2, bh2 = 48, 52, 248, 206
    pts_r = rg + [{"label": "Drop AR", "tau_wa": wr["drop_AR"]["tau_wa"], "effective_donors_Neff": wr["drop_AR"]["effective_donors_Neff"]}]
    x_cats = [bx2 + bw2 * (i + 0.55) / len(pts_r) for i in range(len(pts_r))]
    ymin_t, ymax_t = -0.040, 0.010
    def sy_t(v: float) -> float: return by2 + bh2 * (ymax_t - max(ymin_t, min(ymax_t, v))) / (ymax_t - ymin_t)
    def sy_n(v: float) -> float: return by2 + bh2 * (24.0 - max(0.0, min(24.0, v))) / 24.0
    parts.append(f'<rect x="{bx2}" y="{sy_t(0.010):.1f}" width="{bw2}" height="{sy_t(-0.030)-sy_t(0.010):.1f}" fill="#ECFDF5" opacity="0.55"/>')
    for yv in (-0.04, -0.03, -0.02, -0.01, 0.00):
        gy = sy_t(yv)
        is0 = abs(yv) < 1e-6
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{bx2}" y1="{gy:.1f}" x2="{bx2+bw2}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.85" if is0 else "0.55"}"{dash}/>')
        if yv in (-0.04, -0.02, 0.00):
            parts.append(f'<text x="{bx2-4}" y="{gy+2.3:.1f}" font-size="6.1" fill="{NAVY}" text-anchor="end">{yv:+.2f}</text>')
    for nv in (0, 10, 20):
        gn = sy_n(nv)
        parts.append(f'<text x="{bx2+bw2+4}" y="{gn+2.2:.1f}" font-size="6.0" fill="{TEAL}">{nv}</text>')
    parts.append(f'<line x1="{bx2}" y1="{by2+bh2}" x2="{bx2+bw2}" y2="{by2+bh2}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{bx2}" y1="{by2}" x2="{bx2}" y2="{by2+bh2}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{bx2+bw2}" y1="{by2}" x2="{bx2+bw2}" y2="{by2+bh2}" stroke="{TEAL}" stroke-width="0.7" opacity="0.6"/>')
    x_sep = 0.5 * (x_cats[4] + x_cats[5])
    parts.append(f'<line x1="{x_sep:.1f}" y1="{by2+3}" x2="{x_sep:.1f}" y2="{by2+bh2-3}" stroke="{GRID}" stroke-width="0.9" stroke-dasharray="2.5,2"/>')
    for i, r in enumerate(pts_r):
        ne = r["effective_donors_Neff"]
        yh = by2 + bh2 - sy_n(ne)
        parts.append(f'<rect x="{x_cats[i]-11:.1f}" y="{sy_n(ne):.1f}" width="22" height="{max(2.0, yh):.1f}" rx="1.4" fill="{TEAL}" opacity="0.28"/>')
        parts.append(f'<text x="{x_cats[i]:.1f}" y="{sy_n(ne)-3.0:.1f}" font-size="5.5" font-weight="600" fill="{TEAL}" text-anchor="middle">{ne:.1f}</text>')
    tau_pts = [(x_cats[i], sy_t(rg[i]["tau_wa"])) for i in range(len(rg))]
    parts.append(poly_svg(tau_pts, NAVY, "2.0"))
    for i, r in enumerate(pts_r):
        col = VERM if i == 5 else NAVY
        yt = sy_t(r["tau_wa"])
        parts.append(f'<circle cx="{x_cats[i]:.1f}" cy="{yt:.1f}" r="3.4" fill="{col}"/>')
        dy_t = -7.0 if i != 1 else 11.5
        parts.append(f'<text x="{x_cats[i]:.1f}" y="{yt+dy_t:.1f}" font-size="5.6" font-weight="700" fill="{col}" text-anchor="middle" paint-order="stroke" stroke="#FFFFFF" stroke-width="2.0">{r["tau_wa"]:+.3f}</text>')
        lbl_x = r["label"].replace("x_ridge", "×")
        parts.append(f'<text x="{x_cats[i]:.1f}" y="{by2+bh2+12}" font-size="6.0" font-weight="{"700" if i==5 else "500"}" fill="{DARK}" text-anchor="middle">{esc(lbl_x)}</text>')
    parts.append(f'<text x="15" y="{by2+bh2/2:.1f}" font-size="6.4" font-weight="600" fill="{NAVY}" text-anchor="middle" transform="rotate(-90 15 {by2+bh2/2:.1f})">WA τ_SDID (log)</text>')
    parts.append(f'<text x="326" y="{by2+bh2/2:.1f}" font-size="6.3" font-weight="600" fill="{TEAL}" text-anchor="middle" transform="rotate(90 326 {by2+bh2/2:.1f})">Effective Donors (N_eff)</text>')
    parts.append(f'<text x="14" y="{h-11}" font-size="5.6" fill="{MUTED}">Equal-weight unregularized WA DiD = {wr["equal_weight_did"]["tau_wa"]:+.3f}; micro Fuzzy RD gives sharper ID.</text>')

    parts.append(f'<line x1="342" y1="14" x2="342" y2="{h-12}" stroke="{GRID}" stroke-width="0.9"/>')

    # Panel b: Lee (2009) Breakdown Frontier Curve over Delta P_in in [-3, +3] pp + Cluster Bootstrap!
    parts.append(f'<text x="354" y="18" font-size="9.6" font-weight="700" fill="{DARK}">b   Lee (2009) Selection Breakdown Frontier (LATE)</text>')
    parts.append(f'<text x="366" y="31" font-size="6.6" fill="{MUTED}">Sharp binary LATE bounds vs. ΔP_in &amp; 1,000-draw day-cluster bootstrap (joint q̂)</text>')

    lx0, ly0, lw, lh = 394, 52, 268, 206
    ymin_l, ymax_l = -8.0, 22.0
    def lx_p(dp: float) -> float: return lx0 + lw * (dp + 3.2) / 6.4
    def ly_p(v: float) -> float: return ly0 + lh * (ymax_l - max(ymin_l, min(ymax_l, v))) / (ymax_l - ymin_l)
    for yv in (-5, 0, 5, 10, 15, 20):
        gy = ly_p(yv)
        is0 = (yv == 0)
        dash = ' stroke-dasharray="3,2"' if is0 else ""
        parts.append(f'<line x1="{lx0}" y1="{gy:.1f}" x2="{lx0+lw}" y2="{gy:.1f}" stroke="{DARK if is0 else GRID}" stroke-width="{"0.9" if is0 else "0.55"}"{dash}/>')
        parts.append(f'<text x="{lx0-5}" y="{gy+2.3:.1f}" font-size="6.0" fill="{SLATE}" text-anchor="end">{yv:+d}</text>')
    for xv in (-3, -2, -1, 0, 1, 2, 3):
        gx = lx_p(xv)
        parts.append(f'<line x1="{gx:.1f}" y1="{ly0}" x2="{gx:.1f}" y2="{ly0+lh}" stroke="{GRID}" stroke-width="0.55"/>')
        parts.append(f'<text x="{gx:.1f}" y="{ly0+lh+12}" font-size="6.0" fill="{SLATE}" text-anchor="middle">{xv:+d}</text>')
    # Observed 95% CI band of Delta P_in = [obs - 1.96*se, obs + 1.96*se]
    dp_obs = float(lee["delta_p_in_pp"])
    dp_ci_hi = float(lee["reverse_pos_sel_ci95_upper"]["delta_p_in_pp"])
    lo_at_hi = float(lee["reverse_pos_sel_ci95_upper"]["lower_late_pp"])
    dp_brk = float(lee["positive_selection_zero_breakdown"]["delta_p_in_star_pp"])
    se_mult_brk = float(lee["positive_selection_zero_breakdown"]["se_multiples_above_point_est"])
    boot24 = lee["pure_2024_lee_bounds_and_bootstrap"]
    parts.append(f'<rect x="{lx_p(-3.2):.1f}" y="{ly0}" width="{lx_p(min(3.2, dp_ci_hi))-lx_p(-3.2):.1f}" height="{lh}" fill="#EFF6FF" opacity="0.55"/>')
    parts.append(f'<line x1="{lx_p(dp_obs):.1f}" y1="{ly0}" x2="{lx_p(dp_obs):.1f}" y2="{ly0+lh}" stroke="{TEAL}" stroke-width="1.2" stroke-dasharray="3,2"/>')
    parts.append(f'<line x1="{lx_p(dp_brk):.1f}" y1="{ly0}" x2="{lx_p(dp_brk):.1f}" y2="{ly0+lh}" stroke="{VERM}" stroke-width="1.1" stroke-dasharray="2.5,2"/>')
    parts.append(f'<line x1="{lx0}" y1="{ly0+lh}" x2="{lx0+lw}" y2="{ly0+lh}" stroke="{DARK}" stroke-width="0.85"/>')
    parts.append(f'<line x1="{lx0}" y1="{ly0}" x2="{lx0}" y2="{ly0+lh}" stroke="{DARK}" stroke-width="0.85"/>')
    lo_pts = [(lx_p(r["delta_p_in_pp"]), ly_p(r["late_bounds_pp"][0])) for r in brk_c]
    hi_pts = [(lx_p(r["delta_p_in_pp"]), ly_p(r["late_bounds_pp"][1])) for r in brk_c]
    # Shaded identified-set polygon
    poly_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (hi_pts + list(reversed(lo_pts))))
    parts.append(f'<polygon points="{poly_pts}" fill="{NAVY}" fill-opacity="0.16"/>')
    parts.append(poly_svg(hi_pts, NAVY, "1.8", "3,2"))
    parts.append(poly_svg(lo_pts, VERM, "2.1"))
    for x, y in lo_pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{VERM}"/>')
    parts.append(f'<text x="{lx_p(dp_obs)-4:.1f}" y="{ly_p(20.2):.1f}" font-size="5.3" font-weight="700" fill="{TEAL}" text-anchor="end">Obs. ΔP_in = {dp_obs:+.2f} pp</text>')
    parts.append(f'<text x="{lx_p(dp_brk)-4:.1f}" y="{ly_p(18.5):.1f}" font-size="5.1" font-weight="700" fill="{VERM}" text-anchor="end">0-Break {dp_brk:+.2f} pp (+{se_mult_brk:.2f} SE)</text>')
    parts.append(f'<rect x="{lx0+4}" y="{ly0+lh-46}" width="196" height="40" rx="3" fill="#FFFFFF" fill-opacity="0.95" stroke="{GRID}" stroke-width="0.7"/>')
    parts.append(f'<text x="{lx0+8}" y="{ly0+lh-35}" font-size="5.0" font-weight="700" fill="{DARK}">Day-Cluster Bootstraps (B=1,000, joint q̂):</text>')
    parts.append(f'<text x="{lx0+8}" y="{ly0+lh-25}" font-size="4.8" fill="{NAVY}">RD-DiD FE lo [p5,p50]: [{boot_l["late_lower_p025_p05_p50_pp"][1]:+.2f}, {boot_l["late_lower_p025_p05_p50_pp"][2]:+.2f}] ({boot_l["share_draws_lower_gt_zero_pct"]:.1f}%&gt;0, 1s p={boot_l["one_sided_bootstrap_p"]:.3f})</text>')
    parts.append(f'<text x="{lx0+8}" y="{ly0+lh-15}" font-size="4.8" fill="{TEAL}">Pure 2024 (ΔP={boot24["delta_p_in_pure24_pp"]:+.2f}, p={boot24["p_delta_p_in_pure24"]:.2f}): {boot24["share_draws_lower_gt_zero_pct"]:.1f}%&gt;0 (1s p={boot24["one_sided_bootstrap_p"]:.3f})</text>')
    im95_yd = lee["imbens_manski_2004_95ci_fixed_q"]["late_joint_yd_ci95_pp"]
    parts.append(f'<text x="{lx0+8}" y="{ly0+lh-7}" font-size="4.6" fill="{MUTED}">Fixed-q Imbens-Manski 95% CI (RD-DiD): [{im95_yd[0]:+.2f}, {im95_yd[1]:+.2f}] pp</text>')
    parts.append(f'<text x="357" y="{ly0+lh/2:.1f}" font-size="6.4" font-weight="600" fill="{DARK}" text-anchor="middle" transform="rotate(-90 357 {ly0+lh/2:.1f})">Tight Switching LATE (pp)</text>')
    parts.append(f'<text x="{lx0+lw/2:.1f}" y="{ly0+lh+26}" font-size="6.5" font-weight="600" fill="{DARK}" text-anchor="middle">Hypothetical Sample-Inclusion Jump ΔP_in (pp)</text>')
    parts.append(f'<text x="354" y="{h-11}" font-size="5.5" fill="{MUTED}">95% CI upper ΔP_in={dp_ci_hi:+.2f} pp yields exact {lo_at_hi:+.2f} pp lower bound; shaded blue = ΔP_in 95% CI.</text>')
    return svg_wrap(w, h, "\n".join(parts))


def main() -> None:
    m = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    for stem, builder in [
        ("fig1_wa_dual_rd_binned", build_fig1),
        ("fig2_ericson_tenure_and_rider_mechanism", build_fig2),
        ("fig3_carrier_flows_and_mga_isolation", build_fig3),
        ("fig4_macro_external_validity_and_w2_1099", build_fig4),
        ("fig5_sufficient_statistics_frontier", build_fig5),
        ("figA1_nes_1099_pretrend_falsification", build_figA1),
        ("figA2_wa_sdid_ridge_and_lee_breakdown", build_figA2),
    ]:
        render_triplet(stem, builder(m))


if __name__ == "__main__":
    main()
