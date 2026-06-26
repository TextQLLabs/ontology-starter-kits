# Standards this ontology stands on

Aligned to the established clinical-data standards so it's credible to a sponsor/CRO data team and
portable across CTMS/EDC systems. The entity spine is a least-common-denominator you can map onto.

## Data & reporting standards
- **CDISC SDTM** — the submission-standard tabulation model. The spine maps to SDTM domains: Study→TS,
  Site/Subject→DM, Visit→SV/TV, Adverse Event→AE, Disposition→DS, Deviations→DV. Use SDTM domain/
  variable names when aligning to a submission warehouse.
- **CDISC CDASH** — data-collection standard (EDC/CRF level), upstream of SDTM.
- **CDISC ADaM** — analysis datasets (efficacy/biostatistics) — *out of scope here* (this is operations).
- **CDISC Controlled Terminology** — codelists for phase, status, etc. (`reference/terminology/`).
- **MedDRA** — adverse-event / medical-history coding (SOC→…→PT). **Licensed (MSSO)** — structural only.
- **WHODrug** — concomitant-medication coding. Licensed (UMC) — structural if modeled.
- **NCI CTCAE** — adverse-event severity grading (1-5). Public.
- **ICH-GCP / 21 CFR Part 11** — good clinical practice + electronic-records integrity; why the
  ontology is read-only and arm-aware (`notes/governance-blinding-pii.md`).
- **CDISC Define-XML / E2B(R3)** — metadata + safety-message standards (mapping targets).

## Why this matters
Clinical operations, data management, and safety teams think in **operational metrics + coded
classifications** (enrollment vs target, AE/SAE rates by SOC, CTCAE grade), not raw EDC tables.
Anchoring to CDISC + MedDRA lets us reuse public codelists and align to the customer's licensed
dictionaries.

## Convergence with the sibling starters
Shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`, governance
template, `ana.md`) with the Healthcare, FinServ, and other Life Sciences starters. Same three
structural patterns recur:
1. **A code is a tuple** (verbatim + coded + dictionary + version) — `notes/coding-tuple.md`.
2. **Identity is resolved, not assumed** (subject id → USUBJID) — `notes/identity-resolution.md`.
3. **Classification is externalized** (CDISC CT / CTCAE seeds, MedDRA licensed) — `notes/terminology-join-pattern.md`.
Plus a domain-specific fourth: **blinding** as a first-class governance constraint.

## Sources & citations
Full provenance — every standard above with a stable URL — is in **`SOURCES.md`**. Cite from there.
