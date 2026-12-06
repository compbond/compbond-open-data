#!/usr/bin/env node
/**
 * CompBond Open Data — Reproducible 46-NAICS BLS SOII Collector & Bridge Builder (Pure Public API)
 * ================================================================================================
 * Standalone, zero-dependency Node.js 18+ collector that queries the official
 * U.S. Bureau of Labor Statistics Public Data API v1 (`https://api.bls.gov/publicAPI/v1/timeseries/data/`)
 * for Private Industry (`area=100`, `data_type=3`) nonfatal occupational injury
 * and illness incidence rates per 100 FTE across all 46 NAICS industries
 * (43 mutually exclusive leaf industries + 3 parent aggregate benchmarks) for
 * 2021–2025 (230 industry-year rows).
 *
 * Metrics extracted per industry-year:
 *   - TRC  (case_type=1): Total recordable cases per 100 FTE (`ISU...31100`)
 *   - DART (case_type=2): Days away, restricted work, or transfer (`ISU...32100`)
 *   - DAFW (case_type=3): Days away from work (`ISU...33100`)
 *
 * Outputs inside `data/`:
 *   1. data/bls-soii-injury-rates-2021-2025.{csv,json} (230 rows x 17 cols)
 *   2. data/naics-class-code-bridge-2026.{csv,json}    (atomic 1NF bridge table)
 *
 * Usage:
 *   node scripts/fetch_bls_soii_rates.mjs
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "..");
const dataDir = path.join(rootDir, "data");

const RELEASE_VERSION = "2026.12.7";
const SCHEMA_VERSION = "2.3.0";
const REPO_URL = "https://github.com/compbond/compbond-open-data";
const PUBLISHER = "Prepflora Ltd (UK Company No. 17274007) — CompBond";
const BLS_API_URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/";

// [naics_code, is_leaf_industry, bls_supersector_code, supersector_name, bls_industry_code, industry_name, mapped_compbond_class_codes]
const INDUSTRIES_46 = [
  ["000000", false, "000", "All Private Industry", "000000", "All Private Industry (U.S. Benchmark)", "All Codes"],
  ["111", true, "NRM", "Natural Resources and Mining", "111000", "Crop Production (Agriculture)", "0005; 0042"],
  ["221", true, "TTU", "Trade, Transportation, and Utilities", "221000", "Utilities", "7539; 7520"],
  ["2361", true, "CON", "Construction", "236100", "Residential Building Construction", "5645; 5403"],
  ["2362", true, "CON", "Construction", "236200", "Nonresidential Building Construction", "5403; 5606"],
  ["237", true, "CON", "Construction", "237000", "Heavy and Civil Engineering Construction", "5506; 6003"],
  ["238", false, "CON", "Construction", "238000", "Specialty Trade Contractors", "5183; 5190; 5551"],
  ["2381", false, "CON", "Construction", "238100", "Foundation, Structure, and Building Exterior Contractors", "5213; 5551; 5022"],
  ["238110", true, "CON", "Construction", "238110", "Poured Concrete Foundation and Structure Contractors", "5213; 5221"],
  ["238140", true, "CON", "Construction", "238140", "Masonry Contractors", "5022"],
  ["238160", true, "CON", "Construction", "238160", "Roofing Contractors", "5551"],
  ["238210", true, "CON", "Construction", "238210", "Electrical Contractors and Other Wiring Installation", "5190"],
  ["238220", true, "CON", "Construction", "238220", "Plumbing, Heating, and Air-Conditioning Contractors", "5183; 5537"],
  ["238310", true, "CON", "Construction", "238310", "Drywall and Insulation Contractors", "5445; 5479"],
  ["238320", true, "CON", "Construction", "238320", "Painting and Wall Covering Contractors", "5474"],
  ["238910", true, "CON", "Construction", "238910", "Site Preparation Contractors", "6217"],
  ["311", true, "MFG", "Manufacturing", "311000", "Food Manufacturing", "6504; 2003"],
  ["321", true, "MFG", "Manufacturing", "321000", "Wood Product Manufacturing", "2802; 2731"],
  ["325", true, "MFG", "Manufacturing", "325000", "Chemical Manufacturing", "4825; 4828"],
  ["326", true, "MFG", "Manufacturing", "326000", "Plastics and Rubber Products Manufacturing", "4452; 4459"],
  ["331", true, "MFG", "Manufacturing", "331000", "Primary Metal Manufacturing", "3081; 3004"],
  ["332", true, "MFG", "Manufacturing", "332000", "Fabricated Metal Product Manufacturing", "3066; 3632"],
  ["333", true, "MFG", "Manufacturing", "333000", "Machinery Manufacturing", "3632; 3507"],
  ["336", true, "MFG", "Manufacturing", "336000", "Transportation Equipment Manufacturing", "3808; 3830"],
  ["423", true, "TTU", "Trade, Transportation, and Utilities", "423000", "Merchant Wholesalers, Durable Goods", "8018; 8292"],
  ["424", true, "TTU", "Trade, Transportation, and Utilities", "424000", "Merchant Wholesalers, Nondurable Goods", "8018; 7380"],
  ["444", true, "TTU", "Trade, Transportation, and Utilities", "444000", "Building Material and Garden Equipment Dealers", "8232; 8010"],
  ["4451", true, "TTU", "Trade, Transportation, and Utilities", "445100", "Grocery and Convenience Retailers", "8006; 8033"],
  ["481", true, "TTU", "Trade, Transportation, and Utilities", "481000", "Air Transportation", "7403; 7405"],
  ["484", true, "TTU", "Trade, Transportation, and Utilities", "484000", "Truck Transportation", "7219; 7380"],
  ["485", true, "TTU", "Trade, Transportation, and Utilities", "485000", "Transit and Ground Passenger Transportation", "7382"],
  ["492", true, "TTU", "Trade, Transportation, and Utilities", "492000", "Couriers and Messengers", "7380; 7219"],
  ["493", true, "TTU", "Trade, Transportation, and Utilities", "493000", "Warehousing and Storage", "8292; 8293"],
  ["522", true, "FIA", "Financial Activities", "522000", "Credit Intermediation and Related Activities", "8810; 8742"],
  ["541", true, "PBS", "Professional and Business Services", "541000", "Professional, Scientific, and Technical Services", "8810; 8803; 8820"],
  ["561720", true, "PBS", "Professional and Business Services", "561720", "Janitorial Services", "9014"],
  ["561730", true, "PBS", "Professional and Business Services", "561730", "Landscaping Services", "0042; 9102"],
  ["562", true, "PBS", "Professional and Business Services", "562000", "Waste Management and Remediation Services", "9403"],
  ["621", true, "EHS", "Education and Health Services", "621000", "Ambulatory Health Care Services", "8832"],
  ["6221", true, "EHS", "Education and Health Services", "622100", "General Medical and Surgical Hospitals", "8833"],
  ["6231", true, "EHS", "Education and Health Services", "623100", "Nursing Care Facilities (Skilled Nursing)", "8829"],
  ["6233", true, "EHS", "Education and Health Services", "623300", "Continuing Care Retirement Communities and Assisted Living", "8824; 8829"],
  ["721", true, "LEH", "Leisure and Hospitality", "721000", "Accommodation (Hotels and Motels)", "9052"],
  ["722511", true, "LEH", "Leisure and Hospitality", "722511", "Full-Service Restaurants", "9079"],
  ["722513", true, "LEH", "Leisure and Hospitality", "722513", "Limited-Service Restaurants", "9079"],
  ["8111", true, "OTS", "Other Services", "811100", "Automotive Repair and Maintenance", "8380; 8391"],
];

const YEARS = [2021, 2022, 2023, 2024, 2025];

async function fetchBlsBatch(seriesIds) {
  const res = await fetch(BLS_API_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "User-Agent": "CompBond-OpenData-Collector/2.3 (https://github.com/compbond/compbond-open-data)",
    },
    body: JSON.stringify({
      seriesid: seriesIds,
      startyear: String(YEARS[0]),
      endyear: String(YEARS[YEARS.length - 1]),
    }),
  });
  if (!res.ok) throw new Error(`BLS API HTTP ${res.status}`);
  const json = await res.json();
  if (json.status !== "REQUEST_SUCCEEDED") {
    throw new Error(`BLS API failed: ${JSON.stringify(json.message)}`);
  }
  const map = new Map();
  for (const s of json.Results?.series ?? []) {
    const byYear = new Map();
    for (const pt of s.data ?? []) {
      const val = Number(pt.value);
      if (!Number.isNaN(val)) byYear.set(Number(pt.year), Number(val.toFixed(1)));
    }
    map.set(s.seriesID, byYear);
  }
  return map;
}

function csvEscape(v, decimals) {
  if (v === null || v === undefined) return "";
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "number" && typeof decimals === "number") return v.toFixed(decimals);
  const s = String(v);
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

async function main() {
  const allIds = [];
  for (const [, , sup, , ind6] of INDUSTRIES_46) {
    allIds.push(`ISU${sup}${ind6}31100`, `ISU${sup}${ind6}32100`, `ISU${sup}${ind6}33100`);
  }

  // BLS Public API v1 accepts up to 25 series per POST request
  const merged = new Map();
  for (let i = 0; i < allIds.length; i += 24) {
    const batch = allIds.slice(i, i + 24);
    console.log(`Fetching BLS SOII batch ${Math.floor(i / 24) + 1}/${Math.ceil(allIds.length / 24)} (${batch.length} series)...`);
    const part = await fetchBlsBatch(batch);
    for (const [k, v] of part.entries()) merged.set(k, v);
  }

  const syncedAtIso = new Date().toISOString().slice(0, 10);
  const records = [];

  for (const [naics, isLeaf, sup, superName, ind6, name, mappedCodes] of INDUSTRIES_46) {
    const sidTrc = `ISU${sup}${ind6}31100`;
    const sidDart = `ISU${sup}${ind6}32100`;
    const sidDafw = `ISU${sup}${ind6}33100`;

    for (const year of YEARS) {
      const trc = merged.get(sidTrc)?.get(year) ?? null;
      const dart = merged.get(sidDart)?.get(year) ?? null;
      const dafw = merged.get(sidDafw)?.get(year) ?? null;
      if (trc === null && dart === null && dafw === null) continue;

      records.push({
        naics_code: naics,
        is_leaf_industry: isLeaf,
        bls_supersector_code: sup,
        supersector_name: superName,
        bls_industry_code: ind6,
        industry_name: name,
        mapped_compbond_class_codes: mappedCodes,
        year,
        trc_rate_per_100_fte: trc,
        dart_rate_per_100_fte: dart,
        dafw_rate_per_100_fte: dafw,
        bls_series_id_trc: sidTrc,
        bls_series_id_dart: sidDart,
        bls_series_id_dafw: sidDafw,
        provenance_tier: "bls_official_soii",
        synced_at_iso: syncedAtIso,
        source_api_url: BLS_API_URL,
      });
    }
  }

  const fields = Object.keys(records[0]);
  const payload = {
    dataset: "2021–2025 Official BLS SOII Nonfatal Occupational Injury & Illness Incidence Rates by Industry (46 NAICS)",
    dataset_id: "bls-soii-injury-rates-2021-2025",
    release_version: RELEASE_VERSION,
    schema_version: SCHEMA_VERSION,
    years_covered: YEARS,
    industry_count: INDUSTRIES_46.length,
    source_agency: "U.S. Bureau of Labor Statistics (Survey of Occupational Injuries and Illnesses — SOII)",
    source_api_url: BLS_API_URL,
    synced_at_iso: syncedAtIso,
    license: "https://creativecommons.org/licenses/by/4.0/",
    license_spdx: "CC-BY-4.0",
    publisher: PUBLISHER,
    repository_url: REPO_URL,
    disclaimer:
      "Tier 1 official U.S. Bureau of Labor Statistics SOII incidence rates per 100 full-time equivalent workers (Private Industry, All U.S.) across 46 NAICS industries (43 leaf industries + 3 parent benchmarks) for 2021–2025. Use naics-class-code-bridge-2026 for atomic 1NF relational joins against class-codes-2026.",
    record_count: records.length,
    fields,
    records,
  };

  const rateDecimals = {
    trc_rate_per_100_fte: 1,
    dart_rate_per_100_fte: 1,
    dafw_rate_per_100_fte: 1,
  };

  fs.mkdirSync(dataDir, { recursive: true });
  fs.writeFileSync(
    path.join(dataDir, "bls-soii-injury-rates-2021-2025.json"),
    `${JSON.stringify(payload, null, 2)}\n`,
    "utf8"
  );
  fs.writeFileSync(
    path.join(dataDir, "bls-soii-injury-rates-2021-2025.csv"),
    `${fields.join(",")}\n${records.map((r) => fields.map((f) => csvEscape(r[f], rateDecimals[f])).join(",")).join("\n")}\n`,
    "utf8"
  );
  console.log(`Wrote data/bls-soii-injury-rates-2021-2025.{csv,json} (${records.length} rows across ${INDUSTRIES_46.length} NAICS).`);

  // Rebuild atomic 1NF bridge table against data/class-codes-2026.json
  const ccPath = path.join(dataDir, "class-codes-2026.json");
  if (fs.existsSync(ccPath)) {
    const ccPayload = JSON.parse(fs.readFileSync(ccPath, "utf8"));
    const ccByCode = new Map(ccPayload.records.map((r) => [r.code, r]));
    const bridgeRecords = [];
    for (const [naics, isLeaf, sup, , , name, mappedCodes] of INDUSTRIES_46) {
      if (mappedCodes === "All Codes") continue;
      for (const code of mappedCodes.split(";").map((t) => t.trim()).filter(Boolean)) {
        const ccRow = ccByCode.get(code);
        if (!ccRow) continue;
        bridgeRecords.push({
          naics_code: naics,
          class_code: code,
          bls_supersector_code: sup,
          industry_name: name,
          is_leaf_industry: isLeaf,
          class_short_title: ccRow.short_title,
          class_category: ccRow.category,
          mapping_basis: isLeaf && naics.length >= 4 ? "direct_trade_match" : "sector_alignment",
          provenance_tier: "heuristic_crosswalk",
        });
      }
    }
    bridgeRecords.sort((a, b) => a.naics_code.localeCompare(b.naics_code) || a.class_code.localeCompare(b.class_code));
    const bFields = Object.keys(bridgeRecords[0]);
    const bPayload = {
      dataset: "2026 Atomic NAICS-to-Workers' Compensation Class Code Crosswalk Bridge",
      dataset_id: "naics-class-code-bridge-2026",
      release_version: RELEASE_VERSION,
      data_year: "2026",
      last_verified_iso: syncedAtIso,
      schema_version: SCHEMA_VERSION,
      provenance_summary:
        "Tier 4 heuristic analytical crosswalk: atomic First Normal Form (1NF) many-to-many relational bridge decomposing every (naics_code, class_code) link connecting bls-soii-injury-rates-2021-2025 (46 NAICS) to class-codes-2026 (50 core US workers' comp class codes) with strict foreign-key referential integrity.",
      license: "https://creativecommons.org/licenses/by/4.0/",
      license_spdx: "CC-BY-4.0",
      publisher: PUBLISHER,
      publisher_registry: "https://find-and-update.company-information.service.gov.uk/company/17274007",
      canonical_page: "https://compbond.com/open-data",
      repository_url: REPO_URL,
      disclaimer:
        "Heuristic public crosswalk mapping U.S. BLS NAICS industry groupings to representative 4-digit US workers' compensation class codes for academic injury-to-pricing analysis. Actual policy classification is governed by state rating bureaus and insurer underwriting audits.",
      record_count: bridgeRecords.length,
      fields: bFields,
      records: bridgeRecords,
    };
    fs.writeFileSync(
      path.join(dataDir, "naics-class-code-bridge-2026.json"),
      `${JSON.stringify(bPayload, null, 2)}\n`,
      "utf8"
    );
    fs.writeFileSync(
      path.join(dataDir, "naics-class-code-bridge-2026.csv"),
      `${bFields.join(",")}\n${bridgeRecords.map((r) => bFields.map((f) => csvEscape(r[f])).join(",")).join("\n")}\n`,
      "utf8"
    );
    console.log(`Wrote data/naics-class-code-bridge-2026.{csv,json} (${bridgeRecords.length} atomic pairs).`);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
