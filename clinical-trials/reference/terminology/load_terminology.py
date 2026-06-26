#!/usr/bin/env python3
"""load_terminology.py — build the public classification seeds for the clinical-trials ontology.

Public seeds the .tql dimensions join to. Licensed dictionaries (MedDRA, WHODrug) are NOT fetched —
source from the customer's licensed subscription (../../LICENSING.md).

  python load_terminology.py            # trial_phase.csv + ctcae_grade.csv + subject_status.csv
  python load_terminology.py --meddra   # note MedDRA licensing (not fetched)
"""
import argparse, csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

PHASE = [
    ("I", 1, "Phase 1 (safety / dose-finding)"), ("I/II", 2, "Phase 1/2"),
    ("II", 3, "Phase 2 (efficacy / safety)"), ("II/III", 4, "Phase 2/3"),
    ("III", 5, "Phase 3 (confirmatory)"), ("IV", 6, "Phase 4 (post-marketing)"),
]
CTCAE = [(1, "Mild"), (2, "Moderate"), (3, "Severe"), (4, "Life-threatening"), (5, "Death")]
STATUS = [
    ("screened", "pre-enrollment", "false"), ("screen_failed", "pre-enrollment", "true"),
    ("enrolled", "on-study", "false"), ("completed", "off-study", "true"),
    ("discontinued", "off-study", "true"), ("withdrawn", "off-study", "true"),
]


def write_csv(name, header, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"wrote {HERE / name} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--meddra", action="store_true", help="note MedDRA licensing (not fetched)")
    args = ap.parse_args()
    write_csv("trial_phase.csv", ["phase", "phase_ordinal", "label"], PHASE)
    write_csv("ctcae_grade.csv", ["grade", "grade_label"], CTCAE)
    write_csv("subject_status.csv", ["status", "status_group", "is_terminal"], STATUS)
    if args.meddra:
        print("MedDRA is MSSO-licensed — source the SOC dictionary from the customer's subscription; not bundled.")


if __name__ == "__main__":
    main()
