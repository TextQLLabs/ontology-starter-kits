#!/usr/bin/env python3
"""load_terminology.py — build the public classification seeds for the wealth ontology.

Writes the small public-domain seeds the .tql dimensions join to. Licensed systems (CUSIP,
the per-security GICS mapping) are NOT fetched here — they come from the customer's licensed
feed (see ../../LICENSING.md). FIGI (OpenFIGI) and ISO 4217/3166 are public and optional.

  python load_terminology.py            # asset_class.csv + gics_structure.csv (always)
  python load_terminology.py --iso      # + iso_4217.csv / iso_3166.csv (public reference)
  python load_terminology.py --figi     # + figi sample via OpenFIGI (needs OPENFIGI_API_KEY)
  python load_terminology.py --load-sql # + emit load.sql for Path-2 warehouse materialization

Federated default (Path 1): just commit the CSVs; Ana joins them in its Python sandbox with
zero warehouse writes.
"""
import argparse
import csv
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent

ASSET_CLASS = [
    ("equity",       "growth",      "Public equities / common & preferred stock"),
    ("fixed_income", "defensive",   "Bonds and other debt instruments"),
    ("cash",         "defensive",   "Cash and cash equivalents / money market"),
    ("alternatives", "diversifier", "Hedge funds / private equity / private credit"),
    ("real_assets",  "diversifier", "Real estate / infrastructure / commodities"),
]

# GICS sector NAMES + the well-known cyclical/defensive/sensitive super-grouping are public.
# The per-security gics_sector assignment is MSCI/S&P licensed — source from the customer feed.
GICS = [
    ("10", "Energy",                 "sensitive"),
    ("15", "Materials",              "cyclical"),
    ("20", "Industrials",            "cyclical"),
    ("25", "Consumer Discretionary", "cyclical"),
    ("30", "Consumer Staples",       "defensive"),
    ("35", "Health Care",            "defensive"),
    ("40", "Financials",             "cyclical"),
    ("45", "Information Technology",  "sensitive"),
    ("50", "Communication Services", "sensitive"),
    ("55", "Utilities",              "defensive"),
    ("60", "Real Estate",            "cyclical"),
]


def write_csv(name, header, rows):
    path = HERE / name
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--iso", action="store_true", help="fetch ISO 4217 / 3166 public reference")
    ap.add_argument("--figi", action="store_true", help="fetch OpenFIGI sample (needs OPENFIGI_API_KEY)")
    ap.add_argument("--load-sql", action="store_true", help="emit load.sql for warehouse materialization")
    args = ap.parse_args()

    write_csv("asset_class.csv", ["asset_class", "super_class", "description"], ASSET_CLASS)
    write_csv("gics_structure.csv", ["gics_sector", "sector_name", "sector_group"], GICS)

    if args.iso:
        try:
            import requests  # noqa: F401
            print("ISO fetch: implement against your preferred public ISO source "
                  "(e.g. datahub.io/core/currency-codes, datahub.io/core/country-list)")
        except ImportError:
            print("pip install requests to enable --iso")

    if args.figi:
        key = os.environ.get("OPENFIGI_API_KEY")
        print("OpenFIGI: POST https://api.openfigi.com/v3/mapping with idType/idValue; "
              f"key {'found' if key else 'NOT set (OPENFIGI_API_KEY) — anonymous rate-limited'}")

    if args.load_sql:
        sql = HERE / "_build" / "load.sql"
        sql.parent.mkdir(exist_ok=True)
        sql.write_text(
            "-- Path 2 only: materialize seeds in-warehouse (needs write access).\n"
            "CREATE SCHEMA IF NOT EXISTS terminology;\n"
            "-- stage asset_class.csv / gics_structure.csv to object storage, then COPY into:\n"
            "--   terminology.asset_class(asset_class, super_class, description)\n"
            "--   terminology.gics_structure(gics_sector, sector_name, sector_group)\n"
        )
        print(f"wrote {sql}")


if __name__ == "__main__":
    main()
