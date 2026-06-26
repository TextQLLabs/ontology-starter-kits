# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL and when we
last checked it. `LICENSING.md` governs redistribution; this file is about *provenance*. Cite from
here, not from memory.

> Access date: **2026-06-22**. Versioned artifacts (MedDRA, CTCAE, CDISC CT) shift — re-check on refresh.

## Classification & coding
| System | Authority | Source URL | Notes |
|---|---|---|---|
| CDISC Controlled Terminology (phase, status) | CDISC / NCI EVS | https://www.cdisc.org/standards/terminology | Public codelists → trial_phase/subject_status seeds. |
| NCI CTCAE (severity grades) | NCI | https://ctep.cancer.gov/protocoldevelopment/electronic_applications/ctc.htm | Public; v5.0 current. |
| MedDRA (AE SOC→PT) | MSSO | https://www.meddra.org/ | **Licensed** — structural only. |
| WHODrug (con-meds) | Uppsala Monitoring Centre | https://who-umc.org/whodrug/ | Licensed — structural if modeled. |

## Data models & frameworks
| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| CDISC SDTM | CDISC | https://www.cdisc.org/standards/foundational/sdtm | Submission tabulation model; spine mapping target. |
| CDISC CDASH | CDISC | https://www.cdisc.org/standards/foundational/cdash | Data-collection standard (EDC/CRF). |
| CDISC Define-XML | CDISC | https://www.cdisc.org/standards/data-exchange/define-xml | Dataset metadata. |
| ICH E6 (GCP) | ICH | https://www.ich.org/page/efficacy-guidelines | Good Clinical Practice. |
| ICH E2B(R3) | ICH | https://www.ich.org/ | Safety-message standard (SAE reporting). |

## Regulatory references
| Topic | Authority | Source URL |
|---|---|---|
| Electronic records / signatures (21 CFR Part 11) | US FDA | https://www.fda.gov/regulatory-information |
| Clinical-trial data + patient privacy (HIPAA / GDPR) | US HHS / EU | https://www.hhs.gov/hipaa/ |
| IND safety reporting (21 CFR 312.32) | US FDA | https://www.fda.gov/ |

## Are we hitting the same sources? (cross-reference)
Yes — the public classification traces to the standards bodies the customer's EDC already follows.
**SDTM/CDASH** organize around the same **CDISC controlled terminology** we ship; **AE coding** uses
the customer's **MedDRA** subscription (we model SOC structurally and join by term). Where a
dictionary is versioned (MedDRA v27 vs v28, CTCAE v4 vs v5), that's a *version* — pin it with the
data-cut (`notes/coding-tuple.md`). The licensed pieces (MedDRA, WHODrug) are the customer's existing
subscriptions; we never bundle them.
