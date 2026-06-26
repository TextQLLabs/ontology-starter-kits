# Licensing — what ships vs. what you source

This starter ships **only free / public** classification. Licensed data is modeled **structurally**
(columns + join logic exist) but **never bundled** — source it from the customer's existing licensed
feed and join by key. Same discipline as the healthcare sibling (bundles ICD-10/CCSR/HCC, not
CPT/SNOMED) — here the "big licensed asset" is Rx data.

## Ships in this repo (public)
| System | Form | Where |
|---|---|---|
| Therapeutic-area seed | seed CSV | `reference/terminology/therapeutic_area.csv` |
| ATC level-1 anatomy | seed CSV | `reference/terminology/atc.csv` |
| NUCC specialty taxonomy | public reference | loader `--nucc` |
| NDC directory | public (FDA) | fetchable |

## Structural only — source from the customer's licensed feed (DO NOT bundle)
| System | Why | How it's modeled |
|---|---|---|
| **IQVIA / Symphony Rx data** (TRx/NRx/NBRx, prescriber deciles) | vendor license — **the big one** | `rx_fact` / `hcp.decile` reference the customer's licensed feed; never ship the data |
| **Full WHO ATC ↔ molecule + DDD** | WHOCC license | level-1 anatomy ships; full classification from the customer's feed |
| **Commercial NPI / HCP enrichment** (affiliations, segments) | vendor license | `hcp` / `hco` reference the customer's master |
| **Claims / EHR for RWE** | data-provider license + HIPAA | RWE reuses the healthcare-claims starter; patient data stays in the customer's warehouse |

## Rule of thumb
If a number could only be produced with a paid data subscription (Rx, deciles, full ATC), the
**data** is the customer's and stays in their warehouse; we provide the **modeling logic** (columns,
joins, groupers). When a customer brings a licensed feed, note it here with **vendor + use
restrictions + effective date**, keep the data in their warehouse, and join by key. Honor each
vendor's contractual redistribution and display limits.
