# Licensing — what ships vs. what you source

This starter ships **only free / public-domain** classification and identifiers. Licensed systems
are modeled **structurally** (the columns and join logic exist) but their data is **never bundled** —
source it from the customer's existing licensed feed and join by code. Same discipline as the
healthcare sibling (which bundles ICD-10/CCSR/HCC but not CPT/SNOMED).

## Ships in this repo (public / redistributable)
| System | Form | Where |
|---|---|---|
| Asset-class taxonomy | seed CSV | `reference/terminology/asset_class.csv` |
| GICS sector **names + structure** + cyclical/defensive/sensitive grouping | seed CSV | `reference/terminology/gics_structure.csv` |
| OpenFIGI (FIGI) | fetch-with-API (free) | `reference/terminology/load_terminology.py --figi` |
| ISO 4217 / 3166 | public reference | loader `--iso` |

## Structural only — source from the customer's licensed feed (DO NOT bundle)
| System | Why | How it's modeled |
|---|---|---|
| **CUSIP** | CUSIP Global Services license | `security.cusip` column exists; join by code, never ship the master |
| **ISIN** | ANNA / national numbering agencies | `security.isin` column; structural |
| **GICS per-security mapping** | MSCI / S&P license (the *names* are public; the *security→sector assignment* is not) | `security.gics_sector` populated from the customer's licensed feed; we ship only the sector-name structure |
| Index / benchmark constituent data | index-provider licenses | `benchmark` / `benchmark_return` reference the customer's licensed series |
| Pricing / market data | vendor licenses (Bloomberg, Refinitiv, ICE…) | `price` references the customer's feed |

## Rule of thumb
If a number could only be produced with a paid data subscription, the **data** is the customer's and
stays in their warehouse; we provide the **modeling logic** (columns, joins, groupers) that operates
on it. Prefer the **public identifier (FIGI)** as the join key so the model runs even before a
licensed identifier feed is wired (`notes/coding-tuple.md`). When a customer brings a licensed feed,
note it here with **license + effective date**, keep the data in their warehouse, and join by code.
