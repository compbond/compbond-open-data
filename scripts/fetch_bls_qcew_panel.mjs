#!/usr/bin/env node
/**
 * CompBond Open Data — Reproducible BLS QCEW Panel & SAWW Collector (Pure Public API)
 * ===================================================================================
 * Standalone, zero-dependency Node.js 18+ collector that reproducibly fetches
 * official U.S. Bureau of Labor Statistics (BLS) Quarterly Census of Employment
 * and Wages (QCEW) CSV slices directly from `https://data.bls.gov/cew/data/api/`
 * (zero API key, zero private dependencies).
 *
 * Outputs (Harmonized Relational CSV + JSON parity inside `data/`):
 *   1. data/panel-bls-qcew-2019-2026.{csv,json}
 *      - Balanced 51-jurisdiction (50 states + DC FIPS 11) x 9-period panel
 *        (2019-2025 annual averages + 2026 Q1 + 2026 Q2 = 459 rows).
 *      - Joins Industry 10 (Total Covered, own=0, agg=50) with Private
 *        Construction NAICS 23 (own=5, agg=54).
 *      - Strictly enforces BLS CIPSEA complementary disclosure suppression:
 *        when `disclosure_code === "N"`, sets `construction_disclosure_suppressed=true`
 *        and encodes all six suppressed numeric cells as explicit `null` (never 0).
 *   2. data/bls-saww-2026.{csv,json}
 *      - Joins latest quarterly BLS QCEW 50-state SAWW against exact-cent
 *        statutory TTD ceilings from `data/state-settlement-2026.json`.
 *
 * Usage:
 *   node scripts/fetch_bls_qcew_panel.mjs
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "..");
const dataDir = path.join(rootDir, "data");

const RELEASE_VERSION = "2026.12.7";
const SCHEMA_VERSION = "2.3.0";
const SITE_URL = "https://compbond.com";
const REPO_URL = "https://github.com/compbond/compbond-open-data";
const PUBLISHER = "Prepflora Ltd (UK Company No. 17274007) — CompBond";

const JURISDICTIONS_51 = [
  ["AL", "01", "US-AL", "Alabama", "alabama", "South", "East South Central"],
  ["AK", "02", "US-AK", "Alaska", "alaska", "West", "Pacific"],
  ["AZ", "04", "US-AZ", "Arizona", "arizona", "West", "Mountain"],
  ["AR", "05", "US-AR", "Arkansas", "arkansas", "South", "West South Central"],
  ["CA", "06", "US-CA", "California", "california", "West", "Pacific"],
  ["CO", "08", "US-CO", "Colorado", "colorado", "West", "Mountain"],
  ["CT", "09", "US-CT", "Connecticut", "connecticut", "Northeast", "New England"],
  ["DE", "10", "US-DE", "Delaware", "delaware", "South", "South Atlantic"],
  ["DC", "11", "US-DC", "District of Columbia", "district-of-columbia", "South", "South Atlantic"],
  ["FL", "12", "US-FL", "Florida", "florida", "South", "South Atlantic"],
  ["GA", "13", "US-GA", "Georgia", "georgia", "South", "South Atlantic"],
  ["HI", "15", "US-HI", "Hawaii", "hawaii", "West", "Pacific"],
  ["ID", "16", "US-ID", "Idaho", "idaho", "West", "Mountain"],
  ["IL", "17", "US-IL", "Illinois", "illinois", "Midwest", "East North Central"],
  ["IN", "18", "US-IN", "Indiana", "indiana", "Midwest", "East North Central"],
  ["IA", "19", "US-IA", "Iowa", "iowa", "Midwest", "West North Central"],
  ["KS", "20", "US-KS", "Kansas", "kansas", "Midwest", "West North Central"],
  ["KY", "21", "US-KY", "Kentucky", "kentucky", "South", "East South Central"],
  ["LA", "22", "US-LA", "Louisiana", "louisiana", "South", "West South Central"],
  ["ME", "23", "US-ME", "Maine", "maine", "Northeast", "New England"],
  ["MD", "24", "US-MD", "Maryland", "maryland", "South", "South Atlantic"],
  ["MA", "25", "US-MA", "Massachusetts", "massachusetts", "Northeast", "New England"],
  ["MI", "26", "US-MI", "Michigan", "michigan", "Midwest", "East North Central"],
  ["MN", "27", "US-MN", "Minnesota", "minnesota", "Midwest", "West North Central"],
  ["MS", "28", "US-MS", "Mississippi", "mississippi", "South", "East South Central"],
  ["MO", "29", "US-MO", "Missouri", "missouri", "Midwest", "West North Central"],
  ["MT", "30", "US-MT", "Montana", "montana", "West", "Mountain"],
  ["NE", "31", "US-NE", "Nebraska", "nebraska", "Midwest", "West North Central"],
  ["NV", "32", "US-NV", "Nevada", "nevada", "West", "Mountain"],
  ["NH", "33", "US-NH", "New Hampshire", "new-hampshire", "Northeast", "New England"],
  ["NJ", "34", "US-NJ", "New Jersey", "new-jersey", "Northeast", "Middle Atlantic"],
  ["NM", "35", "US-NM", "New Mexico", "new-mexico", "West", "Mountain"],
  ["NY", "36", "US-NY", "New York", "new-york", "Northeast", "Middle Atlantic"],
  ["NC", "37", "US-NC", "North Carolina", "north-carolina", "South", "South Atlantic"],
  ["ND", "38", "US-ND", "North Dakota", "north-dakota", "Midwest", "West North Central"],
  ["OH", "39", "US-OH", "Ohio", "ohio", "Midwest", "East North Central"],
  ["OK", "40", "US-OK", "Oklahoma", "oklahoma", "South", "West South Central"],
  ["OR", "41", "US-OR", "Oregon", "oregon", "West", "Pacific"],
  ["PA", "42", "US-PA", "Pennsylvania", "pennsylvania", "Northeast", "Middle Atlantic"],
  ["RI", "44", "US-RI", "Rhode Island", "rhode-island", "Northeast", "New England"],
  ["SC", "45", "US-SC", "South Carolina", "south-carolina", "South", "South Atlantic"],
  ["SD", "46", "US-SD", "South Dakota", "south-dakota", "Midwest", "West North Central"],
  ["TN", "47", "US-TN", "Tennessee", "tennessee", "South", "East South Central"],
  ["TX", "48", "US-TX", "Texas", "texas", "South", "West South Central"],
  ["UT", "49", "US-UT", "Utah", "utah", "West", "Mountain"],
  ["VT", "50", "US-VT", "Vermont", "vermont", "Northeast", "New England"],
  ["VA", "51", "US-VA", "Virginia", "virginia", "South", "South Atlantic"],
  ["WA", "53", "US-WA", "Washington", "washington", "West", "Pacific"],
  ["WV", "54", "US-WV", "West Virginia", "west-virginia", "South", "South Atlantic"],
  ["WI", "55", "US-WI", "Wisconsin", "wisconsin", "Midwest", "East North Central"],
  ["WY", "56", "US-WY", "Wyoming", "wyoming", "West", "Mountain"],
];

const AREA_TO_JUR = new Map(JURISDICTIONS_51.map((j) => [`${j[1]}000`, j]));

const PERIODS = [
  { year: 2019, qtr: "a", period_type: "annual", period_label: "2019" },
  { year: 2020, qtr: "a", period_type: "annual", period_label: "2020" },
  { year: 2021, qtr: "a", period_type: "annual", period_label: "2021" },
  { year: 2022, qtr: "a", period_type: "annual", period_label: "2022" },
  { year: 2023, qtr: "a", period_type: "annual", period_label: "2023" },
  { year: 2024, qtr: "a", period_type: "annual", period_label: "2024" },
  { year: 2025, qtr: "a", period_type: "annual", period_label: "2025" },
  { year: 2026, qtr: "1", period_type: "quarterly", period_label: "2026 Q1" },
  { year: 2026, qtr: "2", period_type: "quarterly", period_label: "2026 Q2" },
];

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

function csvEscape(v, decimals) {
  if (v === null || v === undefined) return "";
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "number" && typeof decimals === "number") return v.toFixed(decimals);
  const s = String(v);
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

function parseSlice(text, targetOwn, targetInd, targetAgg, isAnnual) {
  const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 0);
  const hdr = parseCsvLine(lines[0]);
  const c = (name) => hdr.indexOf(name);

  const iArea = c("area_fips");
  const iOwn = c("own_code");
  const iInd = c("industry_code");
  const iAgg = c("agglvl_code");
  const iSize = c("size_code");
  const iDisc = c("disclosure_code");
  const iEstabs = isAnnual ? c("annual_avg_estabs") : c("qtrly_estabs");
  const iEmp = isAnnual ? c("annual_avg_emplvl") : c("month3_emplvl");
  const iWages = isAnnual ? c("total_annual_wages") : c("total_qtrly_wages");
  const iWkly = isAnnual ? c("annual_avg_wkly_wage") : c("avg_wkly_wage");
  const iYoyChg = isAnnual ? c("oty_annual_avg_wkly_wage_chg") : c("oty_avg_wkly_wage_chg");
  const iYoyPct = isAnnual ? c("oty_annual_avg_wkly_wage_pct_chg") : c("oty_avg_wkly_wage_pct_chg");

  const map = new Map();
  let usNational = null;

  for (let i = 1; i < lines.length; i++) {
    const row = parseCsvLine(lines[i]);
    if (row[iOwn] !== targetOwn || row[iInd] !== targetInd || (iSize >= 0 && row[iSize] !== "0")) {
      continue;
    }
    const area = row[iArea];
    if (!isAnnual && targetInd === "10" && area === "US000" && row[iAgg] === "10") {
      usNational = {
        avg_weekly_wage_usd: Number(row[iWkly]),
        yoy_wage_change_usd: Number(row[iYoyChg]),
        yoy_wage_change_pct: Number(row[iYoyPct]),
        covered_employment: Number(row[iEmp]),
        establishments: Number(row[iEstabs]),
      };
      continue;
    }
    if (row[iAgg] !== targetAgg || !AREA_TO_JUR.has(area)) continue;
    const suppressed = iDisc >= 0 && row[iDisc] === "N";
    map.set(area, {
      suppressed,
      estabs: Number(row[iEstabs]),
      emp: suppressed ? null : Number(row[iEmp]),
      wages: suppressed ? null : Number(row[iWages]),
      wkly: suppressed ? null : Number(row[iWkly]),
      yoyChg: suppressed || row[iYoyChg] === "" ? null : Number(row[iYoyChg]),
      yoyPct:
        suppressed || row[iYoyPct] === "" || row[iYoyPct] === undefined
          ? null
          : Number(row[iYoyPct]),
    });
  }
  return { map, usNational };
}

async function fetchText(url) {
  const res = await fetch(url, {
    headers: { "User-Agent": "CompBond-OpenData-Collector/2.3 (https://github.com/compbond/compbond-open-data)" },
  });
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  return await res.text();
}

async function main() {
  const syncedAtIso = new Date().toISOString().slice(0, 10);
  const panelRecords = [];
  let latestPeriodMeta = null;
  let latestInd10Map = null;
  let latestUsNational = null;
  let latestUrl10 = "";

  for (const p of PERIODS) {
    const isAnnual = p.period_type === "annual";
    const u10 = `https://data.bls.gov/cew/data/api/${p.year}/${p.qtr}/industry/10.csv`;
    const u23 = `https://data.bls.gov/cew/data/api/${p.year}/${p.qtr}/industry/23.csv`;
    console.log(`Fetching BLS QCEW ${p.period_label} (Industry 10 + NAICS 23)...`);
    const [t10, t23] = await Promise.all([fetchText(u10), fetchText(u23)]);

    const { map: m10, usNational } = parseSlice(t10, "0", "10", "50", isAnnual);
    const { map: m23 } = parseSlice(t23, "5", "23", "54", isAnnual);

    if (m10.size !== 51) throw new Error(`Period ${p.period_label} ind10 expected 51, got ${m10.size}`);
    if (m23.size !== 51) throw new Error(`Period ${p.period_label} ind23 expected 51, got ${m23.size}`);

    latestPeriodMeta = p;
    latestInd10Map = m10;
    latestUsNational = usNational;
    latestUrl10 = u10;

    for (const [code, fips, iso, name, , region, division] of JURISDICTIONS_51) {
      const area = `${fips}000`;
      const all = m10.get(area);
      const con = m23.get(area);
      if (all.suppressed) throw new Error(`Unexpected total_covered suppression for ${code} ${p.period_label}`);

      const conPayrollSharePct =
        !con.suppressed && all.wages > 0 ? Number(((con.wages / all.wages) * 100).toFixed(2)) : null;
      const conEmpSharePct =
        !con.suppressed && all.emp > 0 ? Number(((con.emp / all.emp) * 100).toFixed(2)) : null;

      panelRecords.push({
        state_code: code,
        state_fips: fips,
        iso_3166_2: iso,
        state_name: name,
        census_region: region,
        census_division: division,
        year: p.year,
        period_type: p.period_type,
        period_label: p.period_label,
        total_covered_avg_weekly_wage_usd: all.wkly,
        total_covered_yoy_wage_chg_pct: all.yoyPct,
        total_covered_employment: all.emp,
        total_covered_establishments: all.estabs,
        total_covered_wages_usd: all.wages,
        construction_disclosure_suppressed: con.suppressed,
        construction_avg_weekly_wage_usd: con.wkly,
        construction_yoy_wage_chg_pct: con.yoyPct,
        construction_employment: con.emp,
        construction_establishments: con.estabs,
        construction_wages_usd: con.wages,
        construction_payroll_share_pct: conPayrollSharePct,
        construction_employment_share_pct: conEmpSharePct,
        provenance_tier: "bls_official_qcew",
        synced_at_iso: syncedAtIso,
        source_api_url: u10,
      });
    }
  }

  panelRecords.sort(
    (a, b) =>
      a.state_fips.localeCompare(b.state_fips) ||
      a.year - b.year ||
      a.period_label.localeCompare(b.period_label)
  );

  const panelFields = Object.keys(panelRecords[0]);
  const panelPayload = {
    dataset: "2019–2026 51-Jurisdiction Longitudinal Panel: Official BLS QCEW All-Industry SAWW & Construction Payroll Exposure",
    dataset_id: "panel-bls-qcew-2019-2026",
    release_version: RELEASE_VERSION,
    schema_version: SCHEMA_VERSION,
    jurisdiction_count: 51,
    period_count: PERIODS.length,
    periods: PERIODS.map((p) => p.period_label),
    source_agency: "U.S. Bureau of Labor Statistics (QCEW Open Data CSV API)",
    synced_at_iso: syncedAtIso,
    license: "https://creativecommons.org/licenses/by/4.0/",
    license_spdx: "CC-BY-4.0",
    publisher: PUBLISHER,
    repository_url: REPO_URL,
    disclaimer:
      "Tier 1 official U.S. Bureau of Labor Statistics QCEW data compiled reproducibly for academic panel econometrics, labor economics, and actuarial workers' compensation exposure modeling.",
    record_count: panelRecords.length,
    fields: panelFields,
    records: panelRecords,
  };

  fs.mkdirSync(dataDir, { recursive: true });
  fs.writeFileSync(
    path.join(dataDir, "panel-bls-qcew-2019-2026.json"),
    `${JSON.stringify(panelPayload, null, 2)}\n`,
    "utf8"
  );
  fs.writeFileSync(
    path.join(dataDir, "panel-bls-qcew-2019-2026.csv"),
    `${panelFields.join(",")}\n${panelRecords.map((r) => panelFields.map((f) => csvEscape(r[f])).join(",")).join("\n")}\n`,
    "utf8"
  );
  console.log(`Wrote data/panel-bls-qcew-2019-2026.{csv,json} (${panelRecords.length} rows).`);

  // Also refresh data/bls-saww-2026.{csv,json} joined to exact-cent TTD caps from data/state-settlement-2026.json
  const settlePath = path.join(dataDir, "state-settlement-2026.json");
  if (fs.existsSync(settlePath) && latestInd10Map && latestPeriodMeta) {
    const settlePayload = JSON.parse(fs.readFileSync(settlePath, "utf8"));
    const sawwRecords = settlePayload.records.map((st) => {
      const bls = latestInd10Map.get(`${st.state_fips}000`);
      const exactTtd = Number(st.max_weekly_ttd_exact_usd.toFixed(2));
      const ratio = Number(((exactTtd / bls.wkly) * 100).toFixed(1));
      return {
        state_code: st.state_code,
        state_fips: st.state_fips,
        iso_3166_2: st.iso_3166_2,
        state_name: st.state_name,
        slug: st.slug,
        census_region: st.census_region,
        census_division: st.census_division,
        bls_period: latestPeriodMeta.period_label,
        bls_avg_weekly_wage_usd: bls.wkly,
        bls_yoy_wage_change_usd: bls.yoyChg,
        bls_yoy_wage_change_pct: bls.yoyPct,
        bls_covered_employment: bls.emp,
        bls_establishments: bls.estabs,
        statutory_max_ttd_usd: exactTtd,
        ttd_cap_to_bls_saww_pct: ratio,
        provenance_tier: "bls_official_qcew",
        synced_at_iso: syncedAtIso,
        source_api_url: latestUrl10,
        canonical_url: `${SITE_URL}/settlement-chart/${st.slug}`,
      };
    });
    const sawwFields = Object.keys(sawwRecords[0]);
    const sawwPayload = {
      dataset: "2026 50-State Official BLS QCEW Average Weekly Wage (SAWW) & Statutory TTD Cap Adequacy Ratio",
      dataset_id: "bls-saww-2026",
      release_version: RELEASE_VERSION,
      schema_version: SCHEMA_VERSION,
      bls_period: latestPeriodMeta.period_label,
      source_agency: "U.S. Bureau of Labor Statistics (QCEW Open Data API)",
      source_api_url: latestUrl10,
      synced_at_iso: syncedAtIso,
      us_national_benchmark: latestUsNational,
      license: "https://creativecommons.org/licenses/by/4.0/",
      license_spdx: "CC-BY-4.0",
      publisher: PUBLISHER,
      record_count: sawwRecords.length,
      fields: sawwFields,
      records: sawwRecords,
    };
    const sawwDecimals = {
      bls_yoy_wage_change_pct: 1,
      statutory_max_ttd_usd: 2,
      ttd_cap_to_bls_saww_pct: 1,
    };
    fs.writeFileSync(
      path.join(dataDir, "bls-saww-2026.json"),
      `${JSON.stringify(sawwPayload, null, 2)}\n`,
      "utf8"
    );
    fs.writeFileSync(
      path.join(dataDir, "bls-saww-2026.csv"),
      `${sawwFields.join(",")}\n${sawwRecords.map((r) => sawwFields.map((f) => csvEscape(r[f], sawwDecimals[f])).join(",")).join("\n")}\n`,
      "utf8"
    );
    console.log(`Wrote data/bls-saww-2026.{csv,json} (${sawwRecords.length} rows, exact-cent TTD).`);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
