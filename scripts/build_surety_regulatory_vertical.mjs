#!/usr/bin/env node
/**
 * CompBond Academic Vertical Package #3 — 1NF Relational Compiler
 * ===============================================================
 * Compiles 2,255 lines of previously unpublished 50-state statutory & operational
 * surety intelligence from CompBond's verified TypeScript modules paired with
 * canonical state/federal bond schedules into four harmonized relational CSV tables:
 *
 *   1. state-contractor-license-bonds-2026.csv     (50 rows x 28 cols)
 *   2. state-auto-dealer-bonds-dmv-2026.csv        (50 rows x 27 cols)
 *   3. state-dmv-bonded-title-rules-2026.csv       (50 rows x 27 cols)
 *   4. federal-commercial-surety-statutes-2026.csv (18 rows x 20 cols)
 *   + CHECKSUMS.sha256
 *
 * Output directory:
 *   kaggle-verticals/us-commercial-surety-bond-dmv-rules-2026/
 */

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const COMPBOND_SRC_DATA = path.resolve(ROOT, "..", "compbond", "src", "data");
const OUT_DIR = path.join(ROOT, "kaggle-verticals", "us-commercial-surety-bond-dmv-rules-2026");
const VERIFIED_ISO = "2026-12-04";

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------
function parseCsv(filePath) {
  const text = fs.readFileSync(filePath, "utf8").trim();
  const lines = text.split(/\r?\n/);
  const parseLine = (line) => {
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
  };
  const headers = parseLine(lines[0]);
  return lines.slice(1).map((line) => {
    const vals = parseLine(line);
    const rec = {};
    headers.forEach((h, i) => {
      rec[h] = vals[i] ?? "";
    });
    return rec;
  });
}

function loadTsRecord(filePath, constName) {
  const src = fs.readFileSync(filePath, "utf8");
  const start = src.indexOf(`const ${constName}`);
  if (start === -1) throw new Error(`Could not locate const ${constName} in ${filePath}`);
  const eq = src.indexOf("=", start);
  const braceStart = src.indexOf("{", eq);
  const exportIdx = src.indexOf("\nexport function", braceStart);
  if (exportIdx === -1) throw new Error(`Could not locate export function in ${filePath}`);
  const objSrc = src.slice(braceStart, exportIdx).replace(/;\s*$/, "");
  return Function(`"use strict"; return (${objSrc});`)();
}

/**
 * Scholarly prose hygiene sanitizer:
 * - Removes informal exclamation marks (`!)` -> `)`, `!"` -> `."`, `!` -> `.`)
 * - Collapses stray double punctuation (`..` -> `.`)
 * - Normalizes whitespace and strips leading/trailing spaces
 */
function sanitizeProse(val) {
  if (val === null || val === undefined) return "";
  let s = String(val)
    .replaceAll("!)", ")")
    .replaceAll('!"', '."')
    .replaceAll("!", ".")
    .replaceAll("..", ".")
    .replace(/\s+/g, " ")
    .trim();
  return s;
}

function csvCell(val) {
  if (val === null || val === undefined || val === "") return "";
  if (typeof val === "boolean") return val ? "true" : "false";
  const s = String(val);
  if (/[",\r\n]/.test(s)) {
    return `"${s.replaceAll('"', '""')}"`;
  }
  return s;
}

function writeCsv(filePath, headers, rows) {
  const lines = [headers.join(",")];
  for (const row of rows) {
    lines.push(headers.map((h) => csvCell(row[h])).join(","));
  }
  fs.writeFileSync(filePath, lines.join("\n") + "\n", "utf8");
}

function sha256File(filePath) {
  return crypto.createHash("sha256").update(fs.readFileSync(filePath)).digest("hex");
}

// ---------------------------------------------------------------------------
// Load Verified Upstream Sources
// ---------------------------------------------------------------------------
const stateBonds = parseCsv(path.join(ROOT, "data", "state-bonds-2026.csv"));
if (stateBonds.length !== 50) {
  throw new Error(`Expected 50 rows in state-bonds-2026.csv, got ${stateBonds.length}`);
}

const contractorIntel = loadTsRecord(
  path.join(COMPBOND_SRC_DATA, "contractor-bond-intel.ts"),
  "RAW_CONTRACTOR_BOND_INTEL"
);
const dealerIntel = loadTsRecord(
  path.join(COMPBOND_SRC_DATA, "auto-dealer-intel.ts"),
  "RAW_AUTO_DEALER_INTEL"
);
const bondedTitleIntel = loadTsRecord(
  path.join(COMPBOND_SRC_DATA, "bonded-title-intel.ts"),
  "RAW_BONDED_TITLE_INTEL"
);

// ---------------------------------------------------------------------------
// Table 1: state-contractor-license-bonds-2026.csv (50 rows x 31 cols)
// ---------------------------------------------------------------------------
function classifyContractorFilingChannel(filingSystem) {
  const txt = filingSystem.toLowerCase();
  const hasElec = /e-?fil|e-?bond|portal|online|electronic|upload|accela|elicense|e-permits|epath|tap \(taxpayer|georgia tax center|my alabama|force/.test(txt);
  const hasOffline = /mail|wet-signed|counter|clerk|desk|local city|local building|city permitting|parish permit|in person|filed locally|town clerk|filed with .*dor|division of taxation|municipal bonds filed with|out-of-state 3% bonds filed|filed on ct drs form|idfpr in springfield/.test(txt);
  if (hasElec && hasOffline) return "hybrid";
  if (hasElec) return "electronic";
  return "mail_or_in_person";
}

function extractCancellationDays(claimText) {
  const m = claimText.match(/(\d+)\s*[- ]*days?/i);
  return m ? Number(m[1]) : null;
}

const T1_HEADERS = [
  "state_code",
  "state_fips",
  "iso_3166_2",
  "state_name",
  "census_region",
  "census_division",
  "contractor_scope",
  "contractor_is_tiered",
  "is_percentage_based_bond",
  "contractor_bond_baseline_usd",
  "contractor_bond_min_usd",
  "contractor_bond_max_usd",
  "contractor_bond_spread_usd",
  "estimated_prime_annual_premium_usd",
  "estimated_subprime_annual_premium_usd",
  "filing_channel_type",
  "cancellation_notice_days",
  "has_nonresident_tax_bond",
  "has_municipal_addon_bonds",
  "contractor_statute",
  "contractor_board",
  "bond_tiers_detail",
  "special_addon_bonds_detail",
  "filing_system_detail",
  "claim_and_cancellation_rule",
  "local_rejection_trap",
  "compliance_workflow_summary",
  "contractor_board_url",
  "provenance_tier",
  "last_verified_iso",
  "canonical_url",
];

const t1Rows = stateBonds.map((sb) => {
  const intel = contractorIntel[sb.slug];
  if (!intel) throw new Error(`Missing contractor-bond-intel for ${sb.slug}`);

  const isPct = sb.state_code === "DE";
  const minUsd = isPct ? null : (sb.contractor_bond_min_usd !== "" ? Number(sb.contractor_bond_min_usd) : null);
  const maxUsd = isPct ? null : (sb.contractor_bond_max_usd !== "" ? Number(sb.contractor_bond_max_usd) : null);
  // Preserve strict min <= baseline <= max across all 49 fixed-dollar states:
  // - DE uses a 6% non-resident contract-value formula (>= $20,000 contract trigger), so fixed-dollar bond fields are null.
  // - NC optional working-capital substitution bond begins at $175,000 (Limited license tier under N.C. Gen. Stat. § 87-10).
  const rawBaseline = Number(sb.contractor_bond_baseline_usd);
  const baseline = isPct ? null : (sb.state_code === "NC" ? 175000 : rawBaseline);
  const spreadUsd = minUsd !== null && maxUsd !== null ? maxUsd - minUsd : null;

  const combinedText = `${intel.bondTiers} ${intel.specialAddOnBonds} ${intel.filingSystem} ${intel.claimAndCancellationRule}`.toLowerCase();
  const hasNonResTax =
    /non-?resident|out-of-state/.test(combinedText) &&
    /tax|withholding|excise|gross receipts|use tax|revenue/.test(combinedText);
  const hasMunicipal = /municipal|city|cities|county|counties|right-of-way|row|street-cut|street-opening|excavation|borough|town/.test(
    `${intel.bondTiers} ${intel.specialAddOnBonds} ${intel.filingSystem}`.toLowerCase()
  );

  return {
    state_code: sb.state_code,
    state_fips: sb.state_fips,
    iso_3166_2: sb.iso_3166_2,
    state_name: sb.state_name,
    census_region: sb.census_region,
    census_division: sb.census_division,
    contractor_scope: sb.contractor_scope,
    contractor_is_tiered: sb.contractor_is_tiered === "true",
    is_percentage_based_bond: isPct,
    contractor_bond_baseline_usd: baseline,
    contractor_bond_min_usd: minUsd,
    contractor_bond_max_usd: maxUsd,
    contractor_bond_spread_usd: spreadUsd,
    estimated_prime_annual_premium_usd: baseline !== null ? Number((baseline * 0.01).toFixed(2)) : null,
    estimated_subprime_annual_premium_usd: baseline !== null ? Number((baseline * 0.075).toFixed(2)) : null,
    filing_channel_type: classifyContractorFilingChannel(intel.filingSystem),
    cancellation_notice_days: extractCancellationDays(intel.claimAndCancellationRule),
    has_nonresident_tax_bond: hasNonResTax,
    has_municipal_addon_bonds: hasMunicipal,
    contractor_statute: sanitizeProse(intel.statute),
    contractor_board: sanitizeProse(sb.contractor_board),
    bond_tiers_detail: sanitizeProse(intel.bondTiers),
    special_addon_bonds_detail: sanitizeProse(intel.specialAddOnBonds),
    filing_system_detail: sanitizeProse(intel.filingSystem),
    claim_and_cancellation_rule: sanitizeProse(intel.claimAndCancellationRule),
    local_rejection_trap: sanitizeProse(intel.localRejectionTrap),
    compliance_workflow_summary: intel.bespokeSteps.map((st, idx) => `${idx + 1}. ${sanitizeProse(st)}`).join(" | "),
    contractor_board_url: sb.contractor_board_url,
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: sb.contractor_url,
  };
});

// ---------------------------------------------------------------------------
// Table 2: state-auto-dealer-bonds-dmv-2026.csv (50 rows x 28 cols)
// ---------------------------------------------------------------------------
function classifyDealerRenewalCycle(renewalText) {
  const rt = renewalText.toLowerCase();
  if (/triennial|3-year|three-year|every 3 years/.test(rt)) return "triennial";
  if (/biennial|2-year|two-year|every 2 years|24-month/.test(rt)) return "biennial";
  if (/annual|every year|1-year|12-month|october 1|december 31|june 30|march 31|july 1|september 30|may 31|april 30|august 31/.test(rt)) {
    return "annual";
  }
  return "continuous_indefinite";
}

const T2_HEADERS = [
  "state_code",
  "state_fips",
  "iso_3166_2",
  "state_name",
  "census_region",
  "census_division",
  "dealer_bond_baseline_usd",
  "dealer_bond_min_usd",
  "dealer_bond_max_usd",
  "dealer_bond_spread_usd",
  "is_license_or_volume_tiered",
  "bond_continuity_type",
  "license_renewal_cycle",
  "requires_prelicensing_course",
  "mentions_dealer_liability_insurance",
  "estimated_prime_annual_premium_usd",
  "estimated_subprime_annual_premium_usd",
  "dealer_statute",
  "dealer_agency",
  "dealer_bond_form",
  "license_tier_split_detail",
  "renewal_and_term_detail",
  "prelicensing_and_garage_detail",
  "underwriting_pitfall",
  "compliance_workflow_summary",
  "provenance_tier",
  "last_verified_iso",
  "canonical_url",
];

const t2Rows = stateBonds.map((sb) => {
  const intel = dealerIntel[sb.slug];
  if (!intel) throw new Error(`Missing auto-dealer-intel for ${sb.slug}`);

  const baseline = Number(sb.dealer_bond_baseline_usd);
  const minUsd = Number(sb.dealer_bond_min_usd);
  const maxUsd = Number(sb.dealer_bond_max_usd);
  const spreadUsd = maxUsd - minUsd;
  const isTiered =
    minUsd < maxUsd ||
    /tier|volume|wholesale|motorcycle|extra lot|retail.*used|new.*used/i.test(sb.dealer_bond_amount);
  const bondContinuity = intel.renewalAndTerm.toLowerCase().includes("continuous")
    ? "continuous"
    : "term_matched";

  return {
    state_code: sb.state_code,
    state_fips: sb.state_fips,
    iso_3166_2: sb.iso_3166_2,
    state_name: sb.state_name,
    census_region: sb.census_region,
    census_division: sb.census_division,
    dealer_bond_baseline_usd: baseline,
    dealer_bond_min_usd: minUsd,
    dealer_bond_max_usd: maxUsd,
    dealer_bond_spread_usd: spreadUsd,
    is_license_or_volume_tiered: isTiered,
    bond_continuity_type: bondContinuity,
    license_renewal_cycle: classifyDealerRenewalCycle(intel.renewalAndTerm),
    requires_prelicensing_course: /pre-licens|course|education|seminar|class|training/i.test(
      intel.preLicensingAndGarage
    ),
    mentions_dealer_liability_insurance: /garage|liability|plate insurance|fleet coverage/i.test(intel.preLicensingAndGarage),
    estimated_prime_annual_premium_usd: Number((baseline * 0.01).toFixed(2)),
    estimated_subprime_annual_premium_usd: Number((baseline * 0.075).toFixed(2)),
    dealer_statute: sanitizeProse(intel.statute),
    dealer_agency: sanitizeProse(sb.dealer_agency),
    dealer_bond_form: sanitizeProse(intel.bondForm),
    license_tier_split_detail: sanitizeProse(intel.licenseTierSplit),
    renewal_and_term_detail: sanitizeProse(intel.renewalAndTerm),
    prelicensing_and_garage_detail: sanitizeProse(intel.preLicensingAndGarage),
    underwriting_pitfall: sanitizeProse(intel.underwritingPitfall),
    compliance_workflow_summary: intel.bespokeSteps.map((st, idx) => `${idx + 1}. ${sanitizeProse(st)}`).join(" | "),
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: sb.auto_dealer_url,
  };
});

// ---------------------------------------------------------------------------
// Table 3: state-dmv-bonded-title-rules-2026.csv (50 rows x 27 cols)
// ---------------------------------------------------------------------------
function parseMultiplier(label) {
  if (label.startsWith("Not Offered")) return null;
  if (label.startsWith("1.5x")) return 1.5;
  if (label.startsWith("2x")) return 2.0;
  if (label.startsWith("1x")) return 1.0;
  throw new Error(`Unrecognized bonded_title_multiplier: ${label}`);
}

function classifyTitleRegime(label) {
  if (label.startsWith("Not Offered")) return "court_order_or_admin_only";
  if (label.startsWith("1.5x")) return "standard_1_5x";
  if (label.startsWith("2x")) return "strict_2_0x";
  if (label.startsWith("1x")) return "fmv_1_0x_gt5k";
  throw new Error(`Unrecognized title regime: ${label}`);
}

const T3_HEADERS = [
  "state_code",
  "state_fips",
  "iso_3166_2",
  "state_name",
  "census_region",
  "census_division",
  "bonded_title_offered",
  "title_regime_category",
  "bonded_title_multiplier_label",
  "multiplier_numeric",
  "bond_term_years",
  "sample_10k_vehicle_bond_usd",
  "estimated_10k_vehicle_bond_fee_usd",
  "requires_physical_vin_inspection",
  "mentions_certified_mail_notice",
  "has_classic_or_low_value_exemption",
  "bonded_title_statute",
  "bonded_title_forms",
  "bonded_title_duration_detail",
  "vin_and_valuation_detail",
  "filing_office_and_window_detail",
  "local_pitfall",
  "brand_removal_rule",
  "compliance_workflow_summary",
  "provenance_tier",
  "last_verified_iso",
  "canonical_url",
];

const t3Rows = stateBonds.map((sb) => {
  const intel = bondedTitleIntel[sb.slug];
  if (!intel) throw new Error(`Missing bonded-title-intel for ${sb.slug}`);

  const mult = parseMultiplier(sb.bonded_title_multiplier);
  const offered = mult !== null;
  const durMatch = intel.bondDuration.match(/(\d+)\s*years?/i);
  const termYears = offered && durMatch ? Number(durMatch[1]) : null;
  const sample10k = offered ? Math.round(10000 * mult) : null;
  // Standard one-time 3-year bonded title surety fee (~$15 per $1,000, $100 minimum)
  const estFee10k = offered ? Math.max(100, Math.round(sample10k * 0.015)) : null;

  const fullText = `${intel.forms} ${intel.vinAndValuation} ${intel.filingOfficeAndWindow} ${intel.localPitfall} ${intel.bespokeSteps.join(" ")}`.toLowerCase();
  const requiresVin = /vin|inspection|verif|id\/od/.test(`${intel.forms} ${intel.vinAndValuation}`.toLowerCase());
  const certMail = /certified[- ]mail|return receipt|registered mail/.test(fullText);
  const classicOrLowVal = /classic|antique|model years? old|\d+\+?\s*years? old|valued? (?:at )?\$?\d|worth \$?\d|exempts?/.test(
    `${intel.vinAndValuation} ${intel.localPitfall}`.toLowerCase()
  );

  return {
    state_code: sb.state_code,
    state_fips: sb.state_fips,
    iso_3166_2: sb.iso_3166_2,
    state_name: sb.state_name,
    census_region: sb.census_region,
    census_division: sb.census_division,
    bonded_title_offered: offered,
    title_regime_category: classifyTitleRegime(sb.bonded_title_multiplier),
    bonded_title_multiplier_label: sb.bonded_title_multiplier,
    multiplier_numeric: mult,
    bond_term_years: termYears,
    sample_10k_vehicle_bond_usd: sample10k,
    estimated_10k_vehicle_bond_fee_usd: estFee10k,
    requires_physical_vin_inspection: requiresVin,
    mentions_certified_mail_notice: certMail,
    has_classic_or_low_value_exemption: classicOrLowVal,
    bonded_title_statute: sanitizeProse(intel.statute),
    bonded_title_forms: sanitizeProse(intel.forms),
    bonded_title_duration_detail: sanitizeProse(intel.bondDuration),
    vin_and_valuation_detail: sanitizeProse(intel.vinAndValuation),
    filing_office_and_window_detail: sanitizeProse(intel.filingOfficeAndWindow),
    local_pitfall: sanitizeProse(intel.localPitfall),
    brand_removal_rule: sanitizeProse(intel.brandRemovalRule),
    compliance_workflow_summary: intel.bespokeSteps.map((st, idx) => `${idx + 1}. ${sanitizeProse(st)}`).join(" | "),
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: sb.bonded_title_url,
  };
});

// ---------------------------------------------------------------------------
// Table 4: federal-commercial-surety-statutes-2026.csv (18 rows x 20 cols)
// 100% synchronized with Wave 4B legal audit (Form 5500-SF Line 10c & Sch I/H
// Line 4e; 49 CFR § 387.307(c) excluding loan/finance trustees; 7-business-day
// statutory rebuttal & suspension window under § 387.307(e)(1)(ii)).
// ---------------------------------------------------------------------------
const T4_HEADERS = [
  "statute_rule_id",
  "jurisdiction_code",
  "state_fips",
  "iso_3166_2",
  "jurisdiction_name",
  "surety_domain",
  "rule_category",
  "program_or_rule_name",
  "primary_citation",
  "administering_agency",
  "effective_date_iso",
  "statutory_deadline_days",
  "deadline_day_type",
  "statutory_floor_usd",
  "statutory_ceiling_usd",
  "formula_or_enforcement_summary",
  "official_agency_url",
  "provenance_tier",
  "last_verified_iso",
  "canonical_url",
];

const t4Rows = [
  {
    statute_rule_id: "us-fmcsa-bmc-84-surety",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "freight_broker",
    rule_category: "bond_requirement",
    program_or_rule_name: "FMCSA Form BMC-84 Property Broker & Freight Forwarder Surety Bond",
    primary_citation: "49 U.S.C. § 13906; 49 CFR § 387.307 (91 FR 45661, eff. Jan 16 / Jul 21, 2026)",
    administering_agency: "Federal Motor Carrier Safety Administration (FMCSA)",
    effective_date_iso: "2026-01-16",
    statutory_deadline_days: null,
    deadline_day_type: "ongoing_mandate",
    statutory_floor_usd: 75000,
    statutory_ceiling_usd: 75000,
    formula_or_enforcement_summary: "Flat $75,000 continuous surety bond required for interstate property brokers and freight forwarders; protects motor carriers and shippers against unpaid freight charges and double-brokering defaults.",
    official_agency_url: "https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-387/subpart-C/section-387.307",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/fmcsa-bmc-84-bond-claims-double-brokering-7-day-rule",
  },
  {
    statute_rule_id: "us-fmcsa-bmc-85-trust",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "freight_broker",
    rule_category: "trust_liquidity_and_trustee",
    program_or_rule_name: "FMCSA Form BMC-85 Trust 7-Day Liquid Assets & Eligible Trustee Mandate",
    primary_citation: "49 U.S.C. § 13906; 49 CFR § 387.307(b)–(c) (91 FR 45661, eff. Jan 16, 2026)",
    administering_agency: "Federal Motor Carrier Safety Administration (FMCSA)",
    effective_date_iso: "2026-01-16",
    statutory_deadline_days: 7,
    deadline_day_type: "calendar_days",
    statutory_floor_usd: 75000,
    statutory_ceiling_usd: 75000,
    formula_or_enforcement_summary: "Flat $75,000 trust fund restricted to assets liquidatable to cash within 7 calendar days (cash, irrevocable letters of credit from federally insured institutions, or US Treasury bonds); § 387.307(c) limits trustees strictly to federally insured banks, trust companies, savings/credit unions, or insurers and prohibits loan/finance companies.",
    official_agency_url: "https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-387/subpart-C/section-387.307",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/compare/bmc-84-vs-bmc-85",
  },
  {
    statute_rule_id: "us-fmcsa-2day-drawdown-notice",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "freight_broker",
    rule_category: "enforcement_clock",
    program_or_rule_name: "FMCSA 2-Business-Day Surety Electronic Drawdown & Insolvency Notice",
    primary_citation: "49 CFR § 387.307(e)(4); 91 FR 45661",
    administering_agency: "Federal Motor Carrier Safety Administration (FMCSA)",
    effective_date_iso: "2026-01-16",
    statutory_deadline_days: 2,
    deadline_day_type: "business_days",
    statutory_floor_usd: 75000,
    statutory_ceiling_usd: 75000,
    formula_or_enforcement_summary: "BMC-84 surety or BMC-85 trustee must electronically notify FMCSA within 2 business days whenever a claim payment or insolvency determination drops available broker financial security below $75,000.",
    official_agency_url: "https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-387/subpart-C/section-387.307",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/fmcsa-bmc-84-bond-claims-double-brokering-7-day-rule",
  },
  {
    statute_rule_id: "us-fmcsa-7day-rebuttal-suspension",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "freight_broker",
    rule_category: "enforcement_clock",
    program_or_rule_name: "FMCSA 7-Business-Day Broker Claim Rebuttal & MC Operating Authority Suspension",
    primary_citation: "49 CFR § 387.307(e)(1)(ii), (e)(5)–(6); 91 FR 45661",
    administering_agency: "Federal Motor Carrier Safety Administration (FMCSA)",
    effective_date_iso: "2026-01-16",
    statutory_deadline_days: 7,
    deadline_day_type: "business_days",
    statutory_floor_usd: 75000,
    statutory_ceiling_usd: 75000,
    formula_or_enforcement_summary: "Brokers have a 7-business-day statutory window under § 387.307(e)(1)(ii) to respond to pending bond claims; FMCSA immediately suspends MC operating authority if $75,000 security is not restored within 7 business days of written notice.",
    official_agency_url: "https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-387/subpart-C/section-387.307",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/fmcsa-bmc-84-bond-claims-double-brokering-7-day-rule",
  },
  {
    statute_rule_id: "us-fmcsa-60day-register-claims",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "freight_broker",
    rule_category: "enforcement_clock",
    program_or_rule_name: "FMCSA 60-Day Register Claim Window & 3-Year Surety Debarment",
    primary_citation: "49 CFR § 387.307(f)(4), (g)(1); 91 FR 45661",
    administering_agency: "Federal Motor Carrier Safety Administration (FMCSA)",
    effective_date_iso: "2026-07-21",
    statutory_deadline_days: 60,
    deadline_day_type: "calendar_days",
    statutory_floor_usd: 75000,
    statutory_ceiling_usd: 75000,
    formula_or_enforcement_summary: "Sureties and trustees must accept claims for 60 calendar days (extended across weekends/Federal holidays per 91 FR 45661) after FMCSA Register insolvency publication; non-compliant providers face 3-year FMCSA suspension.",
    official_agency_url: "https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-387/subpart-C/section-387.307",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/fmcsa-bmc-84-bond-claims-double-brokering-7-day-rule",
  },
  {
    statute_rule_id: "us-erisa-412-standard",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "erisa_fiduciary",
    rule_category: "bond_requirement",
    program_or_rule_name: "ERISA Section 412 Fidelity Bond (Standard Retirement Plan)",
    primary_citation: "29 U.S.C. § 1112 (ERISA § 412); 29 CFR § 2580.412",
    administering_agency: "U.S. Department of Labor (EBSA)",
    effective_date_iso: "1974-09-02",
    statutory_deadline_days: null,
    deadline_day_type: "annual_filing",
    statutory_floor_usd: 1000,
    statutory_ceiling_usd: 500000,
    formula_or_enforcement_summary: "10% of retirement plan funds handled in preceding reporting year (floor $1,000; cap $500,000 per plan without employer securities); reported annually on Form 5500-SF Part V Line 10c or Form 5500 Schedule I/H Line 4e.",
    official_agency_url: "https://www.law.cornell.edu/uscode/text/29/1112",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/bonds/erisa-fidelity",
  },
  {
    statute_rule_id: "us-erisa-412-employer-securities",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "erisa_fiduciary",
    rule_category: "bond_requirement",
    program_or_rule_name: "ERISA Section 412 Fidelity Bond (Plans Holding Employer Securities)",
    primary_citation: "29 U.S.C. § 1112(a) (Pension Protection Act of 2006)",
    administering_agency: "U.S. Department of Labor (EBSA)",
    effective_date_iso: "2008-01-01",
    statutory_deadline_days: null,
    deadline_day_type: "annual_filing",
    statutory_floor_usd: 1000,
    statutory_ceiling_usd: 1000000,
    formula_or_enforcement_summary: "10% of plan funds handled for ESOPs and retirement plans holding employer securities, raising the statutory per-plan fidelity bond ceiling from $500,000 to $1,000,000 (reported on Form 5500-SF Line 10c or Form 5500 Schedule I/H Line 4e).",
    official_agency_url: "https://www.law.cornell.edu/uscode/text/29/1112",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/bonds/erisa-fidelity",
  },
  {
    statute_rule_id: "us-erisa-nqa-5pct-audit-waiver",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "erisa_fiduciary",
    rule_category: "audit_waiver_bond",
    program_or_rule_name: "ERISA Small-Plan >5% Non-Qualifying Assets (NQA) 100% Bond Audit Waiver",
    primary_citation: "29 CFR § 2520.104-46; DOL EBSA FAB 2008-04",
    administering_agency: "U.S. Department of Labor (EBSA)",
    effective_date_iso: "2001-04-18",
    statutory_deadline_days: null,
    deadline_day_type: "annual_filing",
    statutory_floor_usd: 1000,
    statutory_ceiling_usd: null,
    formula_or_enforcement_summary: "Plans with fewer than 100 participants with balances waive the annual independent CPA (IQPA) audit on Form 5500-SF (Line 10c) only if qualifying assets are >=95% of total assets OR the ERISA fidelity bond equals at least 100% of all non-qualifying assets alongside enhanced SAR participant disclosures.",
    official_agency_url: "https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XXV/subchapter-C/part-2520/subpart-D/section-2520.104-46",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/erisa-401k-form-5500-non-qualifying-assets-bond",
  },
  {
    statute_rule_id: "us-federal-miller-act",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "public_works_contract",
    rule_category: "bond_requirement",
    program_or_rule_name: "Federal Miller Act Construction Performance & Payment Bonds",
    primary_citation: "40 U.S.C. §§ 3131–3134; FAR Subpart 28.102",
    administering_agency: "U.S. General Services Administration / Federal Contracting Agencies",
    effective_date_iso: "1935-08-24",
    statutory_deadline_days: 90,
    deadline_day_type: "calendar_days",
    statutory_floor_usd: 150000,
    statutory_ceiling_usd: null,
    formula_or_enforcement_summary: "Requires 100% performance bond and 100% payment bond on federal public building or public works construction contracts exceeding $150,000; second-tier subcontractors must serve written payment-bond notice within 90 calendar days of last labor or materials furnished.",
    official_agency_url: "https://www.acquisition.gov/far/subpart-28.1",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/bonds/performance-bid",
  },
  {
    statute_rule_id: "us-far-bid-bond-20pct",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "public_works_contract",
    rule_category: "bid_guarantee",
    program_or_rule_name: "Federal Construction Bid Bond Guarantee Standard (20% / $3M Cap)",
    primary_citation: "FAR 28.101-2; Standard Form 24 (SF 24)",
    administering_agency: "U.S. General Services Administration / Federal Contracting Agencies",
    effective_date_iso: "1984-04-01",
    statutory_deadline_days: null,
    deadline_day_type: "per_solicitation",
    statutory_floor_usd: 150000,
    statutory_ceiling_usd: 3000000,
    formula_or_enforcement_summary: "Federal construction solicitations requiring performance and payment bonds generally mandate a Bid Bond (SF 24) equal to at least 20% of the bid price, capped at $3,000,000, protecting the agency against bid withdrawal or failure to execute final bonds.",
    official_agency_url: "https://www.acquisition.gov/far/28.101-2",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/bonds/performance-bid",
  },
  {
    statute_rule_id: "us-sba-quickapp-500k",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "small_business_contract",
    rule_category: "guarantee_program",
    program_or_rule_name: "SBA Surety Bond Guarantee QuickApp Streamlined Threshold ($500k)",
    primary_citation: "15 U.S.C. § 694b; 13 CFR Part 115",
    administering_agency: "U.S. Small Business Administration (Office of Surety Guarantees)",
    effective_date_iso: "2024-03-18",
    statutory_deadline_days: null,
    deadline_day_type: "ongoing_mandate",
    statutory_floor_usd: 0,
    statutory_ceiling_usd: 500000,
    formula_or_enforcement_summary: "Streamlined SBA QuickApp underwriting covers public and private bid, performance, and payment bonds up to $500,000 without full CPA-prepared financial statements, charging a 0.6% contractor guarantee fee (waived on bid bonds).",
    official_agency_url: "https://www.sba.gov/funding-programs/surety-bonds",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/sba-performance-bond-qualification-working-capital",
  },
  {
    statute_rule_id: "us-sba-contract-ceiling-9m-14m",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "small_business_contract",
    rule_category: "guarantee_program",
    program_or_rule_name: "SBA Surety Bond Guarantee Standard ($9M) & Federal Certified ($14M) Ceilings",
    primary_citation: "15 U.S.C. § 694b(a)(1); 13 CFR § 115.12 (89 FR 11703)",
    administering_agency: "U.S. Small Business Administration (Office of Surety Guarantees)",
    effective_date_iso: "2024-03-18",
    statutory_deadline_days: null,
    deadline_day_type: "ongoing_mandate",
    statutory_floor_usd: 500000,
    statutory_ceiling_usd: 14000000,
    formula_or_enforcement_summary: "SBA guarantees 80%–90% of surety losses on eligible small-business contracts up to $9,000,000 standard ceiling (or up to $14,000,000 on federal contracts when the federal contracting officer certifies an SBA guarantee is necessary).",
    official_agency_url: "https://www.sba.gov/funding-programs/surety-bonds",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/sba-performance-bond-qualification-working-capital",
  },
  {
    statute_rule_id: "us-cbp-activity-code-1-continuous",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "customs_trade",
    rule_category: "bond_requirement",
    program_or_rule_name: "US CBP Activity Code 1 Continuous Importer Customs Bond (10% Tariff Formula)",
    primary_citation: "19 U.S.C. § 1623; 19 CFR Part 113; CBP Directive 3510-004",
    administering_agency: "U.S. Customs and Border Protection (Revenue Division)",
    effective_date_iso: "2017-01-03",
    statutory_deadline_days: null,
    deadline_day_type: "annual_continuous",
    statutory_floor_usd: 50000,
    statutory_ceiling_usd: null,
    formula_or_enforcement_summary: "10% of rolling 12-month duties, taxes, and fees paid to CBP (statutory minimum $50,000; rounded up in $10,000 increments up to $100,000 and in $100,000 increments above $100,000); covers all U.S. ports via ACE eBond.",
    official_agency_url: "https://www.cbp.gov/trade/priority-issues/revenue/bonds",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/bonds/customs",
  },
  {
    statute_rule_id: "us-cbp-15day-insufficiency-cure",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "customs_trade",
    rule_category: "enforcement_clock",
    program_or_rule_name: "US CBP 15-Calendar-Day Continuous Customs eBond Insufficiency Cure Window",
    primary_citation: "19 CFR § 113.13(c); 19 CFR § 113.27",
    administering_agency: "U.S. Customs and Border Protection (Revenue Division)",
    effective_date_iso: "2017-01-03",
    statutory_deadline_days: 15,
    deadline_day_type: "calendar_days",
    statutory_floor_usd: 50000,
    statutory_ceiling_usd: null,
    formula_or_enforcement_summary: "Importers experiencing tariff-driven bond saturation receive 15 calendar days from a CBP Revenue Division insufficiency notice to terminate the saturated continuous eBond and transmit a higher-limit replacement eBond in ACE before cargo release halts.",
    official_agency_url: "https://www.ecfr.gov/current/title-19/chapter-I/part-113/subpart-B/section-113.13",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/cbp-customs-bond-insufficiency-tariff-guide",
  },
  {
    statute_rule_id: "us-treasury-circular-570",
    jurisdiction_code: "US",
    state_fips: null,
    iso_3166_2: "US",
    jurisdiction_name: "US Federal",
    surety_domain: "federal_surety_underwriting",
    rule_category: "carrier_solvency_standard",
    program_or_rule_name: "U.S. Treasury Circular 570 Certified Corporate Surety Underwriting Limitation",
    primary_citation: "31 U.S.C. §§ 9304–9308; 31 CFR Part 223",
    administering_agency: "U.S. Department of the Treasury (Bureau of the Fiscal Service)",
    effective_date_iso: "2026-07-01",
    statutory_deadline_days: null,
    deadline_day_type: "annual_renewal",
    statutory_floor_usd: 250000,
    statutory_ceiling_usd: null,
    formula_or_enforcement_summary: "Every surety executing federal bonds must hold a Treasury Certificate of Authority (Circular 570), maintain at least $250,000 paid-up capital, and cap any single retained federal bond risk at 10% of paid-up capital and surplus unless co-insured or reinsured.",
    official_agency_url: "https://www.fiscal.treasury.gov/surety-bonds/circular-570.html",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/bonds",
  },
  {
    statute_rule_id: "ca-cslb-25k-aggregate-interpleader",
    jurisdiction_code: "CA",
    state_fips: "06",
    iso_3166_2: "US-CA",
    jurisdiction_name: "California",
    surety_domain: "state_contractor_landmark",
    rule_category: "claim_cap_and_interpleader",
    program_or_rule_name: "California $25,000 CSLB License Bond Aggregate Cap & Interpleader Rule",
    primary_citation: "Cal. Bus. & Prof. Code §§ 7071.6, 7071.11 (SB 607)",
    administering_agency: "California Contractors State License Board (CSLB)",
    effective_date_iso: "2023-01-01",
    statutory_deadline_days: 30,
    deadline_day_type: "calendar_days",
    statutory_floor_usd: 25000,
    statutory_ceiling_usd: 25000,
    formula_or_enforcement_summary: "CSLB mandates a $25,000 aggregate license bond with 30-day electronic cancellation notice; when verified claims exceed $25,000, sureties file judicial interpleader for pro-rata distribution while retaining 100% GIA indemnity recourse against the contractor.",
    official_agency_url: "https://www.cslb.ca.gov/Contractors/Maintain_License/Bond_Information/",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/guides/contractor-surety-bond-claim-defense-guide",
  },
  {
    statute_rule_id: "ca-cslb-100k-llc-worker-bond",
    jurisdiction_code: "CA",
    state_fips: "06",
    iso_3166_2: "US-CA",
    jurisdiction_name: "California",
    surety_domain: "state_contractor_landmark",
    rule_category: "entity_addon_bond",
    program_or_rule_name: "California $100,000 CSLB LLC Employee/Worker Surety Bond Mandate",
    primary_citation: "Cal. Bus. & Prof. Code § 7071.6.5",
    administering_agency: "California Contractors State License Board (CSLB)",
    effective_date_iso: "2012-01-01",
    statutory_deadline_days: 30,
    deadline_day_type: "calendar_days",
    statutory_floor_usd: 100000,
    statutory_ceiling_usd: 100000,
    formula_or_enforcement_summary: "Every California contractor licensed as a Limited Liability Company (LLC) must post an additional $100,000 LLC Employee/Worker Bond on top of the $25,000 license bond solely to guarantee unpaid employee wages and fringe benefits.",
    official_agency_url: "https://www.cslb.ca.gov/Contractors/Maintain_License/Bond_Information/",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/bonds/contractor-license/california",
  },
  {
    statute_rule_id: "wa-lni-30k-general-bond",
    jurisdiction_code: "WA",
    state_fips: "53",
    iso_3166_2: "US-WA",
    jurisdiction_name: "Washington",
    surety_domain: "state_contractor_landmark",
    rule_category: "bond_requirement",
    program_or_rule_name: "Washington L&I $30,000 General / $15,000 Specialty Contractor Bond Mandate",
    primary_citation: "Wash. Rev. Code § 18.27.040; HB 1534 (2023)",
    administering_agency: "Washington Dept. of Labor & Industries (WA L&I)",
    effective_date_iso: "2024-07-01",
    statutory_deadline_days: 30,
    deadline_day_type: "calendar_days",
    statutory_floor_usd: 15000,
    statutory_ceiling_usd: 30000,
    formula_or_enforcement_summary: "Raised statewide contractor registration bonds 2.5× effective July 1, 2024 ($12,000 to $30,000 for General Contractors and $6,000 to $15,000 for Specialty Contractors), reserving half of general bond capacity exclusively for residential homeowner claims.",
    official_agency_url: "https://lni.wa.gov/licensing-permits/contractors/register-as-a-contractor/",
    provenance_tier: "statutory_exact",
    last_verified_iso: VERIFIED_ISO,
    canonical_url: "https://compbond.com/bonds/contractor-license/washington",
  },
];

// ---------------------------------------------------------------------------
// Write 4 CSVs + CHECKSUMS.sha256
// ---------------------------------------------------------------------------
fs.mkdirSync(OUT_DIR, { recursive: true });

const files = [
  ["state-contractor-license-bonds-2026.csv", T1_HEADERS, t1Rows],
  ["state-auto-dealer-bonds-dmv-2026.csv", T2_HEADERS, t2Rows],
  ["state-dmv-bonded-title-rules-2026.csv", T3_HEADERS, t3Rows],
  ["federal-commercial-surety-statutes-2026.csv", T4_HEADERS, t4Rows],
];

const checksumLines = [];
for (const [fname, headers, rows] of files) {
  const fpath = path.join(OUT_DIR, fname);
  writeCsv(fpath, headers, rows);
  const digest = sha256File(fpath);
  checksumLines.push(`${digest}  ${fname}`);
  console.log(`Wrote ${fname}: ${rows.length} rows x ${headers.length} cols (${digest.slice(0, 12)}...)`);
}

fs.writeFileSync(path.join(OUT_DIR, "CHECKSUMS.sha256"), checksumLines.join("\n") + "\n", "utf8");
console.log(`Wrote CHECKSUMS.sha256 (${checksumLines.length} entries) in ${path.relative(ROOT, OUT_DIR)}`);
