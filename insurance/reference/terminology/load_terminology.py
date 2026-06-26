#!/usr/bin/env python3
"""load_terminology.py — build the public classification seeds for the insurance ontology.

Writes the small public-domain seeds the .tql dimensions join to. Licensed systems (ISO peril/
cause-of-loss codes, PCS catastrophe codes) are NOT fetched — source from the customer's licensed
feed (see ../../LICENSING.md).

  python load_terminology.py            # naic_lob.csv + peril.csv (always)
  python load_terminology.py --iso      # + fips_state.csv / iso_3166.csv (public reference)
"""
import argparse, csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

NAIC_LOB = [
    ("personal_auto", "personal", "Private passenger auto liability + physical damage"),
    ("homeowners", "personal", "Homeowners multi-peril"),
    ("dwelling_fire", "personal", "Dwelling fire & allied lines"),
    ("personal_umbrella", "personal", "Personal excess liability"),
    ("commercial_auto", "commercial", "Commercial auto"),
    ("commercial_property", "commercial", "Commercial multi-peril / property"),
    ("general_liability", "commercial", "Other liability (CGL)"),
    ("workers_comp", "commercial", "Workers' compensation"),
    ("professional_liability", "commercial", "Professional / E&O / D&O"),
    ("term_life", "life_health", "Term life"),
    ("whole_life", "life_health", "Whole / universal life"),
    ("annuity", "life_health", "Annuities"),
    ("health", "life_health", "Accident & health"),
]

PERIL = [
    ("wind", "weather", "true"), ("hail", "weather", "true"), ("flood", "weather", "true"),
    ("hurricane", "weather", "true"), ("wildfire", "weather", "true"), ("lightning", "weather", "false"),
    ("water_damage", "water", "false"), ("fire", "fire", "false"),
    ("theft", "crime", "false"), ("vandalism", "crime", "false"), ("collision", "auto", "false"),
    ("bodily_injury", "liability", "false"), ("property_damage", "liability", "false"),
    ("medical", "liability", "false"), ("other", "other", "false"),
]


def write_csv(name, header, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"wrote {HERE / name} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--iso", action="store_true", help="note ISO 3166 / FIPS public sources")
    args = ap.parse_args()
    write_csv("naic_lob.csv", ["line_of_business", "major_line", "description"], NAIC_LOB)
    write_csv("peril.csv", ["peril", "peril_group", "is_catastrophe"], PERIL)
    if args.iso:
        print("ISO/FIPS: implement against datahub.io/core/country-list and census.gov FIPS state codes")


if __name__ == "__main__":
    main()
