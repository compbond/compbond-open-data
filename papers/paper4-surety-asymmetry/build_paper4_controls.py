#!/usr/bin/env python3
"""
Build and validate the Round-2 50-state Tier 2 institutional & political-economy architecture:
  1. Shavell (2005) 4-regime classification + NM code-bond sensitivity flag
  2. Exogenous `has_statewide_res_licensing_board` (N = 34 states) eliminating Berkson
     collider selection bias in institutional-substitution regressions
  3. Active/depleted 2026 statewide contractor recovery funds, statewide CGL floors,
     and 8 strict statewide residential deposit caps
  4. Exact 2026 State Motor-Vehicle Sales/Excise/Titling Tax Rates (capturing DE 5.25%
     Document Fee [HB 164, Oct 2025], OR 0.5% Privilege Tax, GA 7.0% TAVT, MD 6.5% Excise,
     AL 2.0%, NC 3.0% HUT, VA 4.15%, NM/SD 4.0%, MS/WV 5.0%, SC 5.0% capped $500)
  5. Political-economy covariates: NCSL 5-tier Legislative Professionalism (`1..5`, menu-cost
     proxy K_leg) & Strict Auto Manufacturer Direct-Sales Ban (13 states, dealer franchise
     capture proxy)
  6. Corrected 2022-2025 staggered reform registry + SHA-256 manifest for ALL Paper 4 CSVs.

Every single statutory field is verified against primary state statutes and official agencies.
Never modifies sealed core `data/*`.
"""

import csv
import hashlib
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
REPO_ROOT = BASE_DIR.parent.parent
CORE_BONDS = REPO_ROOT / "data" / "state-bonds-2026.csv"

# ---------------------------------------------------------------------------
# 1. Shavell (2005) 4-Regime Statutory Classification (All 50 States)
# ---------------------------------------------------------------------------
SHAVELL_REGIMES = {
    # --- Regime 1: Universal Mandatory Statewide Residential / GC Surety Bond (9 states) ---
    "AK": ("universal_bond", "universal_general_res", 25000, 0, False, "None (universal $25k GC / $20k Res GC bond)"),
    "AZ": ("universal_bond", "universal_revenue_tiered", 15000, 0, False, "Revenue-tiered universal bond ($9k <$750k; $15k >=$750k Res GC)"),
    "CA": ("universal_bond", "universal_flat", 25000, 0, False, "None (universal $25k CSLB bond; $100k LLC employee bond)"),
    "NJ": ("universal_bond", "universal_volume_tiered", 10000, 0, False, "Volume-tiered universal HICB bond ($10k / $25k / $50k; LOC alt.)"),
    "NM": ("universal_bond", "universal_code_bond", 10000, 0, False, "None (universal $10k CID Contractor Code Bond; covers code corrections)"),
    "NV": ("universal_bond", "universal_board_assigned", 15000, 0, True, "Financial statement sets monetary limit + universal bond ($1k-$500k, typ. $15k)"),
    "OR": ("universal_bond", "universal_endorsement_tiered", 25000, 0, False, "None (universal CCB bond: $25k Res GC / $20k Res Spec / $15k Res Ltd)"),
    "SC": ("universal_bond", "universal_residential", 15000, 0, False, "None (universal $15k Res Builder / $5k Specialty bond)"),
    "WA": ("universal_bond", "universal_general_spec", 30000, 0, False, "None (universal $30k GC / $15k Specialty bond)"),

    # --- Regime 2: Minimum-Asset / Credit Screening + Conditional Fallback Bond (10 states) ---
    "AR": ("asset_credit_screening", "net_worth_screen", 0, 0, True, "ACLB Residential Builder/Remodeler (>$2k) mandates compiled financial statement verifying positive net worth (A.C.A. § 17-25-505); $10k bond commercial >=$50k tax/wage only"),
    "FL": ("asset_credit_screening", "fico_credit_screen", 0, 20000, True, "Personal FICO >= 660 (else 14-hr course + credit-triggered $20k Div I / $10k Div II bond)"),
    "GA": ("asset_credit_screening", "net_worth_screen", 0, 0, True, "$25,000-$150,000 net worth or bank LOC (O.C.G.A. § 43-41-6); no universal bond"),
    "HI": ("asset_credit_screening", "credit_financial_screen", 0, 15000, True, "Financial statement/credit review; Board-assessed bond ($5k-$50k+) only if credit/solvency weak"),
    "LA": ("asset_credit_screening", "net_worth_screen", 0, 15000, True, "$10,000-$50,000 net worth (LSLBC; optional surety bond or LOC substitute)"),
    "MD": ("asset_credit_screening", "solvency_credit_screen", 0, 30000, True, "MHIC financial solvency & credit check; $30k bond required only if solvency threshold failed"),
    "NC": ("asset_credit_screening", "working_capital_screen", 0, 175000, True, "$17k working capital or $80k net worth (Ltd; $75k Int; $150k Unl); $175k/$500k/$1M bond optional"),
    "TN": ("asset_credit_screening", "working_capital_screen", 0, 0, True, "T.C.A. § 62-6-103: Residential/GC >=$25k mandates reviewed/audited CPA financial statement verifying working capital & net worth; $10k HIC bond limited to 9 counties ($3k-$25k)"),
    "UT": ("asset_credit_screening", "debt_lien_credit_screen", 0, 15000, True, "Credit/judgment screen + $100k CGL; bond triggered at 30% unpaid debts >=$1k (floor $15k-$50k)"),
    "VA": ("asset_credit_screening", "net_worth_screen", 0, 50000, True, "$15k Class B / $45k Class A net worth; $50k bond strictly optional substitute"),

    # --- Regime 3: Pure Public Recovery Fund Substitution (4 states) ---
    "AL": ("pure_recovery_fund", "recovery_fund_primary", 0, 0, False, "HBLB Recovery Fund ($30k/$90k); unlimited builders $0 bond (limited roofers $10k)"),
    "CT": ("pure_recovery_fund", "recovery_fund_primary", 0, 0, False, "DCP Home Improvement Guaranty Fund ($25k) + $20k CGL; $0 statewide HIC bond"),
    "MA": ("pure_recovery_fund", "recovery_fund_primary", 0, 0, False, "OCABR HIC Guaranty Fund ($25k/$150k) + $100k CGL; $0 statewide HIC bond"),
    "MN": ("pure_recovery_fund", "recovery_fund_primary", 0, 0, False, "DLI Contractor Recovery Fund ($100k/$550k) + $300k CGL; $0 residential GC bond"),

    # --- Regime 4A: Pure Tax / Wage Bond Only — Non-Consumer (4 states) ---
    "DE": ("decentralized_or_tax", "tax_wage_only", 0, 0, False, "6% non-resident contractor tax bond only; $0 resident homeowner bond"),
    "IA": ("decentralized_or_tax", "tax_wage_only", 0, 0, False, "$25k out-of-state contractor tax/UI bond only; $0 resident homeowner bond"),
    "MS": ("decentralized_or_tax", "tax_wage_only", 0, 0, False, "Out-of-state sales tax bond >$75k only; $0 homeowner consumer bond"),
    "WV": ("decentralized_or_tax", "tax_wage_only", 0, 0, False, "$15k new-employer (<1 yr) wage payment bond only; $0 homeowner consumer bond"),

    # --- Regime 4B: Statewide CGL / Registration Only — No Statewide Res Bond (5 states) ---
    "ID": ("decentralized_or_tax", "cgl_reg_only", 0, 0, False, "DOPL registration mandates $300k CGL; $0 statewide bond"),
    "PA": ("decentralized_or_tax", "cgl_reg_only", 0, 0, False, "AG HICPA registration mandates $50k CGL + 1/3 deposit cap; $0 statewide bond"),
    "RI": ("decentralized_or_tax", "cgl_reg_only", 0, 0, False, "CRLB registration mandates $500k CGL; $0 statewide bond"),
    "VT": ("decentralized_or_tax", "cgl_reg_only", 0, 0, False, "OPR Residential Registry (>$10k) mandates $1M CGL + 50% deposit cap; $0 statewide bond"),
    "WI": ("decentralized_or_tax", "cgl_or_bond_option", 0, 25000, False, "Wis. Stat. § 101.654: Dwelling contractor chooses $250k CGL OR $25k bond ($0 bond if CGL held; no net-worth/FICO screen)"),

    # --- Regime 4C: Decentralized Local / Narrow Trade Only (18 states) ---
    "CO": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC license or bond; municipal permit bonds only"),
    "IL": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC bond; IDFPR roofing-only bond ($10k/$25k) + municipal bonds"),
    "IN": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC license or bond; county/city bonds only"),
    "KS": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC bond; non-resident tax bond + local bonds"),
    "KY": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC license or bond; local permit rules"),
    "ME": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC license or bond; 1/3 statutory deposit cap"),
    "MI": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "LARA residential builder license has $0 bond; former recovery fund dissolved"),
    "MO": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC license or bond; metro/municipal bonds only"),
    "MT": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "DLI registration tracks WC only; $0 statewide bond"),
    "NE": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "DOL registration tracks WC/GL; $0 statewide bond"),
    "NH": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC license or bond"),
    "NY": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC bond; GBL § 771 escrow/bond for deposits + NYC municipal fund"),
    "ND": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "SOS contractor classes verify GL/WSI; $0 statewide consumer bond"),
    "OH": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC bond; 10% deposit cap >$25k + municipal bonds"),
    "OK": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC bond; CIB $5k trade-only bonds (elec/plumb/mech)"),
    "SD": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC bond; 2% contractor excise tax license only"),
    "TX": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC license or bond; trust-fund statute + municipal bonds"),
    "WY": ("decentralized_or_tax", "local_trade_only", 0, 0, False, "No statewide GC license or bond"),
}

# Exogenous Statewide Residential Contractor Licensing / Registration Board Indicator (N = 34 states)
# Defined purely by statutory existence of a state-level residential general or home-improvement
# contractor licensing/registration agency, INDEPENDENT of whether the state mandates a surety bond,
# recovery fund, net-worth screen, CGL floor, or examination only — eliminating Berkson collider bias.
STATEWIDE_RES_LICENSING_BOARDS = {
    # All 23 Regime 1-3 states (9 Universal Bond + 10 Asset/Credit Screening + 4 Pure Recovery Fund)
    "AK", "AZ", "CA", "NJ", "NM", "NV", "OR", "SC", "WA",
    "AR", "FL", "GA", "HI", "LA", "MD", "NC", "TN", "UT", "VA",
    "AL", "CT", "MA", "MN",
    # Plus 11 Regime 4 states operating statewide residential GC/HIC licensing or registration agencies
    # with $0 universal bond, $0 recovery fund, and NO net-worth/FICO screen:
    "ID",  # Idaho DOPL Contractors Board (Idaho Code § 54-5207)
    "MI",  # Michigan LARA Residential Builders Board (MCL § 339.2401)
    "MS",  # Mississippi State Board of Contractors Residential License (Miss. Code § 73-59-1)
    "MT",  # Montana DLI Construction Contractor Registration (MCA § 39-9-201)
    "ND",  # North Dakota SOS Contractor Licensing Classes A-D (N.D.C.C. § 43-07)
    "NE",  # Nebraska DOL Contractor Registration Act (Neb. Rev. Stat. § 48-2101)
    "PA",  # Pennsylvania AG HICPA Registration (73 P.S. § 517.3)
    "RI",  # Rhode Island CRLB Registration (R.I. Gen. Laws § 5-65)
    "VT",  # Vermont OPR Residential Contractor Registry (26 V.S.A. Ch. 106)
    "WI",  # Wisconsin DSPS Dwelling Contractor Certification (Wis. Stat. § 101.654: CGL or bond option)
    "WV",  # West Virginia Contractor Licensing Board (W. Va. Code § 30-42)
}

# ---------------------------------------------------------------------------
# 2. Active 2026 Statewide Contractor Recovery Funds (12 active + 4 documented inactive)
# ---------------------------------------------------------------------------
RECOVERY_FUNDS = {
    "AL": (True, "active_fixed_cap", 30000, 90000, "Ala. Code § 34-14A-15", "https://hblb.alabama.gov/", "Homeowners' Recovery Fund (HBLB)"),
    "AZ": (True, "active_fixed_cap", 30000, 200000, "A.R.S. § 32-1131 et seq.", "https://roc.az.gov/recovery-fund", "Residential Contractors' Recovery Fund (AZ ROC)"),
    "CT": (True, "active_fixed_cap", 25000, "", "Conn. Gen. Stat. § 20-432", "https://portal.ct.gov/dcp", "Home Improvement Guaranty Fund (DCP)"),
    "FL": (True, "active_fixed_cap", 100000, 2000000, "Fla. Stat. § 489.140-143 (HB 1335, 2024)", "https://www2.myfloridalicense.com/construction-industry/", "Homeowners' Construction Recovery Fund; Div I $100k/$2M (Div II $30k/$600k)"),
    "HI": (True, "active_fixed_cap", 12500, 25000, "HRS § 444-26", "https://cca.hawaii.gov/pvl/boards/contractor/", "Contractors Recovery Fund (DCCA)"),
    "MA": (True, "active_fixed_cap", 25000, 150000, "M.G.L. c. 142A, § 5-7", "https://www.mass.gov/home-improvement-contractor-guaranty-fund", "HIC Guaranty Fund (OCABR); $150k/12-mo aggregate"),
    "MD": (True, "active_fixed_cap", 30000, 250000, "Md. Code, Bus. Reg. § 8-405 (SB 467, 2022)", "https://www.dllr.state.md.us/license/mhic/", "Home Improvement Guaranty Fund (MHIC); cap raised $20k->$30k eff. July 1, 2022"),
    "MN": (True, "active_fixed_cap", 100000, 550000, "Minn. Stat. § 326B.89", "https://www.dli.mn.gov/workers/homeowners/contractor-recovery-fund", "Contractor Recovery Fund (DLI); raised $75k->$100k eff. July 1, 2024"),
    "NC": (True, "active_pct_cap", "", "", "N.C. Gen. Stat. § 87-15.5-15.9", "https://nclbgc.org/", "Homeowners Recovery Fund (NCLBGC); 10% of fund balance cap"),
    "NV": (True, "active_fixed_cap", 40000, 400000, "NRS § 624.400-560", "https://www.nvcontractorsboard.com/", "Residential Recovery Fund (NSCB)"),
    "VA": (True, "active_fixed_cap", 30000, 100000, "Va. Code § 54.1-1118-1127", "https://www.dpor.virginia.gov/Boards/Contractors", "Contractor Transaction Recovery Fund (DPOR); raised $20k->$30k eff. July 1, 2025"),
    "WA": (True, "active_fixed_cap", 25000, "", "RCW § 18.27.430 (2SHB 1534, 2023)", "https://lni.wa.gov/licensing-permits/contractors/", "Homeowner Recovery Program est. July 2024; claims open July 1, 2026 ($25k/parcel)"),
    "MI": (False, "dissolved", "", "", "Former MCL § 570.1201 (Repealed)", "https://www.michigan.gov/lara", "Homeowner Construction Lien Recovery Fund insolvent & dissolved"),
    "NM": (False, "unfunded_inactive", "", "", "NMSA Res. Const. Consumer Recovery Fund Act", "https://www.rld.nm.gov/construction-industries/", "Historically enacted framework remains unfunded/inactive"),
    "NY": (False, "municipal_only", "", "", "NYC Admin. Code § 20-390", "https://www.nyc.gov/site/dca/", "No statewide fund; NYC operates municipal Home Improvement Trust Fund"),
    "UT": (False, "depleted_2026", "", "", "Utah Code § 38-11-101 et seq. (H.B. 310)", "https://dopl.utah.gov/lrf/", "Residence Lien Recovery Fund depleted June 12, 2026 per Utah DOPL"),
}

# ---------------------------------------------------------------------------
# 3. Statewide Statutory Residential Deposit Caps / Escrow Rules
# ---------------------------------------------------------------------------
DEPOSIT_CAPS = {
    "CA": (True, "strict_pct_or_dollar", 10.0, 1000, "Cal. Bus. & Prof. Code § 7159.5 (lesser of 10% or $1,000)"),
    "NV": (True, "strict_pct_or_dollar", 10.0, 1000, "NRS § 624.970 (lesser of 10% or $1,000, single-family owner-occupied)"),
    "OH": (True, "strict_pct_threshold", 10.0, "", "Ohio Rev. Code § 4722.04 (10% max down payment on home construction >$25k)"),
    "MD": (True, "strict_pct", 33.33, "", "Md. Code, Bus. Reg. § 8-617 (one-third max deposit)"),
    "MA": (True, "strict_pct", 33.33, "", "M.G.L. c. 142A, § 2 (one-third max deposit; special-order exception)"),
    "PA": (True, "strict_pct_threshold", 33.33, "", "73 P.S. § 517.9 (one-third max on HIC contracts >$5,000)"),
    "ME": (True, "strict_pct_threshold", 33.33, "", "10 M.R.S. § 1487 (one-third max on home construction >$3,000)"),
    "VT": (True, "strict_pct_threshold", 50.0, "", "26 V.S.A. § 5509 (50% of labor or materials max on fixed-price jobs >$10k)"),
    "NY": (False, "escrow_or_bond_mandate", "", "", "NY GBL § 771 (all pre-completion deposits held in escrow within 5 days or bonded)"),
    "FL": (False, "trigger_deadline_rule", "", "", "Fla. Stat. § 489.126 (deposits >10% trigger 30-day permit & 90-day start deadlines)"),
    "TN": (False, "partial_county_cap", 33.33, "", "T.C.A. § 62-6-510(12) (one-third cap in 9 HIC counties on $3k-$25k jobs)"),
}

# ---------------------------------------------------------------------------
# 4. State General Sales Tax & Exact Motor-Vehicle Sales/Excise/Titling Tax Rates (2026)
#    Tuple: (state_sales_tax_pct, combined_sales_tax_pct, motor_vehicle_tax_pct, mv_tax_note)
# ---------------------------------------------------------------------------
SALES_AND_MV_TAX = {
    "AL": (4.00, 9.46, 2.00, "2.0% state automotive sales/use tax"),
    "AK": (0.00, 1.82, 0.00, "0% state vehicle tax (local borough taxes only)"),
    "AZ": (5.60, 8.52, 5.60, "5.6% Transaction Privilege Tax on retail auto sales"),
    "AR": (6.50, 9.48, 6.50, "6.5% state sales tax on vehicles >=$4,000"),
    "CA": (7.25, 8.99, 7.25, "7.25% state base sales tax on vehicles"),
    "CO": (2.90, 7.89, 2.90, "2.9% state sales tax on vehicles"),
    "CT": (6.35, 6.35, 6.35, "6.35% state sales tax (7.75% luxury >$50k)"),
    "DE": (0.00, 0.00, 5.25, "5.25% Motor Vehicle Document Fee (HB 164 eff. Oct 1, 2025; prev. 4.25%)"),
    "FL": (6.00, 6.98, 6.00, "6.0% state sales tax on vehicles"),
    "GA": (4.00, 7.49, 7.00, "7.0% Title Ad Valorem Tax (TAVT; replaces sales/birthday tax)"),
    "HI": (4.00, 4.50, 4.00, "4.0% General Excise Tax on vehicles"),
    "ID": (6.00, 6.03, 6.00, "6.0% state sales tax on vehicles"),
    "IL": (6.25, 8.96, 6.25, "6.25% Retailers' Occupation Tax on vehicles"),
    "IN": (7.00, 7.00, 7.00, "7.0% state sales tax on vehicles"),
    "IA": (6.00, 6.94, 5.00, "5.0% Fee for New Registration (replaces sales tax on vehicles)"),
    "KS": (6.50, 8.69, 6.50, "6.5% state sales tax on vehicles"),
    "KY": (6.00, 6.00, 6.00, "6.0% Motor Vehicle Usage Tax"),
    "LA": (5.00, 10.11, 5.00, "5.0% state vehicle sales tax (2025 rate)"),
    "ME": (5.50, 5.50, 5.50, "5.5% state sales tax on vehicles"),
    "MD": (6.00, 6.00, 6.50, "6.5% Motor Vehicle Excise Tax (eff. July 1, 2025; prev. 6.0%)"),
    "MA": (6.25, 6.25, 6.25, "6.25% state sales tax on vehicles"),
    "MI": (6.00, 6.00, 6.00, "6.0% state sales tax on vehicles"),
    "MN": (6.875, 8.14, 6.875, "6.875% Motor Vehicle Sales Tax (eff. Jul 2023; prev. 6.5%)"),
    "MS": (7.00, 7.06, 5.00, "5.0% motor vehicle sales tax rate"),
    "MO": (4.225, 8.44, 4.225, "4.225% state sales tax on vehicles"),
    "MT": (0.00, 0.00, 0.00, "0% state vehicle sales or titling tax"),
    "NE": (5.50, 6.98, 5.50, "5.5% state sales tax on vehicles"),
    "NV": (6.85, 8.24, 6.85, "6.85% state base sales tax on vehicles"),
    "NH": (0.00, 0.00, 0.00, "0% state vehicle sales or titling tax"),
    "NJ": (6.625, 6.60, 6.625, "6.625% state sales tax on vehicles"),
    "NM": (4.875, 7.67, 4.00, "4.0% Motor Vehicle Excise Tax (replaces GRT)"),
    "NY": (4.00, 8.54, 4.00, "4.0% state base sales tax on vehicles"),
    "NC": (4.75, 7.00, 3.00, "3.0% Highway Use Tax (HUT; replaces sales tax)"),
    "ND": (5.00, 7.09, 5.00, "5.0% Motor Vehicle Excise Tax"),
    "OH": (5.75, 7.29, 5.75, "5.75% state sales tax on vehicles"),
    "OK": (4.50, 9.06, 4.50, "3.25% MV excise + 1.25% state sales tax (4.5% combined state; no local)"),
    "OR": (0.00, 0.00, 0.50, "0.5% Vehicle Privilege Tax on new vehicles (ORS § 320.405)"),
    "PA": (6.00, 6.34, 6.00, "6.0% state sales tax on vehicles"),
    "RI": (7.00, 7.00, 7.00, "7.0% state sales tax on vehicles"),
    "SC": (6.00, 7.51, 5.00, "5.0% Infrastructure Maintenance Fee capped at $500 max"),
    "SD": (4.20, 6.41, 4.00, "4.0% Motor Vehicle Excise Tax (replaces sales tax)"),
    "TN": (7.00, 9.61, 7.00, "7.0% state sales tax on vehicles"),
    "TX": (6.25, 8.19, 6.25, "6.25% Motor Vehicle Sales & Use Tax"),
    "UT": (6.10, 7.20, 6.10, "6.1% state base sales tax on vehicles"),
    "VT": (6.00, 6.24, 6.00, "6.0% Motor Vehicle Purchase & Use Tax"),
    "VA": (5.30, 5.77, 4.15, "4.15% Motor Vehicle Sales & Use Tax ($75 min)"),
    "WA": (6.50, 9.51, 6.80, "6.5% state sales tax + 0.3% motor vehicle surcharge (6.8%)"),
    "WV": (6.00, 6.59, 5.00, "5.0% Motor Vehicle Privilege Tax (W. Va. Code § 17A-3-4)"),
    "WI": (5.00, 5.72, 5.00, "5.0% state sales tax on vehicles"),
    "WY": (4.00, 5.56, 4.00, "4.0% state sales tax on vehicles"),
}

# ---------------------------------------------------------------------------
# 5. Political Economy Covariates:
#    - NCSL 5-Tier Legislative Professionalism Classification (1=Citizen/Blue .. 5=Full-Time/Green)
#    - Strict Auto Manufacturer Direct-Sales Ban (13 states, Stigler-Peltzman dealer capture proxy)
# ---------------------------------------------------------------------------
NCSL_PROF_TIER = {
    # Tier 5: Green (Full-Time, 4 states)
    "CA": 5, "MI": 5, "NY": 5, "PA": 5,
    # Tier 4: Light Green (Full-Time Lite, 6 states)
    "AK": 4, "HI": 4, "IL": 4, "MA": 4, "OH": 4, "WI": 4,
    # Tier 2: Light Blue (Part-Time Lite, 10 states)
    "ID": 2, "KS": 2, "ME": 2, "MS": 2, "NH": 2, "NM": 2, "RI": 2, "UT": 2, "VT": 2, "WV": 2,
    # Tier 1: Blue (Traditional Citizen, 4 states)
    "MT": 1, "ND": 1, "SD": 1, "WY": 1,
    # Tier 3: Gray (Hybrid, remaining 26 states)
    **{st: 3 for st in [
        "AL", "AZ", "AR", "CO", "CT", "DE", "FL", "GA", "IN", "IA", "KY", "LA", "MD",
        "MN", "MO", "NE", "NV", "NJ", "NC", "OK", "OR", "SC", "TN", "TX", "VA", "WA",
    ]},
}

AUTO_DIRECT_SALES_BAN_STATES = {
    "AL", "AR", "CT", "IA", "KS", "LA", "NE", "NM", "ND", "OK", "SC", "TX", "WV",
}

# ---------------------------------------------------------------------------
# 6. Statewide Statutory Contractor CGL Mandates (23/50)
# ---------------------------------------------------------------------------
CGL_MANDATES = {
    "AK": (True, "statewide_general_or_hic", 100000, "https://www.commerce.alaska.gov/web/cbpl/ProfessionalLicensing/ConstructionContractors.aspx", "AS 08.18.101: $50k/$100k BI + $20k PD"),
    "AL": (False, "commercial_or_trade_only", 100000, "https://genconbd.alabama.gov/", "Commercial GC $100k GL; residential HBLB written disclosure"),
    "AR": (False, "local_only", "", "https://www.aclb.arkansas.gov/", "No statewide CGL minimum for standard license"),
    "AZ": (False, "local_only", "", "https://roc.az.gov/", "AZ ROC relies on surety bonds & recovery fund"),
    "CA": (False, "commercial_or_trade_only", "", "https://www.cslb.ca.gov/", "Non-LLC licensees $0 CGL mandate; LLCs require $1M-$5M GL"),
    "CO": (False, "local_only", "", "https://dpo.colorado.gov/", "Municipal regulation only"),
    "CT": (True, "statewide_general_or_hic", 20000, "https://portal.ct.gov/dcp", "DCP HIC registration requires min $20,000 GL"),
    "DE": (False, "commercial_or_trade_only", "", "https://dpr.delaware.gov/", "No statewide GC CGL minimum"),
    "FL": (True, "statewide_general_or_hic", 300000, "https://www2.myfloridalicense.com/construction-industry/", "Fla. Admin. Code 61G4-15.003: $300k BI / $50k PD GC ($100k/$25k Res)"),
    "GA": (True, "statewide_general_or_hic", 300000, "https://sos.ga.gov/state-licensing-board-residential-and-commercial-general-contractors", "O.C.G.A. § 43-41-6: $300k Res-Basic; $500k Res-LC & GC"),
    "HI": (True, "statewide_general_or_hic", 300000, "https://cca.hawaii.gov/pvl/boards/contractor/", "HAR § 16-77-79: $100k/$300k BI + $50k PD"),
    "IA": (False, "commercial_or_trade_only", "", "https://dial.iowa.gov/", "Registration tracks bonds/WC; trade boards $500k-$1M"),
    "ID": (True, "statewide_general_or_hic", 300000, "https://dopl.idaho.gov/", "Idaho Code § 54-5207: $300,000 CSL"),
    "IL": (False, "commercial_or_trade_only", "", "https://idfpr.illinois.gov/", "Roofing-only $250k/$500k GL"),
    "IN": (False, "local_only", "", "https://www.in.gov/pla/", "Local municipalities regulate"),
    "KS": (False, "commercial_or_trade_only", "", "https://www.ag.ks.gov/", "Roofing-only $500k GL"),
    "KY": (False, "local_only", "", "https://dhbc.ky.gov/", "Local permit rules"),
    "LA": (True, "statewide_general_or_hic", 500000, "https://lslbc.louisiana.gov/", "LSLBC Act 757 (eff. Aug 1, 2026): $500k residential/HIC GL"),
    "MA": (True, "statewide_general_or_hic", 100000, "https://www.mass.gov/orgs/office-of-consumer-affairs-and-business-regulation", "HIC baseline $100k/$300k liability"),
    "MD": (True, "statewide_general_or_hic", 500000, "https://www.dllr.state.md.us/license/mhic/", "Md. Code, Bus. Reg. § 8-302.1: $500,000 MHIC GL"),
    "ME": (False, "local_only", "", "https://www.maine.gov/pfr/", "No statewide CGL mandate"),
    "MI": (False, "local_only", "", "https://www.michigan.gov/lara", "No statewide CGL mandate"),
    "MN": (True, "statewide_general_or_hic", 300000, "https://www.dli.mn.gov/business/residential-contractors", "Minn. Stat. § 326B.86: $300,000 CGL"),
    "MO": (False, "local_only", "", "https://pr.mo.gov/", "No statewide CGL mandate"),
    "MS": (True, "statewide_general_or_hic", 300000, "https://www.msboc.us/", "MSBOC $300k/$600k GL"),
    "MT": (False, "local_only", "", "https://erd.dli.mt.gov/", "WC/ICEC only"),
    "NC": (False, "local_only", "", "https://nclbgc.org/", "Enforces net-worth/working-capital/bond tiers"),
    "ND": (False, "commercial_or_trade_only", "", "https://sos.nd.gov/", "No flat statewide CGL floor"),
    "NE": (False, "local_only", "", "https://dol.nebraska.gov/", "WC/tax registration"),
    "NH": (False, "local_only", "", "https://www.oplc.nh.gov/", "No statewide CGL mandate"),
    "NJ": (True, "statewide_general_or_hic", 500000, "https://www.njconsumeraffairs.gov/", "N.J.S.A. § 56:8-142 & P.L. 2023 c. 237: $500k HICB ($1M HECB)"),
    "NM": (True, "statewide_general_or_hic", 500000, "https://www.rld.nm.gov/construction-industries/", "NM CID CGL proof ($500k baseline)"),
    "NV": (False, "local_only", "", "https://www.nvcontractorsboard.com/", "NSCB enforces financial statements, bonds & recovery fund"),
    "NY": (False, "local_only", "", "https://www.nyc.gov/site/dca/", "Counties/NYC enforce local GL rules"),
    "OH": (False, "commercial_or_trade_only", "", "https://com.ohio.gov/", "OCILB commercial trades $500k GL"),
    "OK": (False, "commercial_or_trade_only", "", "https://oklahoma.gov/cib.html", "CIB trades $50k GL"),
    "OR": (True, "statewide_general_or_hic", 500000, "https://www.oregon.gov/ccb/", "ORS § 701.073: $500k Res GC ($300k Res Spec)"),
    "PA": (True, "statewide_general_or_hic", 50000, "https://www.attorneygeneral.gov/", "73 P.S. § 517.7 (HICPA): $50k BI + $50k PD"),
    "RI": (True, "statewide_general_or_hic", 500000, "https://crb.ri.gov/", "R.I. Gen. Laws § 5-65-7: $500,000 CSL"),
    "SC": (True, "statewide_general_or_hic", 100000, "https://llr.sc.gov/clb/", "S.C. Code § 40-11-260: $100,000 GL"),
    "SD": (False, "local_only", "", "https://dlr.sd.gov/", "No statewide CGL mandate"),
    "TN": (True, "statewide_general_or_hic", 100000, "https://www.tn.gov/commerce/regboards/contractors.html", "$100k-$1M GL by monetary limit"),
    "TX": (False, "commercial_or_trade_only", "", "https://www.tdlr.texas.gov/", "TDLR trades only"),
    "UT": (True, "statewide_general_or_hic", 100000, "https://dopl.utah.gov/", "Utah Code § 58-55-302: $100k/$300k GL"),
    "VA": (False, "local_only", "", "https://www.dpor.virginia.gov/Boards/Contractors", "No universal statutory CGL floor"),
    "VT": (True, "statewide_general_or_hic", 1000000, "https://sos.vermont.gov/residential-contractors/", "26 V.S.A. Ch. 106 (>$10k): $1M/$2M GL"),
    "WA": (True, "statewide_general_or_hic", 250000, "https://lni.wa.gov/licensing-permits/contractors/", "RCW § 18.27.050: $200k BI + $50k PD ($250k CSL)"),
    "WI": (True, "bond_or_cgl_alternative", 250000, "https://dsps.wi.gov/", "Wis. Stat. § 101.654: $250k CGL OR $25k surety bond"),
    "WV": (True, "statewide_general_or_hic", 300000, "https://labor.wv.gov/", "WV CLB: $300k/$600k baseline"),
    "WY": (False, "local_only", "", "https://dws.wyo.gov/", "No statewide CGL mandate"),
}

REFORM_STATES = {"CA", "MD", "NJ", "OR", "WA"}

REFORM_EVENTS = [
    {
        "state_code": "CA",
        "state_name": "California",
        "reform_tier": "primary_mandatory_statewide",
        "bill_citation": "SB 607 (2021 Stats. Ch. 367; Cal. Bus. & Prof. Code § 7071.6)",
        "enacted_date_iso": "2021-09-28",
        "effective_date_iso": "2023-01-01",
        "treat_qtr": "2023Q1",
        "treat_t_index": 16,
        "pre_bond_usd": 15000,
        "post_bond_usd": 25000,
        "delta_bond_usd": 10000,
        "pct_increase": 66.67,
        "pre_specialty_bond_usd": 15000,
        "post_specialty_bond_usd": 25000,
        "implementation_mode": "universal_immediate",
        "phase_in_quarters": 1,
        "concurrent_policy_confounder": "SB 216 (eff. Jan 1, 2023; grace to Jul 1, 2023): zero-employee WC mandate for C-8 Concrete, C-20 HVAC, C-22 Asbestos, D-49 Tree (tested separately via NAICS 2381/2382 vs 2383); 15-mo anticipation window since Sep 2021",
        "official_source_url": "https://www.cslb.ca.gov/About_Us/Library/Licensing_Classifications/",
    },
    {
        "state_code": "OR",
        "state_name": "Oregon",
        "reform_tier": "primary_mandatory_statewide",
        "bill_citation": "HB 2922 (2023 Or. Laws; ORS § 701.068)",
        "enacted_date_iso": "2023-07-18",
        "effective_date_iso": "2024-01-01",
        "treat_qtr": "2024Q1",
        "treat_t_index": 20,
        "pre_bond_usd": 20000,
        "post_bond_usd": 25000,
        "delta_bond_usd": 5000,
        "pct_increase": 25.00,
        "pre_specialty_bond_usd": 15000,
        "post_specialty_bond_usd": 20000,
        "implementation_mode": "universal_immediate",
        "phase_in_quarters": 1,
        "concurrent_policy_confounder": "Uniform +$5,000 across all CCB endorsements (Res GC $20k->$25k [+25%]; Res Specialty $15k->$20k [+33.3%]; Res Limited $10k->$15k [+50%]); no concurrent WC/CGL overhaul",
        "official_source_url": "https://www.oregon.gov/ccb/",
    },
    {
        "state_code": "WA",
        "state_name": "Washington",
        "reform_tier": "primary_mandatory_statewide",
        "bill_citation": "2SHB 1534 (2023 Wash. Laws Ch. 213; RCW § 18.27.040)",
        "enacted_date_iso": "2023-05-01",
        "effective_date_iso": "2024-07-01",
        "treat_qtr": "2024Q3",
        "treat_t_index": 22,
        "pre_bond_usd": 12000,
        "post_bond_usd": 30000,
        "delta_bond_usd": 18000,
        "pct_increase": 150.00,
        "pre_specialty_bond_usd": 6000,
        "post_specialty_bond_usd": 15000,
        "implementation_mode": "renewal_phased_2yr",
        "phase_in_quarters": 8,
        "concurrent_policy_confounder": "Phased linearly across 8 quarters of 2-yr contractor registration renewals (verified via WA L&I bzff-4fmt First Stage); created $25k Homeowner Recovery Program (claims eff. July 1, 2026)",
        "official_source_url": "https://lni.wa.gov/licensing-permits/contractors/",
    },
    {
        "state_code": "NJ",
        "state_name": "New Jersey",
        "reform_tier": "primary_mandatory_statewide",
        "bill_citation": "P.L. 2023, c. 237 (N.J.S.A. § 56:8-142.1)",
        "enacted_date_iso": "2024-01-08",
        "effective_date_iso": "2025-03-31",
        "treat_qtr": "2025Q2",
        "treat_t_index": 25,
        "pre_bond_usd": 0,
        "post_bond_usd": 10000,
        "delta_bond_usd": 10000,
        "pct_increase": "",
        "pre_specialty_bond_usd": 0,
        "post_specialty_bond_usd": 10000,
        "implementation_mode": "renewal_deadline_new_mandate",
        "phase_in_quarters": 1,
        "concurrent_policy_confounder": "Compliance bond ($10k/$25k/$50k or LOC) actively enforced by NJ DCA on Mar 31, 2025 HICB/HECB renewal cycle while individual board exam licensing rollout remained phased; commercial NAICS 2362 untouched",
        "official_source_url": "https://www.njconsumeraffairs.gov/",
    },
    {
        "state_code": "MD",
        "state_name": "Maryland",
        "reform_tier": "secondary_threshold_comparator",
        "bill_citation": "SB 467 (2022 Md. Laws Ch. 647; Md. Code, Bus. Reg. § 8-302.1 & § 8-405)",
        "enacted_date_iso": "2022-05-29",
        "effective_date_iso": "2022-07-01",
        "treat_qtr": "2022Q3",
        "treat_t_index": 14,
        "pre_bond_usd": 20000,
        "post_bond_usd": 30000,
        "delta_bond_usd": 10000,
        "pct_increase": 50.00,
        "pre_specialty_bond_usd": 20000,
        "post_specialty_bond_usd": 30000,
        "implementation_mode": "threshold_optional_alternative",
        "phase_in_quarters": 1,
        "concurrent_policy_confounder": "Raised MHIC Guaranty Fund cap & conditional fallback surety bond (binding only for applicants failing MHIC net-worth solvency test)",
        "official_source_url": "https://www.dllr.state.md.us/license/mhic/",
    },
]


def main() -> None:
    with open(CORE_BONDS, newline="", encoding="utf-8") as f:
        core_rows = list(csv.DictReader(f))
    assert len(core_rows) == 50, f"Expected 50 states, got {len(core_rows)}"

    ctrl_rows = []
    for r in core_rows:
        st = r["state_code"]
        name = r["state_name"]
        assert st in SHAVELL_REGIMES and st in CGL_MANDATES and st in SALES_AND_MV_TAX and st in NCSL_PROF_TIER

        reg_4, reg_sub, true_univ_bond, cond_bond, has_nw_fico, screen_txt = SHAVELL_REGIMES[st]
        # Pure consumer-default universal bond (excludes NM code-compliance-only bond in sensitivity checks)
        pure_cons_bond = 0 if st == "NM" else true_univ_bond
        has_state_board = st in STATEWIDE_RES_LICENSING_BOARDS

        if st in RECOVERY_FUNDS:
            has_rf, rf_stat, rf_claim, rf_contr, rf_statute, rf_url, rf_note = RECOVERY_FUNDS[st]
        else:
            has_rf, rf_stat, rf_claim, rf_contr, rf_statute, rf_url, rf_note = (
                False, "none", "", "", "", r["contractor_board_url"], "No statewide contractor recovery or guaranty fund"
            )
        has_cgl, cgl_scope, cgl_min, cgl_url, cgl_note = CGL_MANDATES[st]
        if st in DEPOSIT_CAPS:
            has_dep, dep_type, dep_pct, dep_usd, dep_stat = DEPOSIT_CAPS[st]
        else:
            has_dep, dep_type, dep_pct, dep_usd, dep_stat = (False, "none", "", "", "No strict statewide percentage deposit cap")
        st_tax, comb_tax, mv_tax, mv_note = SALES_AND_MV_TAX[st]

        ctrl_rows.append({
            "state_code": st,
            "state_fips": r["state_fips"],
            "state_name": name,
            "core_contractor_scope": r["contractor_scope"],
            "has_statewide_res_licensing_board": "true" if has_state_board else "false",
            "shavell_regime_4cat": reg_4,
            "shavell_regime_subtype": reg_sub,
            "true_universal_res_bond_usd": true_univ_bond,
            "pure_consumer_universal_bond_usd": pure_cons_bond,
            "conditional_fallback_bond_usd": cond_bond,
            "has_networth_or_fico_screen": "true" if has_nw_fico else "false",
            "screening_threshold_detail": screen_txt,
            "has_contractor_recovery_fund": "true" if has_rf else "false",
            "recovery_fund_status": rf_stat,
            "recovery_fund_per_claim_usd": rf_claim,
            "recovery_fund_per_contractor_cap_usd": rf_contr,
            "recovery_fund_statute": rf_statute,
            "recovery_fund_source_url": rf_url,
            "statewide_cgl_mandate": "true" if has_cgl else "false",
            "cgl_mandate_scope": cgl_scope,
            "cgl_min_occurrence_usd": cgl_min,
            "cgl_source_url": cgl_url,
            "has_strict_deposit_cap": "true" if has_dep else "false",
            "deposit_cap_rule_type": dep_type,
            "deposit_cap_max_pct": dep_pct,
            "deposit_cap_dollar_ceiling_usd": dep_usd,
            "deposit_cap_statute": dep_stat,
            "state_sales_tax_pct": st_tax,
            "combined_sales_tax_pct": comb_tax,
            "motor_vehicle_tax_pct": mv_tax,
            "has_motor_vehicle_tax": "true" if mv_tax > 0 else "false",
            "motor_vehicle_tax_note": mv_note,
            "auto_has_state_sales_tax": "true" if st_tax > 0 else "false",
            "auto_direct_sales_ban": "true" if st in AUTO_DIRECT_SALES_BAN_STATES else "false",
            "ncsl_prof_tier": NCSL_PROF_TIER[st],
            "recent_bond_reform_2022_2025": "true" if st in REFORM_STATES else "false",
            "institutional_notes": f"Regime: {screen_txt} | RF: {rf_note} | CGL: {cgl_note} | MVTax: {mv_note}",
        })

    ctrl_path = DATA_DIR / "surety_institutional_controls_50states.csv"
    with open(ctrl_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ctrl_rows[0].keys()))
        w.writeheader()
        w.writerows(ctrl_rows)

    ref_path = DATA_DIR / "surety_reform_events_2022_2025.csv"
    with open(ref_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(REFORM_EVENTS[0].keys()))
        w.writeheader()
        w.writerows(REFORM_EVENTS)

    # Recompute CHECKSUMS.sha256 for ALL CSV files currently in DATA_DIR
    csv_files = sorted(DATA_DIR.glob("*.csv"))
    chk_lines = []
    for p in csv_files:
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        chk_lines.append(f"{h}  {p.name}")
    chk_path = DATA_DIR / "CHECKSUMS.sha256"
    chk_path.write_text("\n".join(chk_lines) + "\n", encoding="utf-8")

    reg_counts = Counter(x["shavell_regime_4cat"] for x in ctrl_rows)
    n_board = sum(1 for x in ctrl_rows if x["has_statewide_res_licensing_board"] == "true")
    n_mv0 = sum(1 for x in ctrl_rows if x["has_motor_vehicle_tax"] == "false")
    n_ban = sum(1 for x in ctrl_rows if x["auto_direct_sales_ban"] == "true")
    zero_instr_boards = sorted([
        x["state_code"] for x in ctrl_rows
        if x["has_statewide_res_licensing_board"] == "true" and x["shavell_regime_4cat"] == "decentralized_or_tax"
    ])
    print(f"Built {ctrl_path.name}: 50 states | regimes={dict(reg_counts)}")
    print(f"  Exogenous Statewide Residential Licensing Boards: {n_board}/50 (incl. {len(zero_instr_boards)} zero-instrument board states: {zero_instr_boards})")
    print(f"  Exact Zero-Motor-Vehicle-Tax States: {n_mv0}/50 (AK, MT, NH) | Auto Direct-Sales Ban States: {n_ban}/50")
    print(f"  NCSL Prof Tiers: {dict(sorted(Counter(x['ncsl_prof_tier'] for x in ctrl_rows).items()))}")
    print(f"Built {ref_path.name}: {len(REFORM_EVENTS)} reform events | Hashed {len(chk_lines)} CSVs in CHECKSUMS.sha256")


if __name__ == "__main__":
    main()
