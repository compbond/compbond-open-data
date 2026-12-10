#!/usr/bin/env python3
"""
WA L&I Administrative Bond-Rider vs. Cancel-and-Rewrite Fetcher (bzff-4fmt)
===========================================================================
Streams the official Washington State L&I Contractor Bond registry (`bzff-4fmt`)
from data.wa.gov, inspects `bondaccountid` across every same-NAIC-group incumbent
upgrade ($12,000 -> $30,000 General or $6,000 -> $15,000 Specialty, 2024-04-01
through 2026-06-30), and outputs a SHA-256 verified carrier-level mechanism file:
  data/wa_li_bond_rider_vs_rewrite_2024_2026.csv

Directly tests whether staying incumbents at each carrier retain the IDENTICAL
normalized `bondaccountid` (seamless administrative Bond Rider) versus receive a
NEW `bondaccountid` (Cancel-and-Rewrite requiring fresh policy execution).
Zero third-party dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import re
import tempfile
import time
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fetch_paper4_r6_supplements import map_naic_group

PAPER_DIR = Path(__file__).resolve().parent
DATA_DIR = PAPER_DIR / "data"
BOND_URL = "https://data.wa.gov/api/views/bzff-4fmt/rows.csv?accessType=DOWNLOAD"
OUT_CSV = DATA_DIR / "wa_li_bond_rider_vs_rewrite_2024_2026.csv"


def parse_date(s: str) -> Optional[dt.date]:
    if not s:
        return None
    s = s.strip()
    if not s or s.lower().startswith("until"):
        return None
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        try:
            return dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
        except ValueError:
            return None
    parts = s.split()[0].split("/")
    if len(parts) == 3:
        try:
            m, d, y = int(parts[0]), int(parts[1]), int(parts[2])
            if 1950 <= y <= 2040:
                return dt.date(y, m, d)
        except ValueError:
            return None
    return None


def norm_bond_id(raw: str) -> str:
    """Normalize bondaccountid by stripping whitespace/punctuation and leading zeros."""
    s = re.sub(r"[^A-Z0-9]", "", (raw or "").upper())
    return s.lstrip("0") or s


def main() -> None:
    t0 = time.time()
    print("Streaming WA L&I bzff-4fmt for BondNumber Rider-vs-Rewrite audit ...")
    with tempfile.TemporaryDirectory() as td:
        tmp_csv = Path(td) / "bzff.csv"
        req = urllib.request.Request(BOND_URL, headers={"User-Agent": "CompBondResearch/11.0"})
        with urllib.request.urlopen(req, timeout=240) as resp, tmp_csv.open("wb") as out:
            total = 0
            while True:
                chunk = resp.read(1 << 18)
                if not chunk:
                    break
                out.write(chunk)
                total += len(chunk)
        print(f"  Downloaded bzff-4fmt ({total/1e6:.2f} MB) in {time.time()-t0:.1f}s")

        by_lic: Dict[str, List[dict]] = defaultdict(list)
        n_rows = 0
        with tmp_csv.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            for raw in csv.DictReader(f):
                r = {k.strip().lower().replace(" ", ""): (v.strip() if v else "") for k, v in raw.items() if k}
                if r.get("contractorlicensetypecode", "").upper() != "CC":
                    continue
                lic = r.get("contractorlicensenumber", "").upper()
                if not lic:
                    continue
                eff = parse_date(r.get("bondeffectivedate", ""))
                rec = parse_date(r.get("receivedbyl_i", ""))
                amt_s = (r.get("bondamt") or "0").replace("$", "").replace(",", "")
                try:
                    amt = int(round(float(amt_s)))
                except ValueError:
                    amt = 0
                firm = r.get("bondfirmname") or "UNKNOWN"
                naic_c, naic_nm = map_naic_group(firm)
                bid_raw = r.get("bondaccountid", "")
                bid_norm = norm_bond_id(bid_raw)
                by_lic[lic].append({
                    "eff": eff,
                    "rec": rec,
                    "amt": amt,
                    "firm": firm,
                    "naic": naic_c,
                    "naic_name": naic_nm,
                    "bid_raw": bid_raw,
                    "bid_norm": bid_norm,
                })
                n_rows += 1

    print(f"  Parsed {n_rows:,} CC bond rows across {len(by_lic):,} distinct contractors.")

    # Identify every incumbent CC upgrade ($12k -> $30k General OR $6k -> $15k Specialty)
    # where the upgraded bond took effect between 2024-04-01 and 2026-06-30, and compare
    # the immediately preceding old-limit bond's NAIC group and normalized bondaccountid!
    # Also compute both: (i) full upgrade window (2024-04..2026-06) and (ii) Jul-Oct 2024 (2024-07-01..2024-10-29).
    stats: Dict[Tuple[str, str, str], Dict[str, float]] = defaultdict(lambda: defaultdict(float))
    naic_names: Dict[str, str] = {}

    for lic, blist in by_lic.items():
        blist.sort(key=lambda b: (b["eff"] or dt.date(1900, 1, 1), b["amt"]))
        # Find earliest upgraded bond ($15k or $30k) in 2024-04-01..2026-06-30
        upg = None
        for b in blist:
            if b["eff"] and dt.date(2024, 4, 1) <= b["eff"] <= dt.date(2026, 6, 30) and b["amt"] in (15000, 30000):
                upg = b
                break
        if upg is None:
            continue
        old_target = 12000 if upg["amt"] == 30000 else 6000
        tier = "CC_GEN" if upg["amt"] == 30000 else "CC_SPEC"
        # Find latest pre-upgrade bond at old statutory limit with eff < upg["eff"]
        prev = None
        for b in blist:
            if b["eff"] and b["eff"] < upg["eff"] and b["amt"] == old_target:
                prev = b
        if prev is None or not prev["bid_norm"] or not upg["bid_norm"]:
            continue

        naic_names[prev["naic"]] = prev["naic_name"]
        same_naic = (prev["naic"] == upg["naic"])
        same_bid = (prev["bid_norm"] == upg["bid_norm"])
        # Also check exact prefix/substring match (some carriers append "-R" or suffix to same base policy)
        prefix_same = (
            same_bid
            or (len(prev["bid_norm"]) >= 6 and (prev["bid_norm"] in upg["bid_norm"] or upg["bid_norm"] in prev["bid_norm"]))
        )
        lead_days = (upg["eff"] - upg["rec"]).days if (upg["rec"] and upg["eff"]) else None

        windows = ["ALL_24Q2_26Q2"]
        if dt.date(2024, 7, 1) <= upg["eff"] <= dt.date(2024, 10, 29):
            windows.append("JUL_OCT_2024")

        for wlbl in windows:
            for tlbl in (tier, "ALL_CC"):
                d = stats[(wlbl, tlbl, prev["naic"])]
                d["n_total_upgrades"] += 1
                if same_naic:
                    d["n_stayed_same_naic"] += 1
                    if same_bid:
                        d["n_stayed_exact_same_bond_id"] += 1
                    if prefix_same:
                        d["n_stayed_rider_or_suffix_id"] += 1
                    if lead_days is not None and -120 <= lead_days <= 180:
                        d["sum_lead_days_stayed"] += lead_days
                        d["n_lead_days_stayed"] += 1
                else:
                    d["n_switched_naic"] += 1

    out_rows = []
    for (wlbl, tlbl, naic_c), d in sorted(stats.items()):
        n_tot = int(d["n_total_upgrades"])
        if n_tot < 20:
            continue
        n_stay = int(d["n_stayed_same_naic"])
        n_sw = int(d["n_switched_naic"])
        n_same_id = int(d["n_stayed_exact_same_bond_id"])
        n_rider_id = int(d["n_stayed_rider_or_suffix_id"])
        rider_exact_pct = 100.0 * n_same_id / max(1, n_stay)
        rider_ext_pct = 100.0 * n_rider_id / max(1, n_stay)
        rewrite_pct = 100.0 - rider_exact_pct
        switch_pct = 100.0 * n_sw / max(1, n_tot)
        mean_lead = d["sum_lead_days_stayed"] / max(1.0, d["n_lead_days_stayed"]) if d["n_lead_days_stayed"] > 0 else 0.0
        out_rows.append({
            "window": wlbl,
            "tier": tlbl,
            "pre_naic_code": naic_c,
            "pre_naic_group": naic_names.get(naic_c, naic_c),
            "n_total_upgrades": n_tot,
            "n_stayed_same_naic": n_stay,
            "n_switched_naic": n_sw,
            "switch_rate_pct": round(switch_pct, 2),
            "n_stayed_exact_same_bond_id": n_same_id,
            "n_stayed_rider_or_suffix_id": n_rider_id,
            "rider_exact_same_id_pct": round(rider_exact_pct, 2),
            "rider_ext_same_base_pct": round(rider_ext_pct, 2),
            "cancel_and_rewrite_new_id_pct": round(rewrite_pct, 2),
            "mean_filing_lead_days_stayed": round(mean_lead, 1),
        })

    fieldnames = list(out_rows[0].keys())
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(out_rows)

    digest = hashlib.sha256(OUT_CSV.read_bytes()).hexdigest()
    print(f"\nWrote {OUT_CSV.name} ({len(out_rows)} rows, SHA-256={digest[:16]}...)")

    # Print summary for ALL_24Q2_26Q2 / ALL_CC across major carriers
    print("\n=== WA L&I BondNumber RIDER vs. CANCEL-AND-REWRITE BY CARRIER (ALL_24Q2_26Q2, ALL_CC) ===")
    sub_all = [r for r in out_rows if r["window"] == "ALL_24Q2_26Q2" and r["tier"] == "ALL_CC" and r["n_total_upgrades"] >= 100]
    sub_all.sort(key=lambda r: -r["cancel_and_rewrite_new_id_pct"])
    print(f"{'NAIC':10s} {'Carrier':32s} {'N_upg':>6s} {'Stay':>6s} {'Sw%':>6s} {'SameID%':>8s} {'ExtID%':>7s} {'NewID%':>7s} {'LeadD':>6s}")
    for r in sub_all:
        print(
            f"{r['pre_naic_code']:10s} {r['pre_naic_group'][:32]:32s} {r['n_total_upgrades']:6d} "
            f"{r['n_stayed_same_naic']:6d} {r['switch_rate_pct']:6.2f} {r['rider_exact_same_id_pct']:8.2f} "
            f"{r['rider_ext_same_base_pct']:7.2f} {r['cancel_and_rewrite_new_id_pct']:7.2f} {r['mean_filing_lead_days_stayed']:6.1f}"
        )


if __name__ == "__main__":
    main()
