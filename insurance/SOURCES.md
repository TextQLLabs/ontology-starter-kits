# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL and when we
last checked it. `LICENSING.md` governs redistribution; this file is about *provenance*. Cite from
here, not from memory.

> Access date: **2026-06-18**. Versioned artifacts (NAIC lines, ISO codes) shift — re-check on refresh.

## Classification & reference
| System | Authority | Source URL | Notes |
|---|---|---|---|
| NAIC annual-statement lines of business | NAIC | https://content.naic.org/ | Public statutory line taxonomy → `naic_lob.csv`. |
| Peril / cause-of-loss grouping | (this repo seed) | `reference/terminology/peril.csv` | Public convention; override per carrier. |
| ISO peril / cause-of-loss / territory codes | Verisk / ISO | https://www.verisk.com/insurance/products/iso-insurance-programs/ | **Licensed** — structural only. |
| PCS catastrophe codes | Verisk PCS | https://www.verisk.com/insurance/products/property-claim-services/ | **Licensed** — structural only. |
| FIPS state / county | US Census | https://www.census.gov/library/reference/code-lists/ansi.html | Public. |
| ISO 3166 (country) | ISO | https://www.iso.org/iso-3166-country-codes.html | Public. |

## Data models & reporting standards
| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| ACORD | ACORD | https://www.acord.org/standards-architecture | Enterprise data + messaging mapping target. |
| NAIC annual statement / statutory | NAIC | https://content.naic.org/industry/financial-reporting | LOB taxonomy + loss/expense ratio definitions. |
| FIBO | EDM Council / OMG | https://spec.edmcouncil.org/fibo/ | Enterprise ontology mapping target (contracts/parties). |
| Statutory accounting (SAP) | NAIC | https://content.naic.org/ | Written-vs-earned premium, reserve concepts. |

## Regulatory references
| Topic | Authority | Source URL |
|---|---|---|
| State insurance regulation / market conduct | NAIC + state DOIs | https://content.naic.org/ |
| Unfair trade practices / unfair discrimination | NAIC model laws (state-adopted) | https://content.naic.org/ |

## Are we hitting the same sources? (cross-reference)
Yes — the classification traces to the same authorities the enterprise standards reference. **ACORD**
and carrier data models organize around the **NAIC** line taxonomy we ship, and around **ISO**
statistical codes (which we model structurally and the carrier already licenses). Where models
differ (a NAIC line revision, an ISO code update), that's a *version*, not a *source* —
`notes/coding-tuple.md`. The licensed pieces (ISO/PCS) are the same ones a carrier already has; we
join by code, so our model and the licensed feed agree by construction.
