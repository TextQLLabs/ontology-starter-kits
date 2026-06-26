#!/usr/bin/env python3
"""load_terminology.py — build the public classification seeds for the genomics ontology.

Public seeds the .tql dimensions join to. Large reference resources (full ClinVar, HGNC, GENCODE,
Sequence Ontology) are public/free but fetched per release + pinned to a genome build, not bundled
here (../../LICENSING.md).

  python load_terminology.py            # clinical_significance.csv + variant_type.csv + assay_type.csv
  python load_terminology.py --refs     # note the public ClinVar / HGNC / SO release sources
"""
import argparse, csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

CLINSIG = [
    ("benign", 1, "false"), ("likely_benign", 2, "false"),
    ("uncertain_significance", 3, "false"),
    ("likely_pathogenic", 4, "true"), ("pathogenic", 5, "true"),
]
VARTYPE = [
    ("SNV", "short", "SO:0001483"), ("indel", "short", "SO:1000032"), ("MNV", "short", "SO:0002007"),
    ("CNV", "structural", "SO:0001019"), ("SV", "structural", "SO:0001537"), ("fusion", "structural", "SO:0000806"),
]
ASSAY = [
    ("WGS", "sequencing", "Whole genome sequencing"), ("WES", "sequencing", "Whole exome sequencing"),
    ("panel", "sequencing", "Targeted gene panel"), ("RNA", "expression", "RNA sequencing"),
    ("array", "array", "Genotyping / CNV microarray"),
]


def write_csv(name, header, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"wrote {HERE / name} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refs", action="store_true", help="note public ClinVar / HGNC / SO release sources")
    args = ap.parse_args()
    write_csv("clinical_significance.csv", ["clinical_significance", "ordinal", "is_reportable"], CLINSIG)
    write_csv("variant_type.csv", ["variant_type", "variant_group", "so_term"], VARTYPE)
    write_csv("assay_type.csv", ["assay_type", "category", "description"], ASSAY)
    if args.refs:
        print("Public releases (fetch + pin version/build): ClinVar https://www.ncbi.nlm.nih.gov/clinvar/ ; "
              "HGNC https://www.genenames.org/ ; Sequence Ontology http://www.sequenceontology.org/")


if __name__ == "__main__":
    main()
