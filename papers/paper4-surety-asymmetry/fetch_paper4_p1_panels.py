#!/usr/bin/env python3
"""
Zero-API-Key Official Federal Micro-Panel Fetcher for Paper 4 (P1 Upgrade)
==========================================================================
Downloads and constructs six verified federal micro-data panels inside
`papers/paper4-surety-asymmetry/data/` using only Python 3.9+ standard library:

  1. `census_border_county_pairs.csv`
     Official U.S. Census Bureau contiguous cross-state border-county pairs
     along CA, OR, WA, and NJ state boundaries (Dube-Lester-Reich 2010 design).
  2. `qcew_state_4digit_2361_2362_2019_2026.csv`
     BLS QCEW 51-jurisdiction quarterly panel (2019 Q1 - 2026 Q2) for 4-digit
     NAICS 2361 (Residential Building), 2362 (Nonresidential Building),
     2381 (Foundation/Structure/Exterior), 2382 (Building Equipment / HVAC),
     and 2383 (Building Finishing).
  3. `qcew_border_counties_2019_2026.csv`
     BLS QCEW quarterly panel (2019 Q1 - 2026 Q2) for all official contiguous
     border counties along CA, OR, WA, and NJ borders across NAICS 238, 2361,
     2362, 541, and 10.
  4. `qcew_size_class_q1_2019_2026.csv`
     BLS QCEW Q1 firm-size stratified panel (2019 Q1 - 2026 Q1, size_code 1..9)
     for NAICS 23 (Construction), 54 (Professional Services), and 10 (Total Private).
  5. `bls_bed_construction_flows_2019_2026.csv`
     BLS Business Employment Dynamics (BED) quarterly seasonally adjusted
     establishment openings/closings & job flows (2019 Q1 - 2026 Q1) by state
     for Construction (100020), Professional & Business Services (200070), and
     Total Private Births/Deaths (000000).
  6. `census_nes_nonemployers_2019_2024.csv`
     U.S. Census Nonemployer Statistics (2019-2024) zero-employee 1099 sole
     proprietors by state, NAICS (00, 23, 236, 2361, 2362, 237, 238, 2381-2383,
     4411, 541), and Legal Form of Organization (LFO).
  7. `census_cbp_size_and_payroll_2019_2023.csv`
     U.S. Census County Business Patterns (2019-2023) by state, NAICS, LFO,
     annual payroll, employment, and establishment size buckets (n<5 .. n1000+).

Strictly respects BLS CIPSEA (`disclosure_code == "N"`) and Census disclosure
flags without imputation. Never modifies core repository `data/*`.
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import ssl
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "CompBond-Research-Program/2.0 (research@compbond.com)",
    "Accept-Encoding": "gzip, deflate",
}
SSL_CTX = ssl.create_default_context()

FIPS_TO_STATE: Dict[str, str] = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO",
    "09": "CT", "10": "DE", "11": "DC", "12": "FL", "13": "GA", "15": "HI",
    "16": "ID", "17": "IL", "18": "IN", "19": "IA", "20": "KS", "21": "KY",
    "22": "LA", "23": "ME", "24": "MD", "25": "MA", "26": "MI", "27": "MN",
    "28": "MS", "29": "MO", "30": "MT", "31": "NE", "32": "NV", "33": "NH",
    "34": "NJ", "35": "NM", "36": "NY", "37": "NC", "38": "ND", "39": "OH",
    "40": "OK", "41": "OR", "42": "PA", "44": "RI", "45": "SC", "46": "SD",
    "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA",
    "54": "WV", "55": "WI", "56": "WY",
}

TREATED_BORDERS: Set[Tuple[str, str]] = {
    ("CA", "NV"), ("CA", "AZ"), ("CA", "OR"),
    ("OR", "ID"), ("OR", "NV"), ("OR", "WA"),
    ("WA", "ID"),
    ("NJ", "PA"), ("NJ", "NY"), ("NJ", "DE"),
}

QUARTERS: List[Tuple[int, int, int]] = []
_t = 0
for _y in range(2019, 2027):
    for _q in range(1, 5):
        if _y == 2026 and _q > 2:
            break
        QUARTERS.append((_y, _q, _t))
        _t += 1


def fetch_bytes(url: str, retries: int = 3, timeout: int = 35) -> bytes:
    last_err: Optional[Exception] = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
                raw = resp.read()
                if resp.headers.get("Content-Encoding", "").lower() == "gzip":
                    raw = gzip.decompress(raw)
                return raw
        except Exception as e:
            last_err = e
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def safe_float(val: str) -> str:
    s = (val or "").strip()
    if not s:
        return ""
    try:
        return str(float(s))
    except ValueError:
        return ""


def safe_int(val: str) -> str:
    s = (val or "").strip()
    if not s:
        return ""
    try:
        return str(int(float(s)))
    except ValueError:
        return ""


# ---------------------------------------------------------------------------
# 1. Official Census Contiguous Border-County Pairs
# ---------------------------------------------------------------------------
def build_border_county_pairs() -> Tuple[List[dict], Set[str]]:
    print("[1/6] Fetching official Census county_adjacency.txt ...")
    raw = fetch_bytes("https://www2.census.gov/geo/docs/reference/county_adjacency.txt").decode("latin-1")
    cur_name, cur_fips = "", ""
    pairs_seen: Set[Tuple[str, str]] = set()
    rows: List[dict] = []
    border_fips: Set[str] = set()

    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        if parts[0].strip():
            cur_name = parts[0].strip().strip('"')
            cur_fips = parts[1].strip().zfill(5)
        nbr_name = parts[2].strip().strip('"')
        nbr_fips = parts[3].strip().zfill(5)
        if not cur_fips or not nbr_fips or cur_fips == nbr_fips:
            continue
        st1 = FIPS_TO_STATE.get(cur_fips[:2])
        st2 = FIPS_TO_STATE.get(nbr_fips[:2])
        if not st1 or not st2 or st1 == st2:
            continue
        if (st1, st2) in TREATED_BORDERS or (st2, st1) in TREATED_BORDERS:
            a, b = (cur_fips, nbr_fips) if cur_fips < nbr_fips else (nbr_fips, cur_fips)
            if (a, b) in pairs_seen:
                continue
            pairs_seen.add((a, b))
            n_a, s_a = (cur_name, st1) if a == cur_fips else (nbr_name, st2)
            n_b, s_b = (nbr_name, st2) if b == nbr_fips else (cur_name, st1)
            # Determine border segment type
            treated_set = {"CA", "OR", "WA", "NJ"}
            if s_a in treated_set and s_b in treated_set:
                seg_type = "treated_staggered_pair"
            else:
                seg_type = "treated_vs_never_treated"
            rows.append({
                "pair_id": f"{a}_{b}",
                "border_segment": f"{min(s_a, s_b)}-{max(s_a, s_b)}",
                "pair_type": seg_type,
                "county_a_fips": a,
                "county_a_state": s_a,
                "county_a_name": n_a,
                "county_b_fips": b,
                "county_b_state": s_b,
                "county_b_name": n_b,
            })
            border_fips.add(a)
            border_fips.add(b)

    rows.sort(key=lambda r: (r["border_segment"], r["pair_id"]))
    out_path = DATA_DIR / "census_border_county_pairs.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  Saved {out_path.name}: {len(rows)} official contiguous pairs covering {len(border_fips)} unique border counties.")
    return rows, border_fips


# ---------------------------------------------------------------------------
# 2 & 3. BLS QCEW 4-Digit State Panel + Border-County Panel (2019 Q1 - 2026 Q2)
# ---------------------------------------------------------------------------
def _fetch_one_qcew(year: int, qtr: int, t_idx: int, naics: str, border_fips: Set[str]) -> Tuple[List[dict], List[dict]]:
    url = f"https://data.bls.gov/cew/data/api/{year}/{qtr}/industry/{naics}.csv"
    raw = fetch_bytes(url).decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(raw))
    st_rows: List[dict] = []
    cty_rows: List[dict] = []
    want_state = naics in ("2361", "2362", "2381", "2382", "2383")
    want_county = naics in ("238", "2361", "2362", "541", "10")

    for r in reader:
        if r.get("own_code") != "5" or r.get("size_code") != "0":
            continue
        af = (r.get("area_fips") or "").strip()
        agg = (r.get("agglvl_code") or "").strip()
        disc = (r.get("disclosure_code") or "").strip()
        estabs = safe_int(r.get("qtrly_estabs", ""))
        if disc == "N":
            m1 = m2 = m3 = avg_emp = wages = wkly = ""
        else:
            m1 = safe_int(r.get("month1_emplvl", ""))
            m2 = safe_int(r.get("month2_emplvl", ""))
            m3 = safe_int(r.get("month3_emplvl", ""))
            if m1 and m2 and m3:
                avg_emp = f"{(int(m1) + int(m2) + int(m3)) / 3.0:.2f}"
            else:
                avg_emp = ""
            wages = safe_int(r.get("total_qtrly_wages", ""))
            wkly = safe_int(r.get("avg_wkly_wage", ""))

        if want_state and len(af) == 5 and af.endswith("000") and af[:2] in FIPS_TO_STATE and agg in ("55", "56"):
            st_rows.append({
                "year": year, "qtr": qtr, "year_qtr": f"{year}Q{qtr}", "t_index": t_idx,
                "state_fips": af[:2], "state_code": FIPS_TO_STATE[af[:2]],
                "naics": naics, "disclosure_code": disc,
                "qtrly_estabs": estabs, "avg_qtrly_emplvl": avg_emp,
                "total_qtrly_wages": wages, "avg_wkly_wage": wkly,
            })
        elif want_county and af in border_fips and agg in ("71", "75", "76"):
            cty_rows.append({
                "year": year, "qtr": qtr, "year_qtr": f"{year}Q{qtr}", "t_index": t_idx,
                "county_fips": af, "state_code": FIPS_TO_STATE[af[:2]],
                "naics": naics, "disclosure_code": disc,
                "qtrly_estabs": estabs, "avg_qtrly_emplvl": avg_emp,
                "total_qtrly_wages": wages, "avg_wkly_wage": wkly,
            })
    return st_rows, cty_rows


def fetch_qcew_4digit_and_counties(border_fips: Set[str]) -> None:
    print("[2/6] Fetching BLS QCEW 4-digit state panels (2361/2362/2381/2382/2383) & border counties (2019 Q1 - 2026 Q2) ...")
    industries = ["2361", "2362", "2381", "2382", "2383", "238", "541", "10"]
    jobs = [(y, q, t, ind) for (y, q, t) in QUARTERS for ind in industries]
    all_st: List[dict] = []
    all_cty: List[dict] = []

    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(_fetch_one_qcew, y, q, t, ind, border_fips): (y, q, ind) for (y, q, t, ind) in jobs}
        done = 0
        for fut in as_completed(futs):
            sr, cr = fut.result()
            all_st.extend(sr)
            all_cty.extend(cr)
            done += 1
            if done % 60 == 0 or done == len(jobs):
                print(f"  QCEW progress: {done}/{len(jobs)} industry-quarter slices fetched")

    all_st.sort(key=lambda r: (r["naics"], r["state_code"], r["t_index"]))
    p_st = DATA_DIR / "qcew_state_4digit_2361_2362_2019_2026.csv"
    with p_st.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(all_st[0].keys()))
        w.writeheader()
        w.writerows(all_st)
    print(f"  Saved {p_st.name}: {len(all_st)} state-quarter-NAICS rows.")

    all_cty.sort(key=lambda r: (r["naics"], r["county_fips"], r["t_index"]))
    p_cty = DATA_DIR / "qcew_border_counties_2019_2026.csv"
    with p_cty.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(all_cty[0].keys()))
        w.writeheader()
        w.writerows(all_cty)
    print(f"  Saved {p_cty.name}: {len(all_cty)} border-county-quarter-NAICS rows.")


# ---------------------------------------------------------------------------
# 4. BLS QCEW Q1 Firm-Size Class Panel (2019 Q1 - 2026 Q1)
# ---------------------------------------------------------------------------
def _fetch_one_size(year: int, size_code: int) -> List[dict]:
    url = f"https://data.bls.gov/cew/data/api/{year}/1/size/{size_code}.csv"
    raw = fetch_bytes(url).decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(raw))
    out: List[dict] = []
    for r in reader:
        if r.get("own_code") != "5":
            continue
        af = (r.get("area_fips") or "").strip()
        ind = (r.get("industry_code") or "").strip()
        agg = (r.get("agglvl_code") or "").strip()
        if not (len(af) == 5 and af.endswith("000") and af[:2] in FIPS_TO_STATE):
            continue
        if not ((ind == "10" and agg == "61") or (ind in ("23", "54") and agg == "64")):
            continue
        disc = (r.get("disclosure_code") or "").strip()
        estabs = safe_int(r.get("qtrly_estabs", ""))
        m3 = "" if disc == "N" else safe_int(r.get("month3_emplvl", ""))
        wages = "" if disc == "N" else safe_int(r.get("total_qtrly_wages", ""))
        out.append({
            "year": year, "qtr": 1, "state_fips": af[:2], "state_code": FIPS_TO_STATE[af[:2]],
            "naics": ind, "size_code": size_code, "disclosure_code": disc,
            "qtrly_estabs": estabs, "month3_emplvl": m3, "total_qtrly_wages": wages,
        })
    return out


def fetch_qcew_size_class() -> None:
    print("[3/6] Fetching BLS QCEW Q1 firm-size classes (2019 Q1 - 2026 Q1, size 1..9) ...")
    jobs = [(y, sc) for y in range(2019, 2027) for sc in range(1, 10)]
    rows: List[dict] = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        for fut in as_completed([ex.submit(_fetch_one_size, y, sc) for y, sc in jobs]):
            rows.extend(fut.result())
    rows.sort(key=lambda r: (r["naics"], r["state_code"], r["year"], r["size_code"]))
    p = DATA_DIR / "qcew_size_class_q1_2019_2026.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  Saved {p.name}: {len(rows)} state-Q1-NAICS-size rows.")


# ---------------------------------------------------------------------------
# 5. BLS Business Employment Dynamics (BED) Quarterly Flows (2019 Q1 - 2026 Q1)
#    Fetched cleanly via official BLS Public API v1 (25 series/POST, zero key!)
# ---------------------------------------------------------------------------
def fetch_bls_bed_flows() -> None:
    print("[4/6] Fetching BLS BED quarterly establishment flows via BLS Public API v1 (Construction 100020, Prof. Services 200070, Total Private Births/Deaths) ...")
    series_raw = fetch_bytes("https://download.bls.gov/pub/time.series/bd/bd.series", timeout=60).decode("utf-8", errors="replace")
    target_meta: Dict[str, dict] = {}
    for ln in series_raw.splitlines()[1:]:
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) < 13:
            continue
        sid, seas, msa, st, cty, ind, unit, delem, sz, dcls, rl, per, own = parts[:13]
        if seas != "S" or msa != "00000" or cty != "000" or unit != "1" or sz != "00" or per != "Q" or own != "5":
            continue
        if st not in FIPS_TO_STATE:
            continue
        # Core establishment-count (dataelement=2) Openings(03)/Closings(06) Rates & Levels for Construction & Prof. Services,
        # plus Total Private (000000) Establishment Births(07) & Deaths(08) Rates (51*10 = 510 series -> 21 fast API calls!)
        if ind in ("100020", "200070") and delem == "2" and dcls in ("03", "06") and rl in ("R", "L"):
            target_meta[sid] = {
                "state_code": FIPS_TO_STATE[st], "industry_code": ind,
                "dataclass_code": dcls, "dataelement_code": delem, "ratelevel_code": rl,
            }
        elif ind == "000000" and delem == "2" and dcls in ("07", "08") and rl == "R":
            target_meta[sid] = {
                "state_code": FIPS_TO_STATE[st], "industry_code": ind,
                "dataclass_code": dcls, "dataelement_code": delem, "ratelevel_code": rl,
            }

    all_sids = sorted(target_meta.keys())
    print(f"  Requesting {len(all_sids)} verified BED series in {(len(all_sids)+24)//25} batches ...")
    rows: List[dict] = []
    api_url = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
    for b_idx in range(0, len(all_sids), 25):
        batch = all_sids[b_idx:b_idx + 25]
        payload = json.dumps({"seriesid": batch, "startyear": "2019", "endyear": "2026"}).encode("utf-8")
        req = urllib.request.Request(
            api_url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": HEADERS["User-Agent"]},
        )
        with urllib.request.urlopen(req, timeout=30, context=SSL_CTX) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        if res.get("status") != "REQUEST_SUCCEEDED":
            raise RuntimeError(f"BLS API v1 batch {b_idx} failed: {res.get('message')}")
        for s_obj in res.get("Results", {}).get("series", []):
            sid = s_obj["seriesID"]
            meta = target_meta[sid]
            for obs in s_obj.get("data", []):
                per = obs.get("period", "")
                if not per.startswith("Q0"):
                    continue
                yr = int(obs["year"])
                qtr = int(per[2])
                t_idx = (yr - 2019) * 4 + (qtr - 1)
                rows.append({
                    "year": yr, "qtr": qtr, "year_qtr": f"{yr}Q{qtr}", "t_index": t_idx,
                    "state_code": meta["state_code"], "industry_code": meta["industry_code"],
                    "dataclass_code": meta["dataclass_code"], "dataelement_code": meta["dataelement_code"],
                    "ratelevel_code": meta["ratelevel_code"], "value": safe_float(obs.get("value", "")),
                })
        time.sleep(0.25)

    rows.sort(key=lambda r: (r["industry_code"], r["dataclass_code"], r["dataelement_code"], r["ratelevel_code"], r["state_code"], r["t_index"]))
    p = DATA_DIR / "bls_bed_construction_flows_2019_2026.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  Saved {p.name}: {len(rows)} BLS BED quarterly flow observations.")


# ---------------------------------------------------------------------------
# 6. Census Nonemployer Statistics (NES 2019-2024) — Zero-Employee 1099 Margin!
# ---------------------------------------------------------------------------
def fetch_census_nes() -> None:
    print("[5/6] Fetching Census Nonemployer Statistics (NES 2019-2024) ...")
    keep_naics = {"00", "23", "236", "2361", "2362", "237", "238", "2381", "2382", "2383", "4411", "541"}
    rows: List[dict] = []
    for yr in range(2019, 2025):
        yy = str(yr)[2:]
        url = f"https://www2.census.gov/programs-surveys/nonemployer-statistics/datasets/{yr}/historical-datasets/nonemp{yy}st.zip"
        zbytes = fetch_bytes(url, timeout=60)
        with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
            txt_name = [n for n in zf.namelist() if n.lower().endswith(".txt") or n.lower().endswith(".csv")][0]
            with zf.open(txt_name) as fp:
                reader = csv.DictReader(io.TextIOWrapper(fp, encoding="latin-1"))
                # Normalize header case
                for r in reader:
                    ru = {k.strip().upper(): (v or "").strip() for k, v in r.items() if k}
                    st_fips = ru.get("ST", "").zfill(2)
                    if st_fips not in FIPS_TO_STATE:
                        continue
                    naics = ru.get("NAICS", "").replace("/", "").replace("-", "").strip()
                    if naics == "":
                        naics = "00"
                    if naics not in keep_naics:
                        continue
                    lfo = ru.get("LFO", "-")
                    if lfo not in ("-", "S", "I", "P", "Z", "C"):
                        continue
                    estab_f = ru.get("ESTAB_F", "")
                    rcpt_f = ru.get("RCPTOT_F", "")
                    estab = "" if estab_f in ("D", "S") else safe_int(ru.get("ESTAB", ""))
                    rcpt = "" if rcpt_f in ("D", "S") else safe_int(ru.get("RCPTOT", ""))
                    rows.append({
                        "year": yr, "state_fips": st_fips, "state_code": FIPS_TO_STATE[st_fips],
                        "naics": naics, "lfo": lfo,
                        "estab_flag": estab_f, "nonemp_estabs": estab,
                        "rcptot_flag": rcpt_f, "nonemp_receipts_1000usd": rcpt,
                    })
        print(f"  NES {yr}: cumulative {len(rows)} rows")
    rows.sort(key=lambda r: (r["naics"], r["lfo"], r["state_code"], r["year"]))
    p = DATA_DIR / "census_nes_nonemployers_2019_2024.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  Saved {p.name}: {len(rows)} Census NES rows (2019-2024).")


# ---------------------------------------------------------------------------
# 7. Census County Business Patterns (CBP 2019-2023) — 4-Digit Size & Payroll
# ---------------------------------------------------------------------------
def fetch_census_cbp() -> None:
    print("[6/6] Fetching Census County Business Patterns (CBP 2019-2023) ...")
    keep_naics = {"------", "23----", "2361//", "2362//", "238///", "2381//", "2382//", "2383//", "4411//", "541///"}
    rows: List[dict] = []
    for yr in range(2019, 2024):
        yy = str(yr)[2:]
        url = f"https://www2.census.gov/programs-surveys/cbp/datasets/{yr}/cbp{yy}st.zip"
        zbytes = fetch_bytes(url, timeout=90)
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
                    if raw_n not in keep_naics:
                        continue
                    lfo = rl.get("lfo", "-")
                    if lfo not in ("-", "C", "Z", "P", "S", "I"):
                        continue
                    clean_n = "00" if raw_n == "------" else raw_n.replace("/", "").replace("-", "")
                    est = safe_int(rl.get("est", ""))
                    emp = "" if rl.get("emp_nf", "") in ("D", "S") else safe_int(rl.get("emp", ""))
                    ap = "" if rl.get("ap_nf", "") in ("D", "S") else safe_int(rl.get("ap", ""))
                    n_lt5 = safe_int(rl.get("n<5", ""))
                    n_5_9 = safe_int(rl.get("n5_9", ""))
                    n_10_19 = safe_int(rl.get("n10_19", ""))
                    n_20_49 = safe_int(rl.get("n20_49", ""))
                    n_50_99 = safe_int(rl.get("n50_99", ""))
                    n_100_249 = safe_int(rl.get("n100_249", ""))
                    n_250_499 = safe_int(rl.get("n250_499", ""))
                    n_500_999 = safe_int(rl.get("n500_999", ""))
                    n_1000 = safe_int(rl.get("n1000", ""))
                    # Aggregate 20+ safely when constituent buckets present
                    big_vals = [int(x) for x in [n_20_49, n_50_99, n_100_249, n_250_499, n_500_999, n_1000] if x]
                    n_20plus = str(sum(big_vals)) if big_vals else ""
                    rows.append({
                        "year": yr, "state_fips": st_fips, "state_code": FIPS_TO_STATE[st_fips],
                        "naics": clean_n, "lfo": lfo,
                        "estabs_total": est, "emp_total": emp, "annual_payroll_1000usd": ap,
                        "estabs_lt5": n_lt5, "estabs_5_9": n_5_9, "estabs_10_19": n_10_19,
                        "estabs_20plus": n_20plus,
                    })
        print(f"  CBP {yr}: cumulative {len(rows)} rows")
    rows.sort(key=lambda r: (r["naics"], r["lfo"], r["state_code"], r["year"]))
    p = DATA_DIR / "census_cbp_size_and_payroll_2019_2023.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  Saved {p.name}: {len(rows)} Census CBP rows (2019-2023).")


def main() -> None:
    if not (DATA_DIR / "census_border_county_pairs.csv").exists():
        _, border_fips = build_border_county_pairs()
    else:
        border_fips = set()
        with (DATA_DIR / "census_border_county_pairs.csv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                border_fips.add(r["county_a_fips"])
                border_fips.add(r["county_b_fips"])
        print(f"[1/6] Reusing cached census_border_county_pairs.csv ({len(border_fips)} border counties).")
    if not ((DATA_DIR / "qcew_state_4digit_2361_2362_2019_2026.csv").exists() and (DATA_DIR / "qcew_border_counties_2019_2026.csv").exists()):
        fetch_qcew_4digit_and_counties(border_fips)
    else:
        print("[2/6] Reusing cached QCEW 4-digit & border-county panels.")
    if not (DATA_DIR / "qcew_size_class_q1_2019_2026.csv").exists():
        fetch_qcew_size_class()
    else:
        print("[3/6] Reusing cached QCEW Q1 size-class panel.")
    fetch_bls_bed_flows()
    fetch_census_nes()
    fetch_census_cbp()
    print("\nALL 7 OFFICIAL P1 FEDERAL MICRO-PANELS FETCHED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
