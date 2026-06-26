# Classification & coding discipline

**Status:** Adopted · **Applies to:** AE terms (MedDRA), severity (CTCAE), phase, status · **Sources:** `SOURCES.md`

Same structural lesson as the sibling starters: a coded attribute is a **tuple** (verbatim/original
+ coded/normalized + dictionary + version), and you analyze **groupers**, not raw terms.

## Group on the normalized classification
- **AE term** → MedDRA **Preferred Term** → **System Organ Class (SOC)** (`dimensions/adverse_event.tql`,
  `terminology.meddra_soc`). Analyze by SOC/PT, never the free-text verbatim term.
- **Severity** → CTCAE grade 1-5 (`terminology.ctcae_grade`) — distinct from **seriousness**
  (`notes/safety.md`).
- **Phase / subject status** → CDISC controlled-terminology codelists (`terminology.trial_phase`,
  `subject_status`).
- **Con-meds** → WHODrug ATC (if modeled).

## Public vs licensed
| System | Status | Handling |
|---|---|---|
| CTCAE grade scale, CDISC CT phase/status codelists | public | shipped seeds |
| **MedDRA** (AE/medical-history SOC hierarchy) | **licensed (MSSO)** | structural; source from the customer's subscription |
| **WHODrug** (con-med coding) | licensed (UMC) | structural if modeled |

## Version is part of the citation
- **MedDRA is versioned (e.g. v27.0) and re-coded** between versions; an AE's SOC can move. **Name
  the MedDRA version** for any SOC-level safety number.
- CTCAE has versions (v5.0 current) too. A grade without its CTCAE version is a half-citation.
- The dictionary **up-versioning** mid-study is a planned event (like a code-system edition change in
  the healthcare starter) — pin the coding version with the data cut.
