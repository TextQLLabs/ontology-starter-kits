#!/usr/bin/env python3
"""
load_terminology.py — build the full, current classification crosswalks this ontology uses.
Public systems only (NAICS public domain; MCC published by networks/IRS). Emits warehouse-ready
CSVs in --out (default ./_build). The committed seeds in this folder are small starters; run this
to produce the full files for production, then commit them (they're public).

Usage:
  pip install requests pandas openpyxl
  python load_terminology.py --download

Outputs:
  naics_codes.csv   terminology.naics_codes   (full 2-6 digit, current NAICS)
  mcc_codes.csv     terminology.mcc_codes     (see MCC note — drop in the network list)
"""
from __future__ import annotations
import argparse, io, os, sys

UA = {"User-Agent": "Mozilla/5.0"}

# Current NAICS index file (2-6 digit code + title). Census revises every 5 years (2022 current).
NAICS_XLSX = "https://www.census.gov/naics/2022NAICS/2-6%20digit_2022_Codes.xlsx"

# Public ISO-18245 MCC list (community-maintained from public sources: Visa/IRS/USDA).
MCC_PUBLIC_CSV = "https://raw.githubusercontent.com/greggles/mcc-codes/main/mcc_codes.csv"

# Coarse MCC -> analytic category (mirrors dimensions/merchant.tql; refine to your taxonomy).
_MCC_RANGES = [
    (3000, 3299, "Travel"), (3300, 3499, "Travel"), (3500, 3999, "Lodging"),
    (4111, 4131, "Travel"), (4411, 4511, "Travel"), (4812, 4899, "Bills"), (4900, 4900, "Bills"),
    (5300, 5399, "Wholesale"), (5400, 5499, "Groceries"), (5500, 5599, "Fuel"),
    (5600, 5699, "Apparel"), (5700, 5799, "Retail"), (5800, 5899, "Dining"), (5900, 5999, "Retail"),
    (6010, 6051, "Cash Advance"), (6300, 6399, "Bills"), (7000, 7299, "Services"),
    (7300, 7399, "Services"), (7800, 7999, "Recreation"), (8000, 8099, "Health"),
    (8200, 8299, "Education"), (9200, 9999, "Government"),
]
def _mcc_category(mcc: int) -> str:
    for lo, hi, cat in _MCC_RANGES:
        if lo <= mcc <= hi:
            return cat
    return "Other"


def build_naics(out: str):
    import pandas as pd, requests
    print(f"  GET {NAICS_XLSX}", file=sys.stderr)
    raw = pd.read_excel(io.BytesIO(requests.get(NAICS_XLSX, headers=UA, timeout=120).content), dtype=str)
    # Census sheet has a code column and a title column (names vary slightly by release).
    code_col = next(c for c in raw.columns if "code" in c.lower())
    title_col = next(c for c in raw.columns if "title" in c.lower())
    df = pd.DataFrame({
        "naics": raw[code_col].astype(str).str.strip(),
        "industry_name": raw[title_col].astype(str).str.strip(),
    }).dropna()
    df = df[df["naics"].str.match(r"^\d{2,6}$")]
    # sector_name = the 2-digit row's title, mapped onto every code by its 2-digit prefix
    sectors = df[df["naics"].str.len() == 2].set_index("naics")["industry_name"].to_dict()
    df["sector_name"] = df["naics"].str[:2].map(sectors).fillna(df["industry_name"])
    df["source_version"] = "naics_2022"
    _write(df[["naics", "sector_name", "industry_name", "source_version"]], out, "naics_codes.csv")


def build_mcc(out: str):
    # Full ISO-18245 MCC list from a public, community-maintained source (compiled from Visa/IRS/USDA
    # public data). Categories are a coarse range-based rollup — refine to your reporting taxonomy.
    # (For the authoritative list, your card network's merchant-data manual is the source of record.)
    import pandas as pd, requests
    print(f"  GET {MCC_PUBLIC_CSV}", file=sys.stderr)
    raw = pd.read_csv(io.BytesIO(requests.get(MCC_PUBLIC_CSV, headers=UA, timeout=60).content), dtype=str)
    desc_col = "combined_description" if "combined_description" in raw.columns else \
               ("edited_description" if "edited_description" in raw.columns else raw.columns[1])
    df = pd.DataFrame({
        "mcc": raw["mcc"].astype(str).str.strip().str.zfill(4),
        "description": raw[desc_col].astype(str).str.strip().str.title(),
    }).dropna()
    df = df[df["mcc"].str.match(r"^\d{4}$")]
    df["category"] = df["mcc"].astype(int).map(_mcc_category)
    df["source_version"] = "mcc_iso18245_public"
    _write(df[["mcc", "description", "category", "source_version"]], out, "mcc_codes.csv")


def _write(df, out: str, name: str):
    os.makedirs(out, exist_ok=True)
    df.to_csv(os.path.join(out, name), index=False)
    print(f"  wrote {os.path.join(out, name)}  ({len(df):,} rows)", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="./_build")
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--only", nargs="*", choices=["naics", "mcc"])
    a = ap.parse_args()
    if not a.download:
        print("Would build:", ", ".join(a.only or ["naics", "mcc"]), "->", a.out)
        print("Re-run with --download (needs: pip install requests pandas openpyxl).")
        return
    for t in (a.only or ["naics", "mcc"]):
        print(f"[{t}]", file=sys.stderr)
        (build_naics if t == "naics" else build_mcc)(a.out)
    print("Done. Commit ./_build/*.csv into reference/terminology/ (Path 1) or load into the warehouse (Path 2).", file=sys.stderr)


if __name__ == "__main__":
    main()
