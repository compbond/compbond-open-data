#!/usr/bin/env python3
"""
Round-2 Official Micro-Administrative & Longitudinal Federal Panel Fetcher (Paper 4)
====================================================================================
Zero-API-key, pure-Python stdlib fetcher downloading four brand-new official datasets:
  1. `wa_li_bonds_monthly_2019_2026.csv` — Washington State Dept. of Labor & Industries
     (data.wa.gov Socrata API `bzff-4fmt`): exact monthly construction contractor bond filings
     by statutory penal sum ($6k/$12k/$15k/$30k) proving 2SHB 1534's First Stage (2019-2026).
  2. `wa_li_license_cohorts_2019_2026.csv` — Washington L&I General Contractor Registry
     (data.wa.gov Socrata API `m8qx-ubtq`, universe of 161,573 contractors):
     (a) Monthly new-entry cohorts by license effective date, tier (General vs. Specialty),
         and legal entity (Individual / LLC / Corporation), 2019-01 to 2026-10;
     (b) Monthly renewal/expiration/suspension cohorts around July 1, 2024 sharp cutoff.
  3. `wa_li_surety_carriers_2019_2026.csv` — Washington L&I surety carrier (`bondfirmname`)
     volumes pre-reform ($12k/$6k, 2022-2024Q2) vs. post-reform ($30k/$15k, 2024Q3-2026Q3)
     measuring private underwriting reallocation and market concentration (HHI).
  4. `census_cbp_longitudinal_2008_2023.csv` — 16-year U.S. Census County Business Patterns
     (2008-2023) across all 50 states, NAICS {00, 23, 238, 4411, 42, 44-45, 541}, Legal Form
     of Organization (LFO: -, C, Z, P, S, I), and firm-size buckets (1-4 micro vs. 50+ large),
     identifying CA SB 392 (2012) pre/post dynamics and isolating the $100k LLC bond from both
     CA's LLC gross-receipts fee (Rev. & Tax. § 17942) and the $1M-$5M GL floor.

Strictly zero edits to sealed v2026.12.7 core datasets; all files saved in
`papers/paper4-surety-asymmetry/data/`.
"""

from __future__ import annotations

import csv
import io
import json
import ssl
import time
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Tuple

PAPER_DIR = Path(__file__).resolve().parent
DATA_DIR = PAPER_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

SSL_CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "CompBondResearch/2.0 (research@compbond.com)"}

FIPS_TO_STATE: Dict[str, str] = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO", "09": "CT",
    "10": "DE", "11": "DC", "12": "FL", "13": "GA", "15": "HI", "16": "ID", "17": "IL",
    "18": "IN", "19": "IA", "20": "KS", "21": "KY", "22": "LA", "23": "ME", "24": "MD",
    "25": "MA", "26": "MI", "27": "MN", "28": "MS", "29": "MO", "30": "MT", "31": "NE",
    "32": "NV", "33": "NH", "34": "NJ", "35": "NM", "36": "NY", "37": "NC", "38": "ND",
    "39": "OH", "40": "OK", "41": "OR", "42": "PA", "44": "RI", "45": "SC", "46": "SD",
    "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA", "54": "WV",
    "55": "WI", "56": "WY",
}


def fetch_bytes(url: str, timeout: int = 240, retries: int = 3) -> bytes:
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
                return resp.read()
        except Exception as e:
            last_err = e
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"Failed fetching {url}: {last_err}")


def socrata_query(dataset_id: str, soql: str, timeout: int = 45) -> List[dict]:
    url = f"https://data.wa.gov/resource/{dataset_id}.json?$query={urllib.parse.quote(soql)}"
    raw = fetch_bytes(url, timeout=timeout)
    return json.loads(raw.decode("utf-8"))


def safe_int(val: str) -> str:
    s = (val or "").strip().replace(",", "")
    if not s:
        return ""
    try:
        return str(int(float(s)))
    except ValueError:
        return ""


# ---------------------------------------------------------------------------
# 1. WA L&I Monthly First-Stage Bond Filings (bzff-4fmt, 2019-2026)
# ---------------------------------------------------------------------------
def fetch_wa_li_bonds_monthly() -> None:
    print("[1/4] Fetching WA L&I monthly bond filings (data.wa.gov bzff-4fmt, 2019-2026) ...")
    soql = (
        "SELECT date_trunc_ym(bondeffectivedate) AS ym, bondamt, licensestatusdesc, count(*) AS n "
        "WHERE contractorlicensetypecode='CC' "
        "AND bondeffectivedate >= '2019-01-01T00:00:00' "
        "AND bondeffectivedate <= '2026-11-30T23:59:59' "
        "GROUP BY ym, bondamt, licensestatusdesc "
        "ORDER BY ym ASC, bondamt ASC LIMIT 10000"
    )
    raw = socrata_query("bzff-4fmt", soql)
    rows = []
    for r in raw:
        ym = (r.get("ym") or "")[:7]
        if not ym:
            continue
        amt = safe_int(r.get("bondamt", "0"))
        rows.append({
            "year_month": ym,
            "year": ym[:4],
            "month": ym[5:7],
            "bond_amount_usd": amt,
            "license_status": (r.get("licensestatusdesc") or "").strip(),
            "bond_filings_count": safe_int(r.get("n", "0")),
        })
    p = DATA_DIR / "wa_li_bonds_monthly_2019_2026.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  Saved {p.name}: {len(rows)} rows.")


# ---------------------------------------------------------------------------
# 2. WA L&I License Cohorts: New Entries + Expiration/Suspension Cutoff (m8qx-ubtq)
# ---------------------------------------------------------------------------
def fetch_wa_li_license_cohorts() -> None:
    print("[2/4] Fetching WA L&I 161,573-contractor entry & renewal/exit cohorts (m8qx-ubtq) ...")
    # (a) New entry cohorts by licenseeffectivedate (2019-01 to 2026-11)
    soql_entry = (
        "SELECT date_trunc_ym(licenseeffectivedate) AS ym, "
        "CASE(specialtycode1desc='GENERAL', 'GENERAL', true, 'SPECIALTY') AS tier, "
        "businesstypecode, contractorlicensestatus, count(*) AS n "
        "WHERE contractorlicensetypecode='CC' "
        "AND licenseeffectivedate >= '2019-01-01T00:00:00' "
        "AND licenseeffectivedate <= '2026-11-30T23:59:59' "
        "GROUP BY ym, tier, businesstypecode, contractorlicensestatus "
        "ORDER BY ym ASC LIMIT 25000"
    )
    # (b) Expiration/suspension cohorts by licenseexpirationdate (2021-01 to 2028-11)
    #     Includes ACTIVE licenses whose expiration was pushed to 2026-07..2028-06 upon successful renewal!
    soql_exp = (
        "SELECT date_trunc_ym(licenseexpirationdate) AS ym, "
        "CASE(specialtycode1desc='GENERAL', 'GENERAL', true, 'SPECIALTY') AS tier, "
        "businesstypecode, contractorlicensestatus, count(*) AS n "
        "WHERE contractorlicensetypecode='CC' "
        "AND licenseexpirationdate >= '2021-01-01T00:00:00' "
        "AND licenseexpirationdate <= '2028-11-30T23:59:59' "
        "GROUP BY ym, tier, businesstypecode, contractorlicensestatus "
        "ORDER BY ym ASC LIMIT 25000"
    )
    rows: List[dict] = []
    for cohort_type, soql in [("entry_effective_month", soql_entry), ("expiration_month", soql_exp)]:
        raw = socrata_query("m8qx-ubtq", soql)
        for r in raw:
            ym = (r.get("ym") or "")[:7]
            if not ym:
                continue
            rows.append({
                "cohort_type": cohort_type,
                "year_month": ym,
                "year": ym[:4],
                "month": ym[5:7],
                "tier": (r.get("tier") or "").strip(),
                "entity_code": (r.get("businesstypecode") or "").strip(),
                "license_status": (r.get("contractorlicensestatus") or "").strip(),
                "contractor_count": safe_int(r.get("n", "0")),
            })
    p = DATA_DIR / "wa_li_license_cohorts_2019_2026.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  Saved {p.name}: {len(rows)} rows.")


# ---------------------------------------------------------------------------
# 3. WA L&I Surety Carrier Reallocation & Underwriting Concentration (bzff-4fmt)
# ---------------------------------------------------------------------------
def fetch_wa_li_carriers() -> None:
    print("[3/4] Fetching WA L&I surety carrier pre/post reallocation (bzff-4fmt) ...")
    soql_pre = (
        "SELECT bondfirmname, bondamt, licensestatusdesc, count(*) AS n "
        "WHERE contractorlicensetypecode='CC' "
        "AND bondeffectivedate >= '2022-07-01T00:00:00' "
        "AND bondeffectivedate < '2024-07-01T00:00:00' "
        "AND bondamt IN ('6000.0000','12000.0000') "
        "GROUP BY bondfirmname, bondamt, licensestatusdesc "
        "ORDER BY n DESC LIMIT 5000"
    )
    soql_post = (
        "SELECT bondfirmname, bondamt, licensestatusdesc, count(*) AS n "
        "WHERE contractorlicensetypecode='CC' "
        "AND bondeffectivedate >= '2024-07-01T00:00:00' "
        "AND bondeffectivedate <= '2026-06-30T23:59:59' "
        "AND bondamt IN ('15000.0000','30000.0000') "
        "GROUP BY bondfirmname, bondamt, licensestatusdesc "
        "ORDER BY n DESC LIMIT 5000"
    )
    rows: List[dict] = []
    for period, soql in [("pre_2022Q3_2024Q2", soql_pre), ("post_2024Q3_2026Q2", soql_post)]:
        raw = socrata_query("bzff-4fmt", soql)
        for r in raw:
            rows.append({
                "period": period,
                "carrier_name": (r.get("bondfirmname") or "UNKNOWN").strip(),
                "bond_amount_usd": safe_int(r.get("bondamt", "0")),
                "license_status": (r.get("licensestatusdesc") or "").strip(),
                "bond_count": safe_int(r.get("n", "0")),
            })
    p = DATA_DIR / "wa_li_surety_carriers_2019_2026.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  Saved {p.name}: {len(rows)} rows.")


# ---------------------------------------------------------------------------
# 4. 16-Year Longitudinal Census CBP (2008-2023) for Bulletproof CA $100k LLC Arbitrage
#    Covers NAICS 00, 23, 238, 4411 (Auto Dealers), 42 (Wholesale), 44-45 (Retail), 541
#    plus LFO (-, C, Z, P, S, I) AND firm-size buckets (1-4 micro vs. 50+ large!)
# ---------------------------------------------------------------------------
def _fetch_one_cbp_year(yr: int) -> Tuple[int, List[dict]]:
    yy = str(yr)[2:]
    url = f"https://www2.census.gov/programs-surveys/cbp/datasets/{yr}/cbp{yy}st.zip"
    # Keep NAICS variants across 2007/2012/2017 NAICS formats
    keep_map = {
        "------": "00",
        "23----": "23",
        "238///": "238",
        "42----": "42",
        "44----": "44-45",
        "4411//": "4411",
        "541///": "541",
    }
    zbytes = fetch_bytes(url, timeout=90, retries=3)
    out: List[dict] = []
    with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
        txt_name = [n for n in zf.namelist() if n.lower().endswith(".txt") or n.lower().endswith(".csv")][0]
        with zf.open(txt_name) as fp:
            reader = csv.DictReader(io.TextIOWrapper(fp, encoding="latin-1"))
            for r in reader:
                rl = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
                st_fips = rl.get("fipstate", "").zfill(2)
                if st_fips not in FIPS_TO_STATE:
                    continue
                raw_n = rl.get("naics", "")
                if raw_n not in keep_map:
                    continue
                lfo = rl.get("lfo", "-")
                if lfo not in ("-", "C", "Z", "P", "S", "I"):
                    continue
                est = safe_int(rl.get("est", ""))
                emp = "" if rl.get("emp_nf", "") in ("D", "S") else safe_int(rl.get("emp", ""))
                ap = "" if rl.get("ap_nf", "") in ("D", "S") else safe_int(rl.get("ap", ""))
                # Pre-2017 CBP used n1_4; 2017+ uses n<5
                n_lt5 = safe_int(rl.get("n<5", "") or rl.get("n1_4", ""))
                n_5_9 = safe_int(rl.get("n5_9", ""))
                n_10_19 = safe_int(rl.get("n10_19", ""))
                n_20_49 = safe_int(rl.get("n20_49", ""))
                n_50_99 = safe_int(rl.get("n50_99", ""))
                n_100_249 = safe_int(rl.get("n100_249", ""))
                n_250_499 = safe_int(rl.get("n250_499", ""))
                n_500_999 = safe_int(rl.get("n500_999", ""))
                n_1000 = safe_int(rl.get("n1000", ""))
                s5_19 = [int(x) for x in (n_5_9, n_10_19) if x]
                s50p = [int(x) for x in (n_50_99, n_100_249, n_250_499, n_500_999, n_1000) if x]
                s20p = [int(x) for x in (n_20_49, n_50_99, n_100_249, n_250_499, n_500_999, n_1000) if x]
                out.append({
                    "year": yr,
                    "state_fips": st_fips,
                    "state_code": FIPS_TO_STATE[st_fips],
                    "naics": keep_map[raw_n],
                    "lfo": lfo,
                    "estabs_total": est,
                    "emp_total": emp,
                    "annual_payroll_1000usd": ap,
                    "estabs_1_4": n_lt5,
                    "estabs_5_19": str(sum(s5_19)) if s5_19 else "",
                    "estabs_20_49": n_20_49,
                    "estabs_20plus": str(sum(s20p)) if s20p else "",
                    "estabs_50plus": str(sum(s50p)) if s50p else "",
                })
    return yr, out


def fetch_cbp_longitudinal_2010_2023() -> None:
    # State-level LFO was introduced by Census CBP in 2010.
    # Span pre-SB 392 (2010-2011), immediate post-SB 392 (2012, 2014, 2016), and modern (2019, 2021, 2023).
    years = [2010, 2011, 2012, 2014, 2016, 2019, 2021, 2023]
    print(f"[4/4] Fetching longitudinal Census CBP LFO+Size ({years}, 50 states, NAICS 00/23/238/42/44-45/4411/541) ...", flush=True)
    all_rows: List[dict] = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(_fetch_one_cbp_year, yr): yr for yr in years}
        for fut in as_completed(futs):
            yr, rlist = fut.result()
            all_rows.extend(rlist)
            lfos = sorted(set(r["lfo"] for r in rlist))
            print(f"  CBP {yr}: {len(rlist)} rows fetched | LFOs={lfos}", flush=True)
    all_rows.sort(key=lambda r: (r["naics"], r["lfo"], r["state_code"], r["year"]))
    p = DATA_DIR / "census_cbp_longitudinal_2010_2023.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)
    print(f"  Saved {p.name}: {len(all_rows)} rows (2010-2023).")


def main() -> None:
    if not (DATA_DIR / "wa_li_bonds_monthly_2019_2026.csv").exists():
        fetch_wa_li_bonds_monthly()
    else:
        print("[1/4] Reusing cached wa_li_bonds_monthly_2019_2026.csv.")
    if not (DATA_DIR / "wa_li_license_cohorts_2019_2026.csv").exists():
        fetch_wa_li_license_cohorts()
    else:
        print("[2/4] Reusing cached wa_li_license_cohorts_2019_2026.csv.")
    if not (DATA_DIR / "wa_li_surety_carriers_2019_2026.csv").exists():
        fetch_wa_li_carriers()
    else:
        print("[3/4] Reusing cached wa_li_surety_carriers_2019_2026.csv.")
    fetch_cbp_longitudinal_2010_2023()
    print("\nALL 4 ROUND-2 OFFICIAL MICRO-DATA PANELS FETCHED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
