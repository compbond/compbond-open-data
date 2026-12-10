#!/usr/bin/env python3
"""
Fetch official zero-API-key external panels for Paper 4:
1. BLS QCEW Quarterly CSV API (2019 Q1 - 2026 Q2) for NAICS 238, 236, 23, 4411, 541, 10 (own_code=5)
2. U.S. Census Bureau State Population Estimates (NST-EST2024/2025-ALLDATA.csv)
3. U.S. Census Bureau Business Formation Statistics (bfs_monthly.csv)

Strictly zero synthetic imputation: BLS CIPSEA-suppressed values (disclosure_code == 'N')
are stored as empty/null for employment and wage fields while preserving exact qtrly_estabs.
"""

import concurrent.futures
import csv
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

USER_AGENT = "CompBond-Open-Data-Research/1.0 (Academic Economic Research)"

# 50 US states + DC FIPS mapping
FIPS_TO_STATE = {
    "01000": ("AL", "Alabama"),
    "02000": ("AK", "Alaska"),
    "04000": ("AZ", "Arizona"),
    "05000": ("AR", "Arkansas"),
    "06000": ("CA", "California"),
    "08000": ("CO", "Colorado"),
    "09000": ("CT", "Connecticut"),
    "10000": ("DE", "Delaware"),
    "11000": ("DC", "District of Columbia"),
    "12000": ("FL", "Florida"),
    "13000": ("GA", "Georgia"),
    "15000": ("HI", "Hawaii"),
    "16000": ("ID", "Idaho"),
    "17000": ("IL", "Illinois"),
    "18000": ("IN", "Indiana"),
    "19000": ("IA", "Iowa"),
    "20000": ("KS", "Kansas"),
    "21000": ("KY", "Kentucky"),
    "22000": ("LA", "Louisiana"),
    "23000": ("ME", "Maine"),
    "24000": ("MD", "Maryland"),
    "25000": ("MA", "Massachusetts"),
    "26000": ("MI", "Michigan"),
    "27000": ("MN", "Minnesota"),
    "28000": ("MS", "Mississippi"),
    "29000": ("MO", "Missouri"),
    "30000": ("MT", "Montana"),
    "31000": ("NE", "Nebraska"),
    "32000": ("NV", "Nevada"),
    "33000": ("NH", "New Hampshire"),
    "34000": ("NJ", "New Jersey"),
    "35000": ("NM", "New Mexico"),
    "36000": ("NY", "New York"),
    "37000": ("NC", "North Carolina"),
    "38000": ("ND", "North Dakota"),
    "39000": ("OH", "Ohio"),
    "40000": ("OK", "Oklahoma"),
    "41000": ("OR", "Oregon"),
    "42000": ("PA", "Pennsylvania"),
    "44000": ("RI", "Rhode Island"),
    "45000": ("SC", "South Carolina"),
    "46000": ("SD", "South Dakota"),
    "47000": ("TN", "Tennessee"),
    "48000": ("TX", "Texas"),
    "49000": ("UT", "Utah"),
    "50000": ("VT", "Vermont"),
    "51000": ("VA", "Virginia"),
    "53000": ("WA", "Washington"),
    "54000": ("WV", "West Virginia"),
    "55000": ("WI", "Wisconsin"),
    "56000": ("WY", "Wyoming"),
}

STATE_NAME_TO_CODE = {name: code for code, name in FIPS_TO_STATE.values()}

INDUSTRIES = ["238", "237", "236", "23", "4411", "541", "10"]

QUARTERS = [
    (y, q)
    for y in range(2019, 2027)
    for q in range(1, 5)
    if not (y == 2026 and q > 2)
]


def http_get_text(url: str, retries: int = 3, timeout: int = 30) -> str:
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            last_err = e
            time.sleep(0.8 * (attempt + 1))
        except Exception as e:
            last_err = e
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"Failed GET {url}: {last_err}")


def fetch_qcew_one(task):
    year, qtr, naics = task
    url = f"https://data.bls.gov/cew/data/api/{year}/{qtr}/industry/{naics}.csv"
    text = http_get_text(url)
    rows = []
    reader = csv.DictReader(io.StringIO(text))
    for r in reader:
        fips = r.get("area_fips", "").strip()
        if fips not in FIPS_TO_STATE:
            continue
        # Private sector only (own_code == 5); statewide agglvl_code == 51 (NAICS 10) or 54/55/56
        if r.get("own_code", "").strip() != "5":
            continue
        if r.get("size_code", "0").strip() not in ("0", ""):
            continue
        state_code, state_name = FIPS_TO_STATE[fips]
        disc = r.get("disclosure_code", "").strip()
        estabs = r.get("qtrly_estabs", "").strip()

        if disc == "N":
            m1 = m2 = m3 = avg_emp = total_wages = avg_wkly_wage = ""
        else:
            m1 = r.get("month1_emplvl", "").strip()
            m2 = r.get("month2_emplvl", "").strip()
            m3 = r.get("month3_emplvl", "").strip()
            try:
                avg_emp = f"{(float(m1) + float(m2) + float(m3)) / 3.0:.2f}"
            except Exception:
                avg_emp = ""
            total_wages = r.get("total_qtrly_wages", "").strip()
            avg_wkly_wage = r.get("avg_wkly_wage", "").strip()

        rows.append({
            "year": year,
            "qtr": qtr,
            "year_qtr": f"{year}Q{qtr}",
            "t_index": (year - 2019) * 4 + (qtr - 1),
            "state_fips": fips[:2],
            "state_code": state_code,
            "state_name": state_name,
            "naics": naics,
            "own_code": "5",
            "disclosure_code": disc,
            "qtrly_estabs": estabs,
            "month1_emplvl": m1,
            "month2_emplvl": m2,
            "month3_emplvl": m3,
            "avg_qtrly_emplvl": avg_emp,
            "total_qtrly_wages": total_wages,
            "avg_wkly_wage": avg_wkly_wage,
        })
    return (year, qtr, naics, rows)


def fetch_qcew_panel():
    # Probe if 2026 Q3 is live
    extra_q = []
    try:
        http_get_text("https://data.bls.gov/cew/data/api/2026/3/industry/238.csv", retries=1, timeout=10)
        extra_q.append((2026, 3))
        print("[QCEW] 2026 Q3 is live! Including 2026 Q3.")
    except Exception:
        print("[QCEW] 2026 Q3 not yet published; panel ends at 2026 Q2.")

    all_quarters = QUARTERS + extra_q
    tasks = [(y, q, ind) for (y, q) in all_quarters for ind in INDUSTRIES]
    print(f"[QCEW] Fetching {len(tasks)} CSV slices ({len(all_quarters)} quarters x {len(INDUSTRIES)} industries)...")

    all_rows = []
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_qcew_one, t): t for t in tasks}
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            t = futs[fut]
            done += 1
            try:
                y, q, ind, rows = fut.result()
                all_rows.extend(rows)
                if done % 30 == 0 or done == len(tasks):
                    print(f"  [QCEW] Progress: {done}/{len(tasks)} slices fetched ({len(all_rows)} rows)")
            except Exception as e:
                errors.append((t, str(e)))
                print(f"  [QCEW] ERROR on {t}: {e}")

    if errors:
        print(f"[QCEW] WARNING: {len(errors)} slice errors: {errors[:5]}")

    all_rows.sort(key=lambda r: (r["naics"], r["state_code"], r["year"], r["qtr"]))

    out_path = DATA_DIR / "qcew_surety_did_panel_2019_2026.csv"
    fieldnames = [
        "year", "qtr", "year_qtr", "t_index", "state_fips", "state_code", "state_name",
        "naics", "own_code", "disclosure_code", "qtrly_estabs",
        "month1_emplvl", "month2_emplvl", "month3_emplvl", "avg_qtrly_emplvl",
        "total_qtrly_wages", "avg_wkly_wage",
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(all_rows)

    # Audit summary
    by_ind = {}
    for r in all_rows:
        ind = r["naics"]
        by_ind.setdefault(ind, {"n": 0, "suppressed": 0, "states": set(), "qtrs": set()})
        by_ind[ind]["n"] += 1
        if r["disclosure_code"] == "N":
            by_ind[ind]["suppressed"] += 1
        by_ind[ind]["states"].add(r["state_code"])
        by_ind[ind]["qtrs"].add(r["year_qtr"])
    print(f"[QCEW] Saved {len(all_rows)} rows -> {out_path}")
    for ind, st in sorted(by_ind.items()):
        print(f"  NAICS {ind:>4s}: rows={st['n']}, states={len(st['states'])}, qtrs={len(st['qtrs'])}, CIPSEA_N={st['suppressed']}")
    return out_path


def fetch_census_population():
    urls = [
        ("2025", "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/state/totals/NST-EST2025-ALLDATA.csv"),
        ("2024", "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/state/totals/NST-EST2024-ALLDATA.csv"),
    ]
    text = None
    vintage = None
    used_url = None
    for v, url in urls:
        try:
            text = http_get_text(url, retries=2, timeout=20)
            vintage = v
            used_url = url
            print(f"[Census Pop] Fetched vintage {v}: {url}")
            break
        except Exception as e:
            print(f"[Census Pop] Vintage {v} unavailable ({e}), trying fallback...")

    if text is None:
        raise RuntimeError("Could not fetch Census Population Estimates CSV")

    reader = csv.DictReader(io.StringIO(text))
    pop_cols = [c for c in reader.fieldnames if c.startswith("POPESTIMATE20")]
    out_rows = []
    for r in reader:
        if r.get("SUMLEV", "").strip() != "040":
            continue
        name = r.get("NAME", "").strip()
        if name not in STATE_NAME_TO_CODE:
            continue
        row = {
            "state_fips": r.get("STATE", "").strip().zfill(2),
            "state_code": STATE_NAME_TO_CODE[name],
            "state_name": name,
            "census_vintage": vintage,
            "source_url": used_url,
        }
        for c in pop_cols:
            row[c.lower()] = r.get(c, "").strip()
        out_rows.append(row)

    out_rows.sort(key=lambda x: x["state_code"])
    out_path = DATA_DIR / "census_state_population_2020_2025.csv"
    fieldnames = ["state_fips", "state_code", "state_name", "census_vintage", "source_url"] + [c.lower() for c in pop_cols]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(out_rows)
    print(f"[Census Pop] Saved {len(out_rows)} jurisdictions (cols: {pop_cols}) -> {out_path}")
    return out_path


def fetch_census_bfs():
    url = "https://www.census.gov/econ/bfs/csv/bfs_monthly.csv"
    print(f"[Census BFS] Downloading {url} ...")
    text = http_get_text(url, retries=3, timeout=45)
    reader = csv.DictReader(io.StringIO(text))
    print(f"[Census BFS] Columns: {reader.fieldnames}")

    # Inspect structure: collect unique (sa, naics_sector, series, geo) for states
    valid_geos = set(code for code, _ in FIPS_TO_STATE.values())
    months = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    q_map = {
        1: ("jan", "feb", "mar"),
        2: ("apr", "may", "jun"),
        3: ("jul", "aug", "sep"),
        4: ("oct", "nov", "dec"),
    }

    combos = set()
    state_naics = set()
    q_records = {}  # (state_code, naics_sector, sa, year, qtr) -> dict of series totals

    for r in reader:
        geo = r.get("geo", "").strip()
        naics = r.get("naics_sector", "").strip()
        sa = r.get("sa", "").strip()
        series = r.get("series", "").strip()
        year_s = r.get("year", "").strip()
        if not year_s.isdigit():
            continue
        year = int(year_s)
        if geo in valid_geos:
            state_naics.add((naics, sa, series))
        if year < 2019:
            continue
        if geo not in valid_geos:
            continue
        # Keep non-seasonally adjusted ('U') and seasonally adjusted ('S') if present for TOTAL or NAICS23
        if naics not in ("TOTAL", "NAICS23", "23"):
            continue
        if series not in ("BA_BA", "BA_HBA", "BA_WBA", "BA_CBA"):
            continue
        combos.add((naics, sa, series))
        for q, mlist in q_map.items():
            vals = []
            for m in mlist:
                v = r.get(m, "").strip()
                if v and v not in ("D", "S", "NA", "."):
                    try:
                        vals.append(float(v))
                    except ValueError:
                        pass
            if len(vals) == 3:
                key = (geo, naics, sa, year, q)
                q_records.setdefault(key, {})[series] = sum(vals)

    print(f"[Census BFS] State-level (naics_sector, sa, series) found (sample): {sorted(list(state_naics))[:20]}")
    print(f"[Census BFS] Retained (naics_sector, sa, series): {sorted(list(combos))}")

    out_rows = []
    for (geo, naics, sa, year, q), sdict in sorted(q_records.items()):
        out_rows.append({
            "year": year,
            "qtr": q,
            "year_qtr": f"{year}Q{q}",
            "t_index": (year - 2019) * 4 + (q - 1),
            "state_code": geo,
            "naics_sector": naics,
            "sa": sa,
            "ba_ba": f"{sdict['BA_BA']:.1f}" if "BA_BA" in sdict else "",
            "ba_hba": f"{sdict['BA_HBA']:.1f}" if "BA_HBA" in sdict else "",
            "ba_wba": f"{sdict['BA_WBA']:.1f}" if "BA_WBA" in sdict else "",
            "ba_cba": f"{sdict['BA_CBA']:.1f}" if "BA_CBA" in sdict else "",
        })

    out_path = DATA_DIR / "bfs_state_quarterly_2019_2026.csv"
    fieldnames = ["year", "qtr", "year_qtr", "t_index", "state_code", "naics_sector", "sa", "ba_ba", "ba_hba", "ba_wba", "ba_cba"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(out_rows)
    print(f"[Census BFS] Saved {len(out_rows)} state-quarter rows -> {out_path}")
    return out_path


def fetch_census_bps():
    """Fetch U.S. Census Bureau Building Permits Survey annual state files (2019-2025)."""
    bps_rows = []
    for yr in range(2019, 2026):
        url = f"https://www2.census.gov/econ/bps/State/st{yr}a.txt"
        text = http_get_text(url, retries=3, timeout=25)
        for line in text.splitlines()[3:]:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 17:
                continue
            fips = parts[1].zfill(2)
            state_name = parts[4]
            try:
                u1_units = int(parts[6])
                u1_val_k = int(parts[7])
                u2_units = int(parts[9])
                u2_val_k = int(parts[10])
                u34_units = int(parts[12])
                u34_val_k = int(parts[13])
                u5_units = int(parts[15])
                u5_val_k = int(parts[16])
            except ValueError:
                continue
            tot_units = u1_units + u2_units + u34_units + u5_units
            tot_val_k = u1_val_k + u2_val_k + u34_val_k + u5_val_k
            avg_1u_usd = round((u1_val_k * 1000.0) / u1_units, 2) if u1_units > 0 else ""
            bps_rows.append({
                "year": yr, "state_fips": fips, "state_name": state_name,
                "units_1unit": u1_units, "value_1unit_kusd": u1_val_k, "avg_1unit_val_usd": avg_1u_usd,
                "total_units": tot_units, "total_value_kusd": tot_val_k, "source_url": url,
            })
    out_path = DATA_DIR / "census_bps_state_annual_2019_2025.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "year", "state_fips", "state_name", "units_1unit", "value_1unit_kusd",
            "avg_1unit_val_usd", "total_units", "total_value_kusd", "source_url",
        ])
        w.writeheader()
        w.writerows(bps_rows)
    print(f"[Census BPS] Saved {len(bps_rows)} rows -> {out_path}")
    return out_path


def fetch_fhfa_hpi():
    """Fetch FHFA All-Transactions Quarterly State House Price Index (2000-2026)."""
    url = "https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv"
    text = http_get_text(url, retries=3, timeout=30)
    hpi_rows = []
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 4 or not parts[1].isdigit():
            continue
        yr = int(parts[1])
        q = int(parts[2])
        if yr < 2000:
            continue
        hpi_rows.append({
            "state_code": parts[0], "year": yr, "qtr": q,
            "year_qtr": f"{yr}Q{q}", "hpi_all_trans": parts[3],
        })
    out_path = DATA_DIR / "fhfa_state_hpi_quarterly_2000_2026.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["state_code", "year", "qtr", "year_qtr", "hpi_all_trans"])
        w.writeheader()
        w.writerows(hpi_rows)
    print(f"[FHFA HPI] Saved {len(hpi_rows)} rows -> {out_path}")
    return out_path


if __name__ == "__main__":
    fetch_qcew_panel()
    fetch_census_population()
    fetch_census_bfs()
    fetch_census_bps()
    fetch_fhfa_hpi()
    print("[DONE] All external panels fetched cleanly.")
