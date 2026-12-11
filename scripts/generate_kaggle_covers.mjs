#!/usr/bin/env node
/**
 * CompBond Open Data — CAVS 2.0 Kaggle Dataset Cover Generator
 * ============================================================
 * Renders 2:1 (1200x600 @2x = 2400x1200 Retina PNG) Hybrid Journal Paper covers
 * matching CompBond's CAVS 2.0 academic design system, pulling live empirical values
 * directly from the repository's verified CSV tables.
 *
 * Outputs:
 *   1. kaggle-verticals/us-workplace-safety-wages-osha-panel/dataset-cover.png
 *   2. assets/dataset-cover-flagship.png
 */
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const CHROME_PATH =
  process.env.CHROME_PATH ||
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

const T = {
  paper: "#FAF9F6",
  canvas: "#FFFFFF",
  ink: "#111827",
  inkRule: "#14263C",
  inkSecondary: "#2D3748",
  inkMuted: "#4B5563",
  grid: "#E7E4DC",
  divider: "#D1CCC0",
  regime: "#F3F1EB",
  navy: "#163A5F",
  vermilion: "#B03224",
  teal: "#166159",
  ochre: "#9C6615",
  slate: "#4E6A85",
  navyTint: "#DCE7F3",
  tealTint: "#EFF7F5",
  vermilionTint: "#FDF2F1",
  ochreTint: "#FBF6EC",
};

function esc(s) {
  return String(s ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function readCsv(filePath) {
  const text = fs.readFileSync(filePath, "utf8").trim();
  const lines = text.split(/\r?\n/);
  const headers = parseCsvLine(lines[0]);
  return lines.slice(1).map((line) => {
    const vals = parseCsvLine(line);
    const obj = {};
    headers.forEach((h, i) => {
      obj[h] = vals[i] ?? "";
    });
    return obj;
  });
}

function parseCsvLine(line) {
  const out = [];
  let cur = "";
  let inQ = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === '"') {
      if (inQ && line[i + 1] === '"') {
        cur += '"';
        i++;
      } else {
        inQ = !inQ;
      }
    } else if (ch === "," && !inQ) {
      out.push(cur);
      cur = "";
    } else {
      cur += ch;
    }
  }
  out.push(cur);
  return out;
}

function pearsonR(xs, ys) {
  const n = xs.length;
  const mx = xs.reduce((a, b) => a + b, 0) / n;
  const my = ys.reduce((a, b) => a + b, 0) / n;
  let num = 0, dx = 0, dy = 0;
  for (let i = 0; i < n; i++) {
    const vx = xs[i] - mx;
    const vy = ys[i] - my;
    num += vx * vy;
    dx += vx * vx;
    dy += vy * vy;
  }
  return num / Math.sqrt(dx * dy);
}

function renderCoverShell({ kicker, badge, title, subtitle, bodySvg, footerLeft, footerRight }) {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600" width="1200" height="600">
  <defs>
    <style>
      .serif { font-family: Georgia, "Iowan Old Style", "Times New Roman", serif; }
      .sans  { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "SF Pro Text", Arial, sans-serif; }
      .mono  { font-family: "SF Mono", Menlo, Monaco, Consolas, monospace; font-variant-numeric: tabular-nums; }
      .ptag  { font-size: 11px; font-weight: 700; fill: ${T.inkRule}; letter-spacing: 0.06em; text-transform: uppercase; }
      .th    { font-size: 10.5px; font-weight: 700; fill: ${T.inkRule}; letter-spacing: 0.05em; text-transform: uppercase; }
    </style>
    <pattern id="hatch-red" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="7" height="7" fill="#FADCD8" />
      <line x1="0" y1="0" x2="0" y2="7" stroke="${T.vermilion}" stroke-width="1.8" stroke-opacity="0.52" />
    </pattern>
    <pattern id="hatch-teal" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="7" height="7" fill="#DDF0EC" />
      <line x1="0" y1="0" x2="0" y2="7" stroke="${T.teal}" stroke-width="1.8" stroke-opacity="0.5" />
    </pattern>
  </defs>

  <!-- Hybrid Journal Paper Warm Ground -->
  <rect x="0" y="0" width="1200" height="600" fill="${T.paper}" />

  <!-- Top Booktabs Masthead Rule -->
  <line x1="36" y1="22" x2="1164" y2="22" stroke="${T.inkRule}" stroke-width="3.5" />

  <!-- Kicker & Verified Corpus Stamp -->
  <text x="36" y="46" class="mono" font-size="12" font-weight="700" letter-spacing="0.08em" fill="${T.navy}">${esc(kicker.toUpperCase())}</text>
  <rect x="908" y="30" width="256" height="24" fill="${T.navyTint}" stroke="${T.inkRule}" stroke-width="1.1" />
  <text x="1036" y="46" text-anchor="middle" class="mono" font-size="10.8" font-weight="700" fill="${T.inkRule}">${esc(badge)}</text>

  <!-- Assertive Editorial Title -->
  <text x="36" y="88" class="serif" font-size="31" font-weight="700" fill="${T.ink}" letter-spacing="-0.015em">${esc(title)}</text>
  <text x="36" y="116" class="sans" font-size="15.5" fill="${T.inkSecondary}">${esc(subtitle)}</text>

  <line x1="36" y1="132" x2="1164" y2="132" stroke="${T.divider}" stroke-width="1.1" />

  ${bodySvg}

  <!-- Bottom Booktabs Source & DOI Rule -->
  <line x1="36" y1="548" x2="1164" y2="548" stroke="${T.divider}" stroke-width="1" />
  <text x="36" y="570" class="sans" font-size="12" fill="${T.inkMuted}">${esc(footerLeft)}</text>
  <text x="1164" y="570" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="${T.inkRule}">${esc(footerRight)}</text>
  <line x1="36" y1="584" x2="1164" y2="584" stroke="${T.inkRule}" stroke-width="2" />
</svg>`;
}

function buildVertical2Cover() {
  const pkg = path.join(ROOT, "kaggle-verticals", "us-workplace-safety-wages-osha-panel");
  const soii = readCsv(path.join(pkg, "bls-soii-46-naics-injury-panel-2021-2025.csv"));
  const cs = readCsv(path.join(pkg, "state-wage-inflation-and-wc-adequacy-2019-2026.csv"));

  const s25 = soii.filter((r) => r.year === "2025");
  const pickCodes = [
    ["492", "492 · Couriers & Messengers"],
    ["481", "481 · Air Transportation"],
    ["6231", "6231 · Skilled Nursing"],
    ["6221", "6221 · General Hospitals"],
    ["493", "493 · Warehousing & Storage"],
    ["000000", "000 · U.S. All Private Avg"],
  ];
  const bars = pickCodes.map(([code, lbl]) => {
    const rec = s25.find((r) => r.naics_code === code);
    return {
      code,
      label: lbl,
      trc: Number(rec.trc_rate_per_100_fte),
      dart: Number(rec.dart_rate_per_100_fte),
      sev: Number(rec.severity_share_dart_of_trc_pct),
      isBench: code === "000000",
    };
  });

  // Live verified headline statistics straight from the CSVs
  const meanGrowth = cs.reduce((a, r) => a + Number(r.saww_6yr_cum_growth_pct), 0) / cs.length;
  const rCon = pearsonR(
    cs.map((r) => Number(r.saww_2025_annual_usd)),
    cs.map((r) => Number(r.construction_wage_premium_ratio_2024))
  );
  const st50 = cs.filter((r) => r.state_code !== "DC");
  const rExt = pearsonR(
    st50.map((r) => Number(r.compbond_rate_multiplier)),
    st50.map((r) => Number(r.oregon_dcbs_2024_index_usd))
  );
  const s25Leaf = s25.filter((r) => r.is_leaf_industry === "true");
  const rSev = pearsonR(
    s25Leaf.map((r) => Number(r.trc_rate_per_100_fte)),
    s25Leaf.map((r) => Number(r.severity_share_dart_of_trc_pct))
  );

  // Left Panel: Scaled Horizontal Layered Bar Chart (x=36..726, y=148..532)
  const p = { left: 264, right: 618, top: 202, bottom: 484, maxV: 9.5 };
  const sx = (v) => p.left + (v / p.maxV) * (p.right - p.left);
  const rowH = (p.bottom - p.top) / bars.length;

  const kpis = [
    {
      tag: "WAGE INFLATION (n = 51)",
      val: `+${meanGrowth.toFixed(1)}%`,
      sub: "6-Yr Mean SAWW (2019–25)",
      meta: "2026 Q2 US National: $1,500/wk",
      col: T.teal,
      tint: T.tealTint,
    },
    {
      tag: "CONSTRUCTION PREMIUM",
      val: `r = ${rCon.toFixed(2).replace("-", "−")}`,
      sub: "Inverse Wage-Level Slope",
      meta: "HC3 p = 1.49e-15 (n = 51)",
      col: T.ochre,
      tint: T.ochreTint,
    },
    {
      tag: "EXTERNAL VALIDITY",
      val: `r = +${rExt.toFixed(2)}`,
      sub: "Oregon DCBS CY 2024 Index",
      meta: "Spearman ρ = +0.847 (n = 50)",
      col: T.navy,
      tint: T.navyTint,
    },
    {
      tag: "SEVERITY COUPLING",
      val: `r = +${rSev.toFixed(2)}`,
      sub: "TRC vs. DART/TRC Share",
      meta: "HC3 p = 0.0061 (43 NAICS leaves)",
      col: T.vermilion,
      tint: T.vermilionTint,
    },
  ];

  const bodySvg = `
    <!-- Panel A: 2025 BLS SOII Injury Frequency & Disabling Share (x=36..732, y=148..534) -->
    <rect x="36" y="148" width="696" height="386" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
    <text x="52" y="172" class="ptag">2025 BLS SOII INJURY FREQUENCY (TRC) &amp; DISABLING SEVERITY (DART / TRC)</text>

    <!-- Inline Dual-Encoded Legend -->
    <g transform="translate(468, 181)">
      <rect x="0" y="0" width="13" height="10" fill="${T.vermilion}" />
      <text x="18" y="9" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">DART (Disabling)</text>
      <rect x="132" y="0" width="13" height="10" fill="${T.navyTint}" stroke="${T.navy}" stroke-width="1.1" />
      <text x="150" y="9" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">Total TRC</text>
    </g>

    <!-- X Gridlines -->
    ${[0, 2, 4, 6, 8]
      .map((t) => {
        const x = sx(t);
        return `
          <line x1="${x.toFixed(1)}" y1="${p.top}" x2="${x.toFixed(1)}" y2="${p.bottom}" stroke="${t === 0 ? T.ink : T.grid}" stroke-width="${t === 0 ? "1.4" : "0.9"}" />
          <text x="${x.toFixed(1)}" y="${p.bottom + 18}" text-anchor="middle" class="mono" font-size="11" fill="${T.inkMuted}">${t.toFixed(0)}</text>
        `;
      })
      .join("")}
    <!-- US Private Avg vertical dashed benchmark -->
    <line x1="${sx(2.3).toFixed(1)}" y1="${p.top}" x2="${sx(2.3).toFixed(1)}" y2="${p.bottom}" stroke="${T.inkRule}" stroke-width="1.3" stroke-dasharray="4 3" />

    <!-- Layered Bars -->
    ${bars
      .map((b, i) => {
        const cy = p.top + (i + 0.5) * rowH;
        const wTrc = sx(b.trc) - p.left;
        const wDart = sx(b.dart) - p.left;
        const trcFill = b.isBench ? T.regime : T.navyTint;
        const trcStroke = b.isBench ? T.slate : T.navy;
        const dartFill = b.isBench ? T.slate : T.vermilion;
        return `
          <text x="${p.left - 12}" y="${(cy + 4.5).toFixed(1)}" text-anchor="end" class="sans" font-size="12.5" font-weight="${b.isBench ? "700" : "600"}" fill="${b.isBench ? T.inkRule : T.ink}">${esc(b.label)}</text>
          <rect x="${p.left}" y="${(cy - 11).toFixed(1)}" width="${wTrc.toFixed(1)}" height="22" fill="${trcFill}" stroke="${trcStroke}" stroke-width="1.1" />
          <rect x="${p.left}" y="${(cy - 11).toFixed(1)}" width="${wDart.toFixed(1)}" height="22" fill="${dartFill}" />
          <text x="${(p.left + wTrc + 10).toFixed(1)}" y="${(cy + 4.5).toFixed(1)}" class="mono" font-size="12.2">
            <tspan font-weight="700" fill="${b.isBench ? T.inkRule : T.ink}">${b.trc.toFixed(1)}</tspan>
            <tspan fill="${T.inkMuted}"> (${b.sev.toFixed(0)}%)</tspan>
          </text>
        `;
      })
      .join("")}
    <line x1="${p.left}" y1="${p.bottom}" x2="${p.right}" y2="${p.bottom}" stroke="${T.ink}" stroke-width="1.4" />
    <text x="${((p.left + p.right) / 2).toFixed(1)}" y="${p.bottom + 38}" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">Nonfatal Incidence Rate per 100 FTE · Panel FE Trend: −0.183 TRC/yr (p = 3.59e-05)</text>

    <!-- Panel B: 2x2 Booktabs Econometric Proof Grid (x=750..1164, y=148..534) -->
    ${kpis
      .map((k, idx) => {
        const col = idx % 2;
        const row = Math.floor(idx / 2);
        const bx = 750 + col * 212;
        const by = 148 + row * 199;
        return `
          <rect x="${bx}" y="${by}" width="202" height="187" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
          <rect x="${bx}" y="${by}" width="202" height="5" fill="${k.col}" />
          <rect x="${bx + 12}" y="${by + 16}" width="178" height="22" fill="${k.tint}" />
          <text x="${bx + 20}" y="${by + 31}" class="mono" font-size="10" font-weight="700" fill="${k.col}">${esc(k.tag)}</text>
          <text x="${bx + 16}" y="${by + 96}" class="mono" font-size="${k.val.length >= 10 ? "23.5" : "27.5"}" font-weight="700" fill="${T.ink}">${esc(k.val)}</text>
          <line x1="${bx + 16}" y1="${by + 118}" x2="${bx + 186}" y2="${by + 118}" stroke="${T.grid}" stroke-width="1" />
          <text x="${bx + 16}" y="${by + 141}" class="sans" font-size="12.2" font-weight="700" fill="${T.inkSecondary}">${esc(k.sub)}</text>
          <text x="${bx + 16}" y="${by + 162}" class="mono" font-size="9.5" fill="${T.inkMuted}">${esc(k.meta)}</text>
        `;
      })
      .join("")}
  `;

  return renderCoverShell({
    kicker: "CompBond Open Data · Zenodo DOI 10.5281/zenodo.24745495",
    badge: "791 ROWS · 91 COLUMNS · 1NF",
    title: "US Workplace Safety, Wages & OSHA Panel (2019–2026)",
    subtitle: "BLS QCEW 51-Jurisdiction Wages (through 2026 Q2) · 46 NAICS OSHA Injury Panel · Oregon DCBS & WC Benefit Adequacy",
    bodySvg,
    footerLeft: "Sources: U.S. BLS SOII API v1 & QCEW (2026 Q2) · Oregon DCBS Report 440-2083 · 50-State WC Schedules",
    footerRight: "compbond.com/open-data · SHA-256 Verified · CC BY-SA 4.0",
  });
}

function buildFlagshipCover() {
  const settle = readCsv(path.join(ROOT, "data", "state-settlement-2026.csv"));
  const wc = readCsv(path.join(ROOT, "data", "state-wc-2026.csv"));
  const qcew = readCsv(path.join(ROOT, "data", "panel-bls-qcew-2019-2026.csv"));

  const ttds = settle.map((r) => Number(r.max_weekly_ttd_exact_usd)).sort((a, b) => a - b);
  const spread = (ttds[ttds.length - 1] / ttds[0]).toFixed(2);
  const rExt = pearsonR(
    wc.map((r) => Number(r.rate_multiplier)),
    wc.map((r) => Number(r.oregon_dcbs_2024_index_usd))
  );
  const q19 = qcew.filter((r) => r.period_label === "2019").map((r) => Number(r.total_covered_avg_weekly_wage_usd));
  const q25 = qcew.filter((r) => r.period_label === "2025").map((r) => Number(r.total_covered_avg_weekly_wage_usd));
  const mean19 = q19.reduce((a, b) => a + b, 0) / q19.length;
  const mean25 = q25.reduce((a, b) => a + b, 0) / q25.length;
  const growthPct = (((mean25 - mean19) / mean19) * 100).toFixed(1);

  const tables = [
    ["01–04", "50-State WC, Surety Bonds, Exact-Cent TTD/PPD & Class Codes", "200 rows"],
    ["05", "US Federal & UK Statutory Thresholds (Miller Act, FMCSA, HSE)", "14 rows"],
    ["06–07", "Official BLS QCEW SAWW & 51×9 Longitudinal Panel (2019–2026 Q2)", "509 rows"],
    ["08", "Oregon DCBS CY 2024 Verbatim Premium Rate Ranking (Report 440-2083)", "51 rows"],
    ["09", "BLS SOII 2021–2025 Occupational Injury Panel (DAFW ≤ DART ≤ TRC)", "80 rows"],
    ["10", "2026 Statutory Enforcement Deadlines, Fines & Stop-Work Rules", "25 rows"],
  ];

  const kpis = [
    { tag: "EXACT TTD SPREAD", val: `${spread}×`, sub: "$655 (MS) → $2,431 (IA)", meta: "50-State Median $1,305/wk", col: T.vermilion, tint: T.vermilionTint },
    { tag: "EXTERNAL VALIDITY", val: `r = +${rExt.toFixed(2)}`, sub: "Oregon DCBS CY 2024", meta: "Spearman ρ = +0.847 (n = 50)", col: T.navy, tint: T.navyTint },
    { tag: "6-YR SAWW GROWTH", val: `+${growthPct}%`, sub: "$1,060 → $1,408 / wk", meta: "+4.85% CAGR (2019–2025)", col: T.teal, tint: T.tealTint },
    { tag: "SCHEMA & PARITY", val: "100%", sub: "10 Tables · 879 Rows", meta: "Draft 2020-12 + 20 SHA-256", col: T.ochre, tint: T.ochreTint },
  ];

  const bodySvg = `
    <!-- Panel A: Booktabs Relational Table Architecture (x=36..732, y=148..534) -->
    <rect x="36" y="148" width="696" height="386" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
    <text x="52" y="172" class="ptag">RELATIONAL 1NF CORPUS · 10 VERIFIED TABLES (JOINED BY 2-DIGIT CENSUS FIPS)</text>
    <line x1="52" y1="184" x2="716" y2="184" stroke="${T.inkRule}" stroke-width="1.8" />
    <text x="52" y="203" class="th">Tables</text>
    <text x="122" y="203" class="th">Empirical &amp; Statutory Domain Coverage</text>
    <text x="716" y="203" text-anchor="end" class="th">Records</text>
    <line x1="52" y1="211" x2="716" y2="211" stroke="${T.inkSecondary}" stroke-width="1" />

    ${tables
      .map(([num, desc, cnt], i) => {
        const y = 242 + i * 47;
        return `
          ${i % 2 === 1 ? `<rect x="52" y="${y - 24}" width="664" height="47" fill="${T.paper}" />` : ""}
          <text x="52" y="${y}" class="mono" font-size="13" font-weight="700" fill="${T.navy}">${num}</text>
          <text x="122" y="${y}" class="sans" font-size="13.2" font-weight="600" fill="${T.ink}">${esc(desc)}</text>
          <text x="716" y="${y}" text-anchor="end" class="mono" font-size="12.5" font-weight="700" fill="${T.teal}">${cnt}</text>
          ${i < tables.length - 1 ? `<line x1="52" y1="${y + 16}" x2="716" y2="${y + 16}" stroke="${T.grid}" stroke-width="0.8" />` : ""}
        `;
      })
      .join("")}
    <line x1="52" y1="506" x2="716" y2="506" stroke="${T.inkRule}" stroke-width="1.8" />
    <text x="52" y="525" class="mono" font-size="11" fill="${T.inkMuted}">Keys: state_fips ('01'–'56') · iso_3166_2 ('US-AL'–'US-DC') · Frictionless Data Package v2.2.0</text>

    <!-- Panel B: 2x2 Booktabs Empirical Summary Grid (x=750..1164, y=148..534) -->
    ${kpis
      .map((k, idx) => {
        const col = idx % 2;
        const row = Math.floor(idx / 2);
        const bx = 750 + col * 212;
        const by = 148 + row * 199;
        return `
          <rect x="${bx}" y="${by}" width="202" height="187" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
          <rect x="${bx}" y="${by}" width="202" height="5" fill="${k.col}" />
          <rect x="${bx + 12}" y="${by + 16}" width="178" height="22" fill="${k.tint}" />
          <text x="${bx + 20}" y="${by + 31}" class="mono" font-size="10" font-weight="700" fill="${k.col}">${esc(k.tag)}</text>
          <text x="${bx + 16}" y="${by + 96}" class="mono" font-size="${k.val.length >= 10 ? "23.5" : "27.5"}" font-weight="700" fill="${T.ink}">${esc(k.val)}</text>
          <line x1="${bx + 16}" y1="${by + 118}" x2="${bx + 186}" y2="${by + 118}" stroke="${T.grid}" stroke-width="1" />
          <text x="${bx + 16}" y="${by + 141}" class="sans" font-size="12.2" font-weight="700" fill="${T.inkSecondary}">${esc(k.sub)}</text>
          <text x="${bx + 16}" y="${by + 162}" class="mono" font-size="9.5" fill="${T.inkMuted}">${esc(k.meta)}</text>
        `;
      })
      .join("")}
  `;

  return renderCoverShell({
    kicker: "CompBond Open Data Master Suite · Zenodo Concept DOI 10.5281/zenodo.24745495",
    badge: "10 TABLES · 879 ROWS · v2026.12.4",
    title: "US Workers' Comp, Surety Bonds & BLS Open Data (2019–2026)",
    subtitle: "50-State Statutory TTD/PPD Caps · Surety Limits · BLS QCEW/SOII Panels · Oregon DCBS Rankings & 2026 Compliance Rules",
    bodySvg,
    footerLeft: "Sources: U.S. BLS QCEW & SOII · Oregon DCBS Report 440-2083 · eCFR / State Statutory Schedules · UK HSE",
    footerRight: "compbond.com/open-data · FAIR Compliant · CC BY 4.0",
  });
}

function renderToPng(svg, outPath) {
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "compbond-cover-"));
  try {
    const htmlPath = path.join(tmpDir, "cover.html");
    const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{margin:0;padding:0;box-sizing:border-box;}html,body{width:1200px;height:600px;overflow:hidden;background:${T.paper};-webkit-font-smoothing:antialiased;}</style></head><body>${svg}</body></html>`;
    fs.writeFileSync(htmlPath, html, "utf8");
    fs.mkdirSync(path.dirname(outPath), { recursive: true });
    execFileSync(
      CHROME_PATH,
      [
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        "--window-size=1200,600",
        `--screenshot=${outPath}`,
        `file://${htmlPath}`,
      ],
      { stdio: "pipe" }
    );
    const stat = fs.statSync(outPath);
    console.log(`Generated ${path.relative(ROOT, outPath)} (2400x1200 @2x, ${(stat.size / 1024).toFixed(1)} KB)`);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
}

function buildVertical3Cover() {
  const pkg = path.join(ROOT, "kaggle-verticals", "us-commercial-surety-bond-dmv-rules-2026");
  const t1 = readCsv(path.join(pkg, "state-contractor-license-bonds-2026.csv"));
  const t2 = readCsv(path.join(pkg, "state-auto-dealer-bonds-dmv-2026.csv"));
  const t3 = readCsv(path.join(pkg, "state-dmv-bonded-title-rules-2026.csv"));
  const t4 = readCsv(path.join(pkg, "federal-commercial-surety-statutes-2026.csv"));

  const cMap = Object.fromEntries(t1.map((r) => [r.state_code, r]));
  const dMap = Object.fromEntries(t2.map((r) => [r.state_code, r]));

  const fixedC = t1
    .filter((r) => r.is_percentage_based_bond === "false")
    .map((r) => Number(r.contractor_bond_baseline_usd))
    .sort((a, b) => a - b);
  const allD = t2.map((r) => Number(r.dealer_bond_baseline_usd)).sort((a, b) => a - b);
  const median = (arr) => {
    const m = Math.floor(arr.length / 2);
    return arr.length % 2 ? arr[m] : (arr[m - 1] + arr[m]) / 2;
  };
  const medC = median(fixedC);
  const medD = median(allD);

  const dealerGtC = t1.filter(
    (r) =>
      r.is_percentage_based_bond === "false" &&
      Number(dMap[r.state_code].dealer_bond_baseline_usd) > Number(r.contractor_bond_baseline_usd)
  ).length;
  const dealerGtPct = ((dealerGtC / fixedC.length) * 100).toFixed(1);
  const btOffered = t3.filter((r) => r.bonded_title_offered === "true").length;
  const bt15 = t3.filter((r) => r.title_regime_category === "standard_1_5x").length;
  const bt20 = t3.filter((r) => r.title_regime_category === "strict_2_0x").length;

  const pickStates = [
    ["HI", "Hawaii (HI)"],
    ["AZ", "Arizona (AZ)"],
    ["NV", "Nevada (NV)"],
    ["UT", "Utah (UT)"],
    ["CA", "California (CA)"],
    ["WA", "Washington (WA)"],
  ];
  const rows = [
    ...pickStates.map(([code, label]) => ({
      label,
      dealer: Number(dMap[code].dealer_bond_baseline_usd) / 1000,
      contractor: Number(cMap[code].contractor_bond_baseline_usd) / 1000,
      isBench: false,
    })),
    {
      label: "50-State Median",
      dealer: medD / 1000,
      contractor: medC / 1000,
      isBench: true,
    },
  ];

  const p = { left: 190, right: 598, top: 204, bottom: 484, maxV: 110 };
  const sx = (v) => p.left + (v / p.maxV) * (p.right - p.left);
  const rowH = (p.bottom - p.top) / rows.length;

  const kpis = [
    {
      tag: "DEALER > CONTRACTOR",
      val: `${dealerGtPct}%`,
      sub: `${dealerGtC} of 49 Fixed-USD States`,
      meta: "Median Ratio: 2.5× (ρ = +0.38)",
      col: T.vermilion,
      tint: T.vermilionTint,
    },
    {
      tag: "CONTRACTOR SCOPE",
      val: "H = 18.4",
      sub: "Governance Split (p = 0.0001)",
      meta: "Local $10k · Statewide $15k",
      col: T.navy,
      tint: T.navyTint,
    },
    {
      tag: "DMV BONDED TITLES",
      val: `${btOffered} / 50`,
      sub: `${btOffered * 2}% Statutory (12 Court-Only)`,
      meta: `${bt15} at 1.5× · ${bt20} at 2.0× · CA 1×`,
      col: T.teal,
      tint: T.tealTint,
    },
    {
      tag: "FEDERAL SURETY RULES",
      val: `${t4.length} Rules`,
      sub: "2-Day to 90-Day Clocks",
      meta: "FMCSA · ERISA · CBP · SBA",
      col: T.ochre,
      tint: T.ochreTint,
    },
  ];

  const bodySvg = `
    <!-- Panel A: Auto Dealer vs Contractor Statutory Baselines (x=36..732, y=148..534) -->
    <rect x="36" y="148" width="696" height="386" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
    <text x="52" y="172" class="ptag">STATUTORY ENTRY BASELINE PENAL SUMS ($K USD): AUTO DEALER VS. CONTRACTOR</text>

    <!-- Inline Legend -->
    <g transform="translate(362, 181)">
      <rect x="0" y="0" width="13" height="10" fill="${T.navy}" />
      <text x="18" y="9" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">Auto Dealer Baseline</text>
      <rect x="160" y="0" width="13" height="10" fill="${T.teal}" />
      <text x="178" y="9" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">Contractor License Baseline</text>
    </g>

    <!-- X Gridlines -->
    ${[0, 25, 50, 75, 100]
      .map((t) => {
        const x = sx(t);
        return `
          <line x1="${x.toFixed(1)}" y1="${p.top}" x2="${x.toFixed(1)}" y2="${p.bottom}" stroke="${t === 0 ? T.ink : T.grid}" stroke-width="${t === 0 ? "1.4" : "0.9"}" />
          <text x="${x.toFixed(1)}" y="${p.bottom + 18}" text-anchor="middle" class="mono" font-size="11" fill="${T.inkMuted}">$${t}k</text>
        `;
      })
      .join("")}
    <!-- National Dealer Median Dashed Reference ($50k) -->
    <line x1="${sx(medD / 1000).toFixed(1)}" y1="${p.top}" x2="${sx(medD / 1000).toFixed(1)}" y2="${p.bottom}" stroke="${T.inkRule}" stroke-width="1.2" stroke-dasharray="4 3" />

    <!-- Grouped Horizontal Bars -->
    ${rows
      .map((r, i) => {
        const cy = p.top + (i + 0.5) * rowH;
        const wD = sx(r.dealer) - p.left;
        const wC = sx(r.contractor) - p.left;
        const maxRight = Math.max(p.left + wD, p.left + wC);
        const ratio = (r.dealer / r.contractor).toFixed(1);
        return `
          ${r.isBench ? `<rect x="44" y="${(cy - rowH / 2 + 2).toFixed(1)}" width="678" height="${(rowH - 4).toFixed(1)}" fill="${T.paper}" />` : ""}
          <text x="${p.left - 12}" y="${(cy + 4).toFixed(1)}" text-anchor="end" class="sans" font-size="12.5" font-weight="${r.isBench ? "700" : "600"}" fill="${r.isBench ? T.inkRule : T.ink}">${esc(r.label)}</text>
          <rect x="${p.left}" y="${(cy - 11.5).toFixed(1)}" width="${wD.toFixed(1)}" height="10.5" fill="${r.isBench ? T.inkRule : T.navy}" />
          <rect x="${p.left}" y="${(cy + 1).toFixed(1)}" width="${wC.toFixed(1)}" height="10.5" fill="${r.isBench ? T.ochre : T.teal}" />
          <rect x="${(maxRight + 6).toFixed(1)}" y="${(cy - 9).toFixed(1)}" width="148" height="18" fill="${r.isBench ? T.paper : T.canvas}" />
          <text x="${(maxRight + 10).toFixed(1)}" y="${(cy + 4).toFixed(1)}" class="mono" font-size="11.5">
            <tspan font-weight="700" fill="${T.ink}">$${r.dealer}k / $${r.contractor}k</tspan>
            <tspan fill="${T.inkMuted}"> (${ratio}×)</tspan>
          </text>
        `;
      })
      .join("")}
    <line x1="${p.left}" y1="${p.bottom}" x2="${p.right}" y2="${p.bottom}" stroke="${T.ink}" stroke-width="1.4" />
    <text x="${((p.left + p.right) / 2).toFixed(1)}" y="${p.bottom + 38}" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">Statutory Penal Sum ($K USD) · Ceilings reach $1M Contractor (NC) &amp; $300k Dealer (MD)</text>

    <!-- Panel B: 2x2 Booktabs Empirical Proof Grid (x=750..1164, y=148..534) -->
    ${kpis
      .map((k, idx) => {
        const col = idx % 2;
        const row = Math.floor(idx / 2);
        const bx = 750 + col * 212;
        const by = 148 + row * 199;
        return `
          <rect x="${bx}" y="${by}" width="202" height="187" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
          <rect x="${bx}" y="${by}" width="202" height="5" fill="${k.col}" />
          <rect x="${bx + 12}" y="${by + 16}" width="178" height="22" fill="${k.tint}" />
          <text x="${bx + 20}" y="${by + 31}" class="mono" font-size="9.8" font-weight="700" fill="${k.col}">${esc(k.tag)}</text>
          <text x="${bx + 16}" y="${by + 96}" class="mono" font-size="${k.val.length >= 10 ? "23.5" : "27.5"}" font-weight="700" fill="${T.ink}">${esc(k.val)}</text>
          <line x1="${bx + 16}" y1="${by + 118}" x2="${bx + 186}" y2="${by + 118}" stroke="${T.grid}" stroke-width="1" />
          <text x="${bx + 16}" y="${by + 141}" class="sans" font-size="12" font-weight="700" fill="${T.inkSecondary}">${esc(k.sub)}</text>
          <text x="${bx + 16}" y="${by + 162}" class="mono" font-size="9.4" fill="${T.inkMuted}">${esc(k.meta)}</text>
        `;
      })
      .join("")}
  `;

  return renderCoverShell({
    kicker: "CompBond Open Data · Zenodo DOI 10.5281/zenodo.24745495",
    badge: "168 ROWS · 106 COLS · 50 STATES",
    title: "US Surety Bond, Contractor & DMV Title Data (2026)",
    subtitle: "50-State Contractor License & Auto Dealer Bonds · DMV Bonded Title Regimes · 18 Federal Commercial Surety Statutes",
    bodySvg,
    footerLeft: "Sources: 50-State Contractor Boards, DMV/DOR Bond Forms & eCFR (49 CFR § 387.307, 29 CFR § 2520.104-46, 19 CFR § 113.13)",
    footerRight: "compbond.com/bonds · SHA-256 Verified · CC BY-SA 4.0",
  });
}

function buildVertical4Cover() {
  const pkg = path.join(ROOT, "kaggle-verticals", "us-surety-insurance-switching-rdd-panel");
  const rdPath = path.join(pkg, "wa_li_rd_incumbent_renewals_2022_2025.csv");
  const lines = fs.readFileSync(rdPath, "utf8").trim().split(/\r?\n/);
  const hdr = parseCsvLine(lines[0]);
  const iYear = hdr.indexOf("cohort_year");
  const iDays = hdr.indexOf("days_from_jul1");
  const iLic = hdr.indexOf("license_type");
  const iPre = hdr.indexOf("has_pre_bond");
  const iNaic = hdr.indexOf("pre_naic_code");
  const iSw = hdr.indexOf("switched_naic_at_renewal");
  const runOff = new Set(["0091", "0158-CF", "0084", "2538"]);

  const binW = 15;
  const maxD = 150;
  const nSide = maxD / binW; // 10 bins per side
  const mkBins = () => Array.from({ length: nSide * 2 }, () => ({ n: 0, s: 0, sumD: 0 }));
  const b24 = mkBins();
  const bPlac = mkBins();
  const ptsL24 = [];
  const ptsR24 = [];

  for (let i = 1; i < lines.length; i++) {
    const row = parseCsvLine(lines[i]);
    if (row[iLic] !== "CC" || row[iPre] !== "1") continue;
    if (runOff.has(row[iNaic])) continue;
    const d = Number(row[iDays]);
    if (d < -maxD || d >= maxD) continue;
    const sw = Number(row[iSw]);
    const yr = row[iYear];
    const bIdx = Math.min(nSide * 2 - 1, Math.max(0, Math.floor((d + maxD) / binW)));
    if (yr === "2024") {
      b24[bIdx].n += 1;
      b24[bIdx].s += sw;
      b24[bIdx].sumD += d;
      if (d < 0) ptsL24.push([d, sw * 100]);
      else ptsR24.push([d, sw * 100]);
    } else if (yr === "2022" || yr === "2023") {
      bPlac[bIdx].n += 1;
      bPlac[bIdx].s += sw;
      bPlac[bIdx].sumD += d;
    }
  }

  function olsLine(pts) {
    const n = pts.length;
    const mx = pts.reduce((a, p) => a + p[0], 0) / n;
    const my = pts.reduce((a, p) => a + p[1], 0) / n;
    let num = 0, den = 0;
    for (const [x, y] of pts) {
      num += (x - mx) * (y - my);
      den += (x - mx) * (x - mx);
    }
    const slope = num / den;
    const intercept = my - slope * mx;
    return { slope, intercept };
  }

  const fitL = olsLine(ptsL24);
  const fitR = olsLine(ptsR24);
  const jumpAt0 = fitR.intercept - fitL.intercept;

  const p = { left: 96, right: 706, top: 204, bottom: 482, minX: -150, maxX: 150, minY: 0, maxY: 16 };
  const sx = (x) => p.left + ((x - p.minX) / (p.maxX - p.minX)) * (p.right - p.left);
  const sy = (y) => p.bottom - ((y - p.minY) / (p.maxY - p.minY)) * (p.bottom - p.top);

  const binDots24 = b24
    .map((b, idx) => {
      if (!b.n) return "";
      const x = sx(b.sumD / b.n);
      const y = sy((b.s / b.n) * 100);
      const isRight = idx >= nSide;
      return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4.8" fill="${isRight ? T.vermilion : T.navy}" stroke="${T.canvas}" stroke-width="1.3" />`;
    })
    .join("");

  const binDotsPlac = bPlac
    .map((b) => {
      if (!b.n) return "";
      const x = sx(b.sumD / b.n);
      const y = sy((b.s / b.n) * 100);
      return `<polygon points="${x.toFixed(1)},${(y - 3.6).toFixed(1)} ${(x + 3.6).toFixed(1)},${y.toFixed(1)} ${x.toFixed(1)},${(y + 3.6).toFixed(1)} ${(x - 3.6).toFixed(1)},${y.toFixed(1)}" fill="${T.slate}" fill-opacity="0.6" />`;
    })
    .join("");

  const kpis = [
    {
      tag: "MICRO RENEWALS",
      val: "148,967",
      sub: "2021–24 WA L&I · 0 PII",
      meta: "24.3% Churn · 5.5% Switch",
      col: T.navy,
      tint: T.navyTint,
    },
    {
      tag: "RDD SWITCH JUMP",
      val: `+${jumpAt0.toFixed(2)} pp`,
      sub: "Organic Carrier Switch",
      meta: "Paper A CCT: +5.57 pp (Jul 1)",
      col: T.vermilion,
      tint: T.vermilionTint,
    },
    {
      tag: "RIDER INERTIA",
      val: "95.2%",
      sub: "Exact Same-ID Rider",
      meta: "38,704 Staying Upgrades",
      col: T.teal,
      tint: T.tealTint,
    },
    {
      tag: "CARRIERS & PLACEBO",
      val: "411 · 56.6k",
      sub: "WA Flows · OR CCB Ctrl",
      meta: "11 CSVs · 158 Cols · 19.9 MB",
      col: T.ochre,
      tint: T.ochreTint,
    },
  ];

  const x0 = sx(0);
  const yL0 = sy(fitL.intercept);
  const yR0 = sy(fitR.intercept);
  const midJumpY = (yL0 + yR0) / 2;

  const bodySvg = `
    <!-- Panel A: Binned 2024 Washington July 1 RDD Discontinuity (x=36..732, y=148..534) -->
    <rect x="36" y="148" width="696" height="386" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
    <text x="52" y="172" class="ptag">WA 2SHB 1534 (JULY 1, 2024 · 2.5× BOND SHOCK): ORGANIC CARRIER SWITCHING RDD</text>

    <!-- Inline Legend -->
    <g transform="translate(226, 181)">
      <circle cx="6" cy="5" r="4.2" fill="${T.navy}" />
      <text x="16" y="9" class="sans" font-size="11" font-weight="600" fill="${T.inkSecondary}">2024 Pre-Jul 1</text>
      <circle cx="118" cy="5" r="4.2" fill="${T.vermilion}" />
      <text x="128" y="9" class="sans" font-size="11" font-weight="600" fill="${T.inkSecondary}">2024 Post-Jul 1 (2.5× Bond)</text>
      <polygon points="300,1 304,5 300,9 296,5" fill="${T.slate}" fill-opacity="0.7" />
      <text x="310" y="9" class="sans" font-size="11" font-weight="600" fill="${T.inkMuted}">2022–23 Placebo Years</text>
    </g>

    <!-- Post-July 1 Shaded Regime -->
    <rect x="${x0.toFixed(1)}" y="${p.top}" width="${(p.right - x0).toFixed(1)}" height="${(p.bottom - p.top).toFixed(1)}" fill="${T.vermilionTint}" fill-opacity="0.52" />

    <!-- Y Gridlines -->
    ${[0, 4, 8, 12, 16]
      .map((yv) => {
        const y = sy(yv);
        return `
          <line x1="${p.left}" y1="${y.toFixed(1)}" x2="${p.right}" y2="${y.toFixed(1)}" stroke="${yv === 0 ? T.ink : T.grid}" stroke-width="${yv === 0 ? "1.4" : "0.9"}" />
          <text x="${p.left - 10}" y="${(y + 4).toFixed(1)}" text-anchor="end" class="mono" font-size="11" fill="${T.inkMuted}">${yv}%</text>
        `;
      })
      .join("")}

    <!-- X Gridlines -->
    ${[-150, -100, -50, 0, 50, 100, 150]
      .map((xv) => {
        const x = sx(xv);
        return `
          <line x1="${x.toFixed(1)}" y1="${p.top}" x2="${x.toFixed(1)}" y2="${p.bottom}" stroke="${xv === 0 ? T.vermilion : T.grid}" stroke-width="${xv === 0 ? "2.0" : "0.8"}" ${xv === 0 ? 'stroke-dasharray="5 3"' : ""} />
          <text x="${x.toFixed(1)}" y="${p.bottom + 18}" text-anchor="middle" class="mono" font-size="11" font-weight="${xv === 0 ? "700" : "400"}" fill="${xv === 0 ? T.vermilion : T.inkMuted}">${xv === 0 ? "Jul 1" : (xv > 0 ? `+${xv}d` : `${xv}d`)}</text>
        `;
      })
      .join("")}

    <!-- Local Linear Fits (2024 Left & Right) -->
    <line x1="${sx(-150).toFixed(1)}" y1="${sy(fitL.intercept + fitL.slope * -150).toFixed(1)}" x2="${x0.toFixed(1)}" y2="${yL0.toFixed(1)}" stroke="${T.navy}" stroke-width="2.6" />
    <line x1="${x0.toFixed(1)}" y1="${yR0.toFixed(1)}" x2="${sx(150).toFixed(1)}" y2="${sy(fitR.intercept + fitR.slope * 150).toFixed(1)}" stroke="${T.vermilion}" stroke-width="2.6" />

    <!-- Discontinuity Bracket & Callout -->
    <line x1="${(x0 + 8).toFixed(1)}" y1="${yL0.toFixed(1)}" x2="${(x0 + 8).toFixed(1)}" y2="${yR0.toFixed(1)}" stroke="${T.inkRule}" stroke-width="2" />
    <rect x="${(x0 + 18).toFixed(1)}" y="${(p.bottom - 52).toFixed(1)}" width="184" height="38" rx="3" fill="${T.canvas}" stroke="${T.vermilion}" stroke-width="1.3" />
    <text x="${(x0 + 27).toFixed(1)}" y="${(p.bottom - 35).toFixed(1)}" class="mono" font-size="11.5" font-weight="700" fill="${T.vermilion}">+${jumpAt0.toFixed(2)} pp Switch Jump</text>
    <text x="${(x0 + 27).toFixed(1)}" y="${(p.bottom - 20).toFixed(1)}" class="sans" font-size="10" fill="${T.inkMuted}">Incumbent exit remains flat</text>

    <!-- Data Bins -->
    ${binDotsPlac}
    ${binDots24}

    <!-- Axes & Labels -->
    <line x1="${p.left}" y1="${p.top}" x2="${p.left}" y2="${p.bottom}" stroke="${T.ink}" stroke-width="1.4" />
    <line x1="${p.left}" y1="${p.bottom}" x2="${p.right}" y2="${p.bottom}" stroke="${T.ink}" stroke-width="1.4" />
    <text x="54" y="${((p.top + p.bottom) / 2).toFixed(1)}" transform="rotate(-90 54 ${((p.top + p.bottom) / 2).toFixed(1)})" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">Organic Carrier Switch Rate (%)</text>
    <text x="${((p.left + p.right) / 2).toFixed(1)}" y="${p.bottom + 38}" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">Days from July 1 Predetermined Biennial Renewal Cutoff (15-Day Bins · Excl. 4 Run-Off Books)</text>

    <!-- Panel B: 2x2 Booktabs Empirical Proof Grid (x=750..1164, y=148..534) -->
    ${kpis
      .map((k, idx) => {
        const col = idx % 2;
        const row = Math.floor(idx / 2);
        const bx = 750 + col * 212;
        const by = 148 + row * 199;
        return `
          <rect x="${bx}" y="${by}" width="202" height="187" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
          <rect x="${bx}" y="${by}" width="202" height="5" fill="${k.col}" />
          <rect x="${bx + 12}" y="${by + 16}" width="178" height="22" fill="${k.tint}" />
          <text x="${bx + 20}" y="${by + 31}" class="mono" font-size="9.8" font-weight="700" fill="${k.col}">${esc(k.tag)}</text>
          <text x="${bx + 16}" y="${by + 96}" class="mono" font-size="${k.val.length >= 10 ? "23.5" : "27.5"}" font-weight="700" fill="${T.ink}">${esc(k.val)}</text>
          <line x1="${bx + 16}" y1="${by + 118}" x2="${bx + 186}" y2="${by + 118}" stroke="${T.grid}" stroke-width="1" />
          <text x="${bx + 16}" y="${by + 141}" class="sans" font-size="12" font-weight="700" fill="${T.inkSecondary}">${esc(k.sub)}</text>
          <text x="${bx + 16}" y="${by + 162}" class="mono" font-size="9.4" fill="${T.inkMuted}">${esc(k.meta)}</text>
        `;
      })
      .join("")}
  `;

  return renderCoverShell({
    kicker: "CompBond Open Data · Flagship Paper A · Zenodo DOI 10.5281/zenodo.25044367",
    badge: "177,026 ROWS · 11 CSVs · 0 PII",
    title: "Insurance Churn & Switching: 149K Natural Exp RDD",
    subtitle: "Washington 2SHB 1534 (2.5× Surety Shock) Micro-Panel · 411-Carrier Switching Matrix · Oregon CCB Placebo",
    bodySvg,
    footerLeft: "Sources: WA Dept. of Labor & Industries (m8qx-ubtq, bzff-4fmt), Oregon CCB (g77e-6bhs) & State Recovery Funds",
    footerRight: "compbond.com/developers · SHA-256 Verified · CC BY-SA 4.0",
  });
}

function buildVertical5Cover() {
  const pkg = path.join(ROOT, "kaggle-verticals", "us-construction-labor-border-county-panel");
  const cbp = readCsv(path.join(pkg, "census_cbp_longitudinal_2010_2023.csv"));
  const nes = readCsv(path.join(pkg, "census_nes_nonemployers_2019_2024.csv"));
  const hpi = readCsv(path.join(pkg, "fhfa_state_hpi_quarterly_2000_2026.csv"));

  // Live 2023 Construction (NAICS 23) Partnership/LLC share across 50 states
  const tot23 = {};
  const p23 = {};
  for (const r of cbp) {
    if (r.year === "2023" && r.naics === "23" && r.state_code !== "DC") {
      if (r.lfo === "-") tot23[r.state_code] = Number(r.estabs_total);
      else if (r.lfo === "P") p23[r.state_code] = Number(r.estabs_total);
    }
  }
  const shares = Object.keys(tot23).map((st) => ({
    st,
    pct: (100 * (p23[st] || 0)) / tot23[st],
  }));
  shares.sort((a, b) => a.pct - b.pct);
  const sumP = Object.values(p23).reduce((a, b) => a + b, 0);
  const sumT = Object.values(tot23).reduce((a, b) => a + b, 0);
  const usWeighted = (100 * sumP) / sumT;

  const inst = readCsv(path.join(pkg, "surety_institutional_controls_50states.csv"));
  const stateNames = Object.fromEntries(inst.map((r) => [r.state_code, r.state_name]));
  stateNames.CA = "California ($100k LLC Bond)";
  const top3 = shares.slice(-3).reverse();
  const bot3 = shares.slice(0, 3);
  const bars = [
    ...top3.map((x) => ({ label: `${x.st} · ${stateNames[x.st] || x.st}`, pct: x.pct, kind: "high" })),
    { label: "US · 50-State Weighted Avg", pct: usWeighted, kind: "bench" },
    ...bot3
      .slice()
      .reverse()
      .map((x) => ({ label: `${x.st} · ${stateNames[x.st] || x.st}`, pct: x.pct, kind: x.st === "CA" ? "ca" : "low" })),
  ];

  // Live 1099 nonemployer stats
  let nes19 = 0, nes24 = 0, rcpt24 = 0;
  for (const r of nes) {
    if (r.naics === "23" && r.lfo === "-" && r.nonemp_estabs) {
      if (r.year === "2019") nes19 += Number(r.nonemp_estabs);
      if (r.year === "2024") {
        nes24 += Number(r.nonemp_estabs);
        rcpt24 += Number(r.nonemp_receipts_1000usd);
      }
    }
  }
  const nesGrowth = ((nes24 - nes19) / nes19) * 100;

  // Live FHFA HPI appreciation (2000Q1 -> latest)
  const latestQ = hpi.reduce((m, r) => (r.year_qtr > m ? r.year_qtr : m), "");
  const h00 = {}, hLat = {};
  for (const r of hpi) {
    if (r.year_qtr === "2000Q1") h00[r.state_code] = Number(r.hpi_all_trans);
    if (r.year_qtr === latestQ) hLat[r.state_code] = Number(r.hpi_all_trans);
  }
  const hGrowths = Object.keys(hLat).filter((s) => h00[s]).map((s) => ((hLat[s] / h00[s]) - 1) * 100);
  const meanHpi = hGrowths.reduce((a, b) => a + b, 0) / hGrowths.length;

  const maxV = Math.ceil(Math.max(...bars.map((b) => b.pct)) / 4) * 4;
  const p = { left: 256, right: 642, top: 204, bottom: 484, maxV };
  const sx = (v) => p.left + (v / p.maxV) * (p.right - p.left);
  const rowH = (p.bottom - p.top) / bars.length;

  const kpis = [
    {
      tag: "BORDER-COUNTY DID",
      val: "103 Pairs",
      sub: "10 U.S. State Borders",
      meta: "15,058 QCEW County Rows",
      col: T.navy,
      tint: T.navyTint,
    },
    {
      tag: "CA $100K LLC LOCK-IN",
      val: `${shares[0].pct.toFixed(2)}%`,
      sub: "#1/50 Lowest LLC Share",
      meta: `vs. ${usWeighted.toFixed(2)}% US Weighted (2023)`,
      col: T.vermilion,
      tint: T.vermilionTint,
    },
    {
      tag: "1099 CONSTRUCTION",
      val: `${(nes24 / 1e6).toFixed(2)}M`,
      sub: "2024 Nonemployer Firms",
      meta: `+${nesGrowth.toFixed(1)}% · $${(rcpt24 / 1e6).toFixed(1)}B Receipts`,
      col: T.teal,
      tint: T.tealTint,
    },
    {
      tag: "27-YR FHFA HPI",
      val: `+${meanHpi.toFixed(1)}%`,
      sub: `2000 Q1–${latestQ} Mean`,
      meta: "15 CSVs · 186 Cols · 0 PII",
      col: T.ochre,
      tint: T.ochreTint,
    },
  ];

  const tickStep = maxV <= 20 ? 5 : 4;
  const ticks = [];
  for (let t = 0; t <= maxV; t += tickStep) ticks.push(t);

  const bodySvg = `
    <!-- Panel A: 2023 Construction Partnership/LLC Share Across States (x=36..732, y=148..534) -->
    <rect x="36" y="148" width="696" height="386" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
    <text x="52" y="172" class="ptag">2023 CENSUS CBP CONSTRUCTION (NAICS 23) PARTNERSHIP / LLC SHARE (%)</text>

    <!-- Inline Legend -->
    <g transform="translate(310, 181)">
      <rect x="0" y="0" width="12" height="10" fill="${T.teal}" />
      <text x="17" y="9" class="sans" font-size="11" font-weight="600" fill="${T.inkSecondary}">Top LLC States</text>
      <rect x="116" y="0" width="12" height="10" fill="${T.navy}" />
      <text x="133" y="9" class="sans" font-size="11" font-weight="600" fill="${T.inkSecondary}">U.S. Weighted Mean</text>
      <rect x="260" y="0" width="12" height="10" fill="${T.vermilion}" />
      <text x="277" y="9" class="sans" font-size="11" font-weight="600" fill="${T.inkSecondary}">CA $100k Bond Outlier</text>
    </g>

    <!-- X Gridlines -->
    ${ticks
      .map((t) => {
        const x = sx(t);
        return `
          <line x1="${x.toFixed(1)}" y1="${p.top}" x2="${x.toFixed(1)}" y2="${p.bottom}" stroke="${t === 0 ? T.ink : T.grid}" stroke-width="${t === 0 ? "1.4" : "0.9"}" />
          <text x="${x.toFixed(1)}" y="${p.bottom + 18}" text-anchor="middle" class="mono" font-size="11" fill="${T.inkMuted}">${t}%</text>
        `;
      })
      .join("")}

    <!-- US Mean Dashed Line -->
    <line x1="${sx(usWeighted).toFixed(1)}" y1="${p.top}" x2="${sx(usWeighted).toFixed(1)}" y2="${p.bottom}" stroke="${T.navy}" stroke-width="1.3" stroke-dasharray="4 3" />

    <!-- Horizontal Bars -->
    ${bars
      .map((b, i) => {
        const cy = p.top + (i + 0.5) * rowH;
        const bw = sx(b.pct) - p.left;
        const fill = b.kind === "ca" ? T.vermilion : b.kind === "bench" ? T.navy : b.kind === "high" ? T.teal : T.slate;
        const isHighlight = b.kind === "ca" || b.kind === "bench";
        return `
          ${isHighlight ? `<rect x="44" y="${(cy - rowH / 2 + 2).toFixed(1)}" width="678" height="${(rowH - 4).toFixed(1)}" fill="${b.kind === "ca" ? T.vermilionTint : T.paper}" />` : ""}
          <text x="${p.left - 12}" y="${(cy + 4).toFixed(1)}" text-anchor="end" class="sans" font-size="12" font-weight="${isHighlight ? "700" : "600"}" fill="${b.kind === "ca" ? T.vermilion : T.ink}">${esc(b.label)}</text>
          <rect x="${p.left}" y="${(cy - 10).toFixed(1)}" width="${bw.toFixed(1)}" height="20" fill="${fill}" />
          <text x="${(p.left + bw + 8).toFixed(1)}" y="${(cy + 4).toFixed(1)}" class="mono" font-size="11.5" font-weight="700" fill="${b.kind === "ca" ? T.vermilion : T.ink}">${b.pct.toFixed(2)}%${b.kind === "ca" ? " (#1 Lowest)" : ""}</text>
        `;
      })
      .join("")}

    <line x1="${p.left}" y1="${p.bottom}" x2="${p.right}" y2="${p.bottom}" stroke="${T.ink}" stroke-width="1.4" />
    <text x="${((p.left + p.right) / 2).toFixed(1)}" y="${p.bottom + 38}" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" fill="${T.inkSecondary}">Share of Paid-Employee Construction Establishments Organized as Partnership / LLC (%)</text>

    <!-- Panel B: 2x2 Booktabs Empirical Proof Grid (x=750..1164, y=148..534) -->
    ${kpis
      .map((k, idx) => {
        const col = idx % 2;
        const row = Math.floor(idx / 2);
        const bx = 750 + col * 212;
        const by = 148 + row * 199;
        return `
          <rect x="${bx}" y="${by}" width="202" height="187" fill="${T.canvas}" stroke="${T.grid}" stroke-width="1.2" />
          <rect x="${bx}" y="${by}" width="202" height="5" fill="${k.col}" />
          <rect x="${bx + 12}" y="${by + 16}" width="178" height="22" fill="${k.tint}" />
          <text x="${bx + 20}" y="${by + 31}" class="mono" font-size="9.8" font-weight="700" fill="${k.col}">${esc(k.tag)}</text>
          <text x="${bx + 16}" y="${by + 96}" class="mono" font-size="${k.val.length >= 9 ? "24" : "27.5"}" font-weight="700" fill="${T.ink}">${esc(k.val)}</text>
          <line x1="${bx + 16}" y1="${by + 118}" x2="${bx + 186}" y2="${by + 118}" stroke="${T.grid}" stroke-width="1" />
          <text x="${bx + 16}" y="${by + 141}" class="sans" font-size="12" font-weight="700" fill="${T.inkSecondary}">${esc(k.sub)}</text>
          <text x="${bx + 16}" y="${by + 162}" class="mono" font-size="9.4" fill="${T.inkMuted}">${esc(k.meta)}</text>
        `;
      })
      .join("")}
  `;

  return renderCoverShell({
    kicker: "CompBond Open Data · Sister Paper B · Zenodo DOI 10.5281/zenodo.25046402",
    badge: "113,106 ROWS · 15 CSVs · 0 PII",
    title: "US Construction, 1099 & Border-County Panel (2026)",
    subtitle: "103 Contiguous Border-County Pairs · 14-Yr Census CBP LLC Panel · 3.04M 1099 Nonemployers · 27-Yr FHFA HPI",
    bodySvg,
    footerLeft: "Sources: U.S. Census (CBP, NES, BFS, BPS, Pop), BLS (QCEW, BED), FHFA HPI & 50-State Statutory Audit",
    footerRight: "compbond.com/developers · SHA-256 Verified · CC BY-SA 4.0",
  });
}

renderToPng(
  buildVertical2Cover(),
  path.join(ROOT, "kaggle-verticals", "us-workplace-safety-wages-osha-panel", "dataset-cover.png")
);
renderToPng(
  buildVertical3Cover(),
  path.join(ROOT, "kaggle-verticals", "us-commercial-surety-bond-dmv-rules-2026", "dataset-cover.png")
);
renderToPng(
  buildVertical4Cover(),
  path.join(ROOT, "kaggle-verticals", "us-surety-insurance-switching-rdd-panel", "dataset-cover.png")
);
renderToPng(
  buildVertical5Cover(),
  path.join(ROOT, "kaggle-verticals", "us-construction-labor-border-county-panel", "dataset-cover.png")
);
renderToPng(
  buildFlagshipCover(),
  path.join(ROOT, "assets", "dataset-cover-flagship.png")
);
