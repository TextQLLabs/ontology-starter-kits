# Licensing — what ships vs. what you source

This starter ships **only free / public-domain** classification. Licensed systems are modeled
**structurally** (columns + join logic exist) but their data is **never bundled** — source it from
the health system's existing licensed feed and join by code. Same discipline as the healthcare-payer
sibling (bundles ICD-10/CCSR/HCC, not CPT/SNOMED).

## Ships in this repo (public / redistributable)
| System | Form | Where |
|---|---|---|
| MS-DRG → description / MDC / weight / GMLOS (abbreviated seed) | seed CSV | `reference/terminology/ms_drg.csv` |
| Discharge status (NUBC FL17) → grouping | seed CSV | `reference/terminology/discharge_disposition.csv` |
| Specialty / department → service line | seed CSV | `reference/terminology/service_line.csv` |

> The `ms_drg` seed is a small illustrative slice of the full CMS MS-DRG table (~760 DRGs, released
> annually). The complete file is **public** — hydrate the current fiscal-year table from CMS before
> trusting CMI against published benchmarks, and pin the fiscal year (`SOURCES.md`).

## Structural only — source from the customer's licensed feed (DO NOT bundle)
| System | Why | How it's modeled |
|---|---|---|
| **CPT / HCPCS procedure codes** | AMA / CMS license | procedure-level analysis joins to the customer's licensed code set; we model the column + join, not the descriptions |
| **SNOMED CT / LOINC clinical content** | SNOMED Int'l / Regenstrief license | structural join keys only; the customer's licensed terminology server / feed supplies descriptions |
| **APR-DRG / 3M or other proprietary groupers** | 3M / vendor license | the public CMS MS-DRG grouper ships; proprietary groupers are structural — the customer's licensed grouper output supplies `drg_code`/`drg_weight` |
| **Vizient / Premier benchmark percentiles** | vendor license | benchmark *targets* come from the customer's subscription; we model the metric, not the percentile tables |
| Risk-adjusted / case-mix-adjusted measures (HRRP, expected LOS) | CMS methodology / vendor | not modeled in v1 (this is the operational readmission/LOS); add a risk model as a backing if present |

## Rule of thumb
If a number could only be produced with a licensed subscription or proprietary grouper (CPT-coded
procedure analysis, an APR-DRG weight, a Vizient expected-LOS), the **data** is the health system's
and stays in their warehouse; we provide the **modeling logic** (columns, joins, groupers). When a
customer brings a licensed feed, note it here with **license + effective/fiscal year**, keep the data
in their warehouse, and join by code. Encounters, bed census, OR cases, appointments, and charges are
operational data the customer already owns — those are modeled fully. **PHI never ships** in this
repo and is governed under HIPAA (`notes/governance-phi.md`, `SOURCES.md`).
