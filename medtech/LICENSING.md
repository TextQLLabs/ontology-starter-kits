# Licensing — what ships vs. what you source

This starter ships **only free / public-domain** classification. Licensed systems are modeled
**structurally** (columns + join logic exist) but their data is **never bundled** — source it from
the device maker's existing licensed feed and join by code. Same discipline as the provider-ops
sibling (bundles MS-DRG/NUBC, not CPT/SNOMED).

## Ships in this repo (public / redistributable)
| System | Form | Where |
|---|---|---|
| Device class (I / II / III) → risk + description (public 21 CFR 860) | seed CSV | `reference/terminology/device_class.csv` |
| Product family → category (capital/consumable/service) + modality | seed CSV | `reference/terminology/product_category.csv` |
| Complaint type → malfunction / injury / use-error grouping | seed CSV | `reference/terminology/complaint_type.csv` |

> The device-class seed is the public 21 CFR 860 risk taxonomy. The product-category and
> complaint-type seeds are small illustrative conventions — **override per portfolio** and align the
> complaint grouping to your GMDN/EMDN/IMDRF coding before trusting it against published profiles
> (`SOURCES.md`).

## Structural only — source from the customer's licensed feed (DO NOT bundle)
| System | Why | How it's modeled |
|---|---|---|
| **GMDN term codes** | GMDN Agency membership license | device-type analysis joins to the customer's licensed GMDN feed; we model the column + join from `product`, not the term descriptions |
| **EMDN / EUDAMED attributes** | EU-sourced | structural mapping target from `product`; the customer's EUDAMED registration supplies values |
| **IQVIA / vendor market-share datasets** | vendor license | market context comes from the customer's subscription; we model the metric, not the share tables |
| **IMDRF adverse-event / device-problem codes** | IMDRF (public) but customer-coded | `complaint_type` aligns structurally; the QMS's coded complaint records supply the values |
| **Proprietary CAPA / risk-scoring models** | vendor / internal | not modeled in v1 (this is operational complaint/MDR counting); add a risk model as a backing if present |

## Rule of thumb
If a number could only be produced with a licensed subscription or proprietary coding (a GMDN-coded
device-type breakdown, an IQVIA market share, a proprietary CAPA risk score), the **data** is the
device maker's and stays in their warehouse; we provide the **modeling logic** (columns, joins,
groupings). When a customer brings a licensed feed, note it here with **license + effective version**,
keep the data in their warehouse, and join by code. Sales transactions, accounts, installed devices,
service orders, and complaints are operational data the customer already owns — those are modeled
fully. **Complaint and MDR records are FDA-regulated (21 CFR 820.198 / 803)**: never bundle, and never
output complaint narratives, patient identifiers, or free-text MDR detail — counts and aggregates only
(`MIGRATION.md` Step 6).
