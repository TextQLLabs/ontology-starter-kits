#!/usr/bin/env python3
"""load_terminology.py — build the public classification seeds for the biopharma ontology.

Writes the small public seeds the .tql dimensions join to. Licensed data (IQVIA/Symphony Rx,
full WHO ATC↔molecule) is NOT fetched — source from the customer's licensed feed (../../LICENSING.md).

  python load_terminology.py            # therapeutic_area.csv + atc.csv (always)
  python load_terminology.py --nucc     # note the public NUCC specialty taxonomy source
"""
import argparse, csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Illustrative molecule -> therapeutic area + ATC class (override with the customer's portfolio).
THERAPEUTIC_AREA = [
    ("atorvastatin", "cardiometabolic", "C10"), ("empagliflozin", "cardiometabolic", "A10"),
    ("semaglutide", "cardiometabolic", "A10"), ("apixaban", "cardiometabolic", "B01"),
    ("adalimumab", "immunology", "L04"), ("ustekinumab", "immunology", "L04"),
    ("pembrolizumab", "oncology", "L01"), ("osimertinib", "oncology", "L01"),
    ("sertraline", "neuroscience", "N06"), ("escitalopram", "neuroscience", "N06"),
    ("albuterol", "respiratory", "R03"), ("fluticasone", "respiratory", "R03"),
]

# WHO ATC level-1 anatomical main groups (public structure).
ATC = [
    ("A", "Alimentary tract and metabolism"), ("B", "Blood and blood forming organs"),
    ("C", "Cardiovascular system"), ("D", "Dermatologicals"),
    ("G", "Genito-urinary system and sex hormones"), ("H", "Systemic hormonal preparations"),
    ("J", "Antiinfectives for systemic use"), ("L", "Antineoplastic and immunomodulating agents"),
    ("M", "Musculo-skeletal system"), ("N", "Nervous system"),
    ("P", "Antiparasitic products"), ("R", "Respiratory system"),
    ("S", "Sensory organs"), ("V", "Various"),
]


def write_csv(name, header, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"wrote {HERE / name} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nucc", action="store_true", help="note the public NUCC specialty taxonomy source")
    args = ap.parse_args()
    write_csv("therapeutic_area.csv", ["molecule", "therapeutic_area", "atc_class"], THERAPEUTIC_AREA)
    write_csv("atc.csv", ["atc_class", "anatomical_main_group"], ATC)
    if args.nucc:
        print("NUCC provider taxonomy (public): https://nucc.org/index.php/code-sets-mainmenu-41")


if __name__ == "__main__":
    main()
