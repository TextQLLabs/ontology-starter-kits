#!/usr/bin/env python3
"""load_terminology.py — build the public classification seeds for the real-estate ontology.

Public seeds the .tql dimensions join to. Licensed market data (CoStar/RealPage/Yardi Matrix) is
NOT fetched — source from the customer's licensed feed (../../LICENSING.md).

  python load_terminology.py            # property_type.csv + charge_type.csv
  python load_terminology.py --cbsa     # note the public US Census CBSA source
"""
import argparse, csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

PROPERTY_TYPE = [
    ("multifamily", "residential", "Apartment / multifamily residential"),
    ("single_family", "residential", "Single-family rental"),
    ("office", "commercial", "Office"),
    ("retail", "commercial", "Retail / shopping center"),
    ("industrial", "industrial", "Warehouse / logistics / industrial"),
    ("mixed_use", "commercial", "Mixed-use"),
    ("self_storage", "industrial", "Self storage"),
]
CHARGE_TYPE = [
    ("rent", "base_rent", "false"), ("cam", "recoverable", "true"), ("utility", "recoverable", "true"),
    ("parking", "other_income", "false"), ("fee", "other_income", "false"),
    ("tax_recovery", "recoverable", "true"), ("insurance_recovery", "recoverable", "true"),
]


def write_csv(name, header, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"wrote {HERE / name} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cbsa", action="store_true", help="note the public US Census CBSA source")
    args = ap.parse_args()
    write_csv("property_type.csv", ["property_type", "sector", "description"], PROPERTY_TYPE)
    write_csv("charge_type.csv", ["charge_type", "grouping", "is_recoverable"], CHARGE_TYPE)
    if args.cbsa:
        print("US Census CBSA delineation files: https://www.census.gov/geographies/reference-files.html")


if __name__ == "__main__":
    main()
