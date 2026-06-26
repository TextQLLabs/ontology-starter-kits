# Standards this ontology stands on

Aligned to the established life-sciences data standards so it's credible to a commercial-analytics
team and portable across systems. The entity spine is a least-common-denominator you can map onto.

## Data & reference standards
- **NDC** (FDA National Drug Code) — product/package identity. Public. → `terminology.ndc`.
- **RxNorm** (NLM) — normalized drug naming; molecule/ingredient linkage. Public.
- **ATC / WHO-DDD** (WHO) — anatomical-therapeutic-chemical drug classification. Level-1 structure
  public (`terminology.atc`); full classification WHO-licensed (`LICENSING.md`).
- **NUCC provider taxonomy** — HCP specialty grouping. Public (shared with the healthcare starter).
- **IDMP** (ISO 11615/11616/…) — Identification of Medicinal Products; the global regulatory product
  data standard. Mapping target for product master alignment.
- **OMOP CDM** (OHDSI) — the common data model for **RWE** patient outcomes; the RWE extension maps
  here (and to the healthcare-claims starter).
- **Open Payments / Sunshine Act** — the federal standard for reporting transfers of value to HCPs
  (governs HCP-spend analysis — `notes/governance-hcp-pii.md` §4).

## Why this matters
Commercial, market-access, and field teams think in **metrics and classifications** (TRx/NBRx,
share, decile, gross-to-net, therapeutic area), not raw products or tables. Anchoring to these
standards lets us reuse public classification and align to the customer's licensed Rx/ID feeds.

## Convergence with the sibling starters
Shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`, governance
template, `ana.md`) with the Healthcare, Banking & Payments, Wealth, and Insurance starters. Same
three structural patterns recur:
1. **A code is a tuple** (original + normalized + system + version) — `notes/coding-tuple.md`.
2. **Identity is resolved, not assumed** (HCP master / vendor-id crosswalk) — `notes/identity-resolution.md`.
3. **Classification is externalized** (ATC/NDC/specialty seeds, not hard-coded) — `notes/terminology-join-pattern.md`.
The **RWE** extension reuses the healthcare-claims spine directly (OMOP/claims), rather than
duplicating it — the "expand healthcare beyond payer/provider" line drawn deliberately.

## Sources & citations
Full provenance — every standard above with a stable URL — is in **`SOURCES.md`**. Cite from there.
