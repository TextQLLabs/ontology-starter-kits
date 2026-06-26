# Licensing — what ships vs. what you source

This starter ships **only free / public-domain** classification. Licensed systems are modeled
**structurally** (columns + join logic exist) but their data is **never bundled** — source it from
the carrier's existing licensed feed and join by code. Same discipline as the healthcare sibling
(bundles ICD-10/CCSR/HCC, not CPT/SNOMED).

## Ships in this repo (public / redistributable)
| System | Form | Where |
|---|---|---|
| NAIC line-of-business taxonomy | seed CSV | `reference/terminology/naic_lob.csv` |
| Peril / cause-of-loss grouping + cat flag | seed CSV | `reference/terminology/peril.csv` |
| FIPS state / ISO 3166 | public reference | loader `--iso` |

## Structural only — source from the carrier's licensed feed (DO NOT bundle)
| System | Why | How it's modeled |
|---|---|---|
| **ISO peril / cause-of-loss codes** | Verisk/ISO license | `claim.cause_of_loss` / `coverage.peril` join the public grouping; granular ISO codes come from the carrier feed |
| **PCS catastrophe codes** | Verisk PCS license | `is_catastrophe` grouping ships; per-claim cat tag from the carrier feed |
| **ISO rating territories** | Verisk/ISO license | geography rolls up via public FIPS; rating territory from the carrier feed |
| Actuarial ultimate / IBNR | reserving-study output | `reserve_position` is case-incurred; add an actuarial table as a backing if present |
| Reinsurance treaty / bordereau | carrier/reinsurer | not modeled in v1; add as a backing |

## Rule of thumb
If a number could only be produced with a paid data subscription, the **data** is the carrier's and
stays in their warehouse; we provide the **modeling logic** (columns, joins, groupers). When a
carrier brings a licensed feed, note it here with **license + effective date**, keep the data in
their warehouse, and join by code.
