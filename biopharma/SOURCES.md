# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL and when we
last checked it. `LICENSING.md` governs redistribution; this file is about *provenance*. Cite from
here, not from memory.

> Access date: **2026-06-18**. Versioned artifacts (ATC, NDC, NUCC) shift — re-check on refresh.

## Classification & identifiers
| System | Authority | Source URL | Notes |
|---|---|---|---|
| NDC | FDA | https://www.fda.gov/drugs/drug-approvals-and-databases/national-drug-code-directory | Public product/package id. |
| RxNorm | NLM | https://www.nlm.nih.gov/research/umls/rxnorm/ | Public normalized drug naming. |
| ATC / WHO-DDD | WHO Collaborating Centre | https://www.whocc.no/atc_ddd_index/ | Level-1 structure public; full classification licensed. |
| NUCC provider taxonomy | NUCC | https://nucc.org/index.php/code-sets-mainmenu-41 | Public HCP specialty taxonomy. |
| Therapeutic area | (this repo seed) | `reference/terminology/therapeutic_area.csv` | Illustrative; override with the portfolio. |

## Data models & reporting standards
| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| IDMP | ISO / EMA | https://www.iso.org/committee/54960.html | Medicinal-product identity; product-master alignment. |
| OMOP CDM | OHDSI | https://ohdsi.github.io/CommonDataModel/ | RWE patient-outcome mapping (shared with healthcare starter). |
| Open Payments / Sunshine Act | US CMS | https://www.cms.gov/openpayments | Standard for reporting transfers of value to HCPs. |

## Licensed (NOT redistributed — source from the customer's feed)
| System | Vendor | URL |
|---|---|---|
| Rx data (TRx/NRx/NBRx, prescriber deciles) | IQVIA | https://www.iqvia.com/ |
| Rx & claims data | Symphony Health / ICON | https://symphonyhealth.icon plc.com/ |
| Full WHO ATC/DDD redistribution | WHOCC | https://www.whocc.no/ |

## Regulatory references
| Topic | Authority | Source URL |
|---|---|---|
| Prescription Drug Marketing Act (sample accountability) | US FDA | https://www.fda.gov/ |
| Anti-Kickback Statute / promotional compliance | US HHS-OIG / FDA OPDP | https://oig.hhs.gov/ |
| RWE / patient privacy (HIPAA) | US HHS | https://www.hhs.gov/hipaa/ |

## Are we hitting the same sources? (cross-reference)
Yes — the public classification traces to the same authorities the standards reference. **IDMP** and
the customer's product master organize around **NDC/RxNorm** (the public ids we cite); **OMOP** (RWE)
ingests the same claims/clinical sources as the healthcare starter. The licensed pieces (IQVIA/
Symphony Rx, full WHO ATC) are the customer's existing subscriptions — we model them structurally and
join by key. Where a classification is revised (ATC, NDC) that's a *version*; licensed Rx is also
*restated* per delivery (`notes/grain.md`) — both are vintage, not source, differences.
