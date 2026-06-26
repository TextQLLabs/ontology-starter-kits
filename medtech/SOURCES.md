# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL and when we
last checked it. `LICENSING.md` governs redistribution; this file is about *provenance*. Cite from
here, not from memory.

> Access date: **2026-06-24**. Versioned artifacts (FDA CFR revisions incl. the QMSR transition,
> GMDN/EMDN releases, GUDID attributes, ISO 13485 editions, IMDRF coding) shift — re-check on refresh,
> and **pin the regulatory regime / nomenclature version** when benchmarking.

## Classification & reference
| System | Authority | Source URL | Notes |
|---|---|---|---|
| Device class (I / II / III) → risk + premarket pathway | FDA (21 CFR 860) | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-860 | **Public**; `reference/terminology/device_class.csv` (Class I low / II moderate / III high). |
| Product family → category (capital/consumable/service) + modality | (this repo seed) | `reference/terminology/product_category.csv` | Public convention; override per portfolio, align to GMDN/EMDN. |
| Complaint type → malfunction / injury / use-error grouping | (this repo seed) | `reference/terminology/complaint_type.csv` | Public convention; align to GMDN/EMDN + IMDRF adverse-event/problem coding. |
| GMDN (Global Medical Device Nomenclature) term codes | GMDN Agency | https://www.gmdnagency.org/ | **Membership-licensed**; map structurally from `product` (`LICENSING.md`). |
| EMDN (European Medical Device Nomenclature) | European Commission / EUDAMED | https://webgate.ec.europa.eu/dyna2/emdn/ | Public EU nomenclature; structural mapping target. |

## Data models & reporting standards
| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| UDI / GUDID (Global Unique Device Identification Database) | FDA | https://www.fda.gov/medical-devices/unique-device-identification-system-udi-system/global-unique-device-identification-database-gudid | UDI-DI (product/catalog grain) vs UDI-PI (installed device grain) split; public device attributes. |
| 21 CFR 830 (UDI requirements) | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-830 | The UDI standard behind the product ↔ device identity model. |
| ISO 13485 (medical-device QMS) | ISO | https://www.iso.org/standard/59752.html | QMS basis for complaint handling (8.2.2) and servicing (7.5.x); FDA QMSR harmonization target. |
| IMDRF adverse-event terminology | IMDRF | https://www.imdrf.org/working-groups/adverse-event-terminology | Device-problem / patient-problem coding the complaint grouping aligns to. |

## Regulatory references
| Topic | Authority | Source URL |
|---|---|---|
| 21 CFR Part 820 — Quality System Regulation (complaint files §820.198) | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-820 |
| QMSR final rule (Part 820 ↔ ISO 13485 harmonization, eff. Feb 2026) | FDA | https://www.fda.gov/medical-devices/quality-system-qs-regulationmedical-device-current-good-manufacturing-practices-cgmp |
| 21 CFR Part 803 — Medical Device Reporting (MDR) | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-803 |
| 21 CFR Part 860 — device classification procedures | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-860 |
| MAUDE (public MDR adverse-event database) | FDA | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/search.cfm |
| EU MDR / IVDR (2017/745, 2017/746) + EUDAMED | European Commission | https://health.ec.europa.eu/medical-devices-sector_en |

## Are we hitting the same sources? (cross-reference)
Yes — the classification traces to the same authorities the device maker's own systems reference. The
**UDI/GUDID** identity model is the same DI/PI structure the labeling and regulatory systems already
emit; **21 CFR 820/803/860** are the rules the QMS (TrackWise/Veeva) already operates under; **GMDN/
EMDN** are the nomenclatures the regulatory-affairs team already codes to; **ISO 13485** is the
standard the quality system is already certified against. Where models differ (a CFR revision such as
the QMSR transition, a GMDN release, an EU MDR/EUDAMED requirement), that's a *version*, not a
*source*. The licensed pieces (GMDN term codes, vendor IQVIA/market-share datasets) are the same ones
the company already licenses; we model the columns + join structurally and the customer's licensed
feed supplies the values, so our model and the licensed feed agree by construction (`LICENSING.md`).
