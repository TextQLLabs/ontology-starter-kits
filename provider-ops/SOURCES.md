# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL and when we
last checked it. `LICENSING.md` governs redistribution; this file is about *provenance*. Cite from
here, not from memory.

> Access date: **2026-06-24**. Versioned artifacts (CMS MS-DRG fiscal-year weights, NUBC code
> updates, FHIR releases, AHA survey definitions) shift — re-check on refresh, and **pin the MS-DRG
> fiscal year** when benchmarking CMI.

## Classification & reference
| System | Authority | Source URL | Notes |
|---|---|---|---|
| MS-DRG → description / MDC / relative weight / GMLOS | CMS | https://www.cms.gov/medicare/payment/prospective-payment-systems/acute-inpatient-pps/ms-drg-classifications-and-software | **Public**; the repo `ms_drg.csv` is an abbreviated illustrative seed — hydrate the full ~760-DRG fiscal-year table. Weights re-base annually. |
| Discharge status (FL17) → grouping | NUBC / UB-04 | https://www.nubc.org/ | Public code set (home/SNF/rehab/transfer/AMA/expired/LWBS…); `reference/terminology/discharge_disposition.csv`. |
| Specialty / department → service line | (this repo seed) | `reference/terminology/service_line.csv` | Public convention; override per health system. |
| NPI (provider identifier) | CMS NPPES | https://npiregistry.cms.hhs.gov/ | Public registry; `provider.npi`. |

## Data models & reporting standards
| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| HL7 FHIR `Encounter` | HL7 International | https://www.hl7.org/fhir/encounter.html | Interoperability mapping target for the encounter spine (period, class, dischargeDisposition). |
| CMS MS-DRG / IPPS | CMS | https://www.cms.gov/medicare/payment/prospective-payment-systems/acute-inpatient-pps | Inpatient classification + relative weights behind CMI. |
| NUBC UB-04 manual | NUBC (AHA) | https://www.nubc.org/ | Patient discharge-status (FL17) vocabulary. |
| AHA Annual Survey (bed definitions) | American Hospital Association | https://www.aha.org/data-insights/aha-annual-survey-database | Staffed/available-bed convention behind the occupancy denominator. |
| Vizient clinical/operational benchmarks | Vizient | https://www.vizientinc.com/ | Operational metric definitions (ALOS, CMI, throughput, utilization, readmission) — benchmark reference. |
| CMS Hospital Quality / HRRP measures | CMS | https://www.cms.gov/medicare/quality/initiatives/hospital-quality-initiative | The **risk-adjusted** readmission measure (NOT this surface's operational rate) — contrast reference. |

## Regulatory references
| Topic | Authority | Source URL |
|---|---|---|
| HIPAA Privacy / Security / Safe-Harbor de-identification | HHS OCR | https://www.hhs.gov/hipaa |
| 42 CFR Part 2 (substance-use-disorder records) | SAMHSA | https://www.samhsa.gov/about-us/who-we-are/laws-regulations/confidentiality-regulations-faqs |
| Information blocking / interoperability (21st Century Cures Act) | ONC | https://www.healthit.gov/topic/information-blocking |
| State public-health reporting (discharge data / APCDs) | state agencies | (jurisdiction-specific) |

## Are we hitting the same sources? (cross-reference)
Yes — the classification traces to the same authorities the enterprise standards reference. **HL7
FHIR** and EHR data models organize around the same patient/encounter/department entities; the **CMS
MS-DRG** grouper and **NUBC** disposition vocabulary are the same code sets the billing/abstracting
systems already emit; **AHA** staffed-bed definitions are what the operations team already reports to.
Where models differ (a new MS-DRG fiscal year, a NUBC code update, a FHIR release), that's a
*version*, not a *source*. The licensed pieces (full clinical groupers / coded content beyond public
DRG/disposition — CPT, SNOMED CT, the licensed APR-DRG/3M grouper) are the same ones a health system
already licenses; we model the columns + join structurally and the customer's licensed feed supplies
the values, so our model and the licensed feed agree by construction (`LICENSING.md`).
