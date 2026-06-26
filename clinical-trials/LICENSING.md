# Licensing — what ships vs. what you source

This starter ships **only free / public** classification. Licensed dictionaries are modeled
**structurally** (columns + join logic exist) but **never bundled** — source them from the
customer's existing licensed subscription and join by key. Same discipline as the healthcare sibling
(bundles ICD-10/CCSR/HCC, not CPT/SNOMED).

## Ships in this repo (public)
| System | Form | Where |
|---|---|---|
| CDISC controlled terminology (trial phase, subject status) | seed CSV | `reference/terminology/trial_phase.csv`, `subject_status.csv` |
| NCI CTCAE severity grades (1-5) | seed CSV | `reference/terminology/ctcae_grade.csv` |

## Structural only — source from the customer's licensed subscription (DO NOT bundle)
| System | Why | How it's modeled |
|---|---|---|
| **MedDRA** (AE / medical-history SOC→PT hierarchy) | MSSO license — the clinical analog of CPT/SNOMED | `terminology.meddra_soc`; AE terms join SOC from the customer's MedDRA dictionary |
| **WHODrug** (con-med coding) | UMC license | structural if con-meds modeled |
| Coded subject-level clinical data | patient privacy + sponsor confidentiality | stays in the customer's validated EDC/warehouse; ontology runs read-only |

## Also gated (not licensing, but access)
- **Treatment arm** (`subject.arm`) — *blinded* during the trial; gated to unblinded roles, not a
  licensing issue but an integrity one (`notes/governance-blinding-pii.md`).

## Rule of thumb
If a number requires a paid dictionary (MedDRA, WHODrug) the **data** is the customer's and stays in
their warehouse; we provide the **modeling logic** (SOC rollup, CTCAE grading, phase/status codelists).
When a customer brings a licensed dictionary, note it here with **version + effective date**, keep it
in their warehouse, and join by key. Honor MSSO/UMC redistribution terms.
