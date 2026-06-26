# reference/terminology — public classification seeds

Seeds that turn raw study/subject/AE attributes into analyzable concepts. The `.tql`
dimensions/filters join to them. **Only free / public classification ships here**; licensed
dictionaries (MedDRA, WHODrug) are structural-only (`../../LICENSING.md`).

## Two ways to use these seeds
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** Ana loads the CSV into its
Python sandbox and joins it to a read-only warehouse pull in-memory. Default.
**Path 2 — Materialize in the warehouse (optional).** Only for BI tools; needs write access.

| Seed | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.trial_phase` | phase → ordinal + label | CDISC controlled terminology | phase, phase_ordinal, label |
| `terminology.ctcae_grade` | CTCAE severity grade 1-5 → label | NCI CTCAE (public) | grade, grade_label |
| `terminology.subject_status` | subject status → group + terminal flag | CDISC CT (public) | status, status_group, is_terminal |
| `terminology.meddra_soc` | AE term → System Organ Class | **MedDRA (licensed)** — structure only | ae_term, system_organ_class |

## Licensed — source from the customer's feed (DO NOT bundle)
- **MedDRA** (AE/medical-history coding) — the clinical analog of CPT/SNOMED; the SOC hierarchy is
  MSSO-licensed. Modeled structurally (`terminology.meddra_soc`); source the dictionary from the
  customer's licensed MedDRA subscription.
- **WHODrug** (concomitant-medication coding) — UMC-licensed; structural if modeled.

## Why ship the structure, not the dictionaries
Subject/AE rows + coded terms come from the customer's EDC + licensed dictionaries; we provide the
small, public **grading/status/phase logic**. Same pattern as the healthcare starter (ships
CCSR/HCC groupers, not licensed CPT/SNOMED).

## Build / refresh
```bash
python load_terminology.py            # writes trial_phase.csv + ctcae_grade.csv + subject_status.csv
python load_terminology.py --meddra   # note the MedDRA licensing (not fetched)
```
