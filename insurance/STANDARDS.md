# Standards this ontology stands on

Aligned to the established insurance data and reporting standards so it's credible to a carrier's
data team and portable across policy-admin / claims systems. The entity spine is a
least-common-denominator you can map any of them onto.

## Data & reporting standards
- **ACORD** — the insurance industry's data + messaging standard (forms, the ACORD Reference
  Architecture / data model). Map: Policy→policy, Party→policyholder, Coverage→coverage,
  Claim→claim. Use ACORD terms when aligning with a carrier's enterprise data model or EDI feeds.
- **NAIC annual statement** — statutory reporting; the **line-of-business** taxonomy and the
  loss/expense ratio definitions trace here (`reference/terminology/naic_lob.csv`,
  `notes/loss-ratio-definition.md`).
- **FIBO** (EDM Council / OMG) — covers insurance contracts/parties; an enterprise-ontology mapping
  target shared with the sibling FinServ starters.
- **ISO (Insurance Services Office)** — statistical plans, peril/cause-of-loss codes, rating
  territories. **Licensed** — modeled structurally (`LICENSING.md`).
- **Statutory accounting (SAP) / GAAP** — written-vs-earned premium and reserve concepts follow
  these (`notes/premium-definition.md`, `notes/reserve-definition.md`).

## Why this matters
Underwriters, actuaries, and claims/finance teams think in **ratios and classifications** (loss
ratio, combined ratio, frequency/severity, line of business, peril), not raw policies or tables.
Anchoring to these standards lets us say "this maps to ACORD / NAIC" and reuse public classification.

## Convergence with the sibling starters
Shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`, governance
template, `ana.md`) with the Healthcare, Banking & Payments, and Wealth & Asset Management starters.
Same three structural patterns recur:
1. **A code is a tuple** (original + normalized + system + version) — `notes/coding-tuple.md`.
2. **Identity is resolved, not assumed** (party/household/EMPI) — `notes/identity-resolution.md`.
3. **Classification is externalized** (NAIC/peril seeds, not hard-coded) — `notes/terminology-join-pattern.md`.
The claims modeling (paid/reserve/incurred, frequency/severity) is a close cousin of the healthcare
claims spine.

## Sources & citations
Full provenance — every standard above with a stable URL and access date — is in **`SOURCES.md`**.
Cite from there, not from memory.
