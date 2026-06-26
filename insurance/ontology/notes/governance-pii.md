# Governance — fail-closed rules for insurance data

**Status:** Adopted (TEMPLATE — tune §0 + thresholds to YOUR regime) · **Owner:** Compliance +
Data Governance · **Enforced via:** `config/org_context.md`

Non-negotiable defaults. A deployment branch can tighten, never loosen, without a reviewed,
attributable decision. Insurance is state-regulated (NAIC model laws / state DOIs); life & health
carries medical PII. The starter ships conservative.

## 0. Direct-identifier inventory (fill in per warehouse)
| Identifier (typical columns) | Role | Rule |
|---|---|---|
| policyholder/policy/claim IDs, SSN, EIN, driver's-license, VIN | **JOIN KEY ONLY** | allowed in `ON`/`WHERE`/`GROUP BY`; never an output column, chart, or log |
| insured name, address, phone, email, DOB | **NEVER OUTPUT** | exclude from SELECT; DOB only for internal age math |
| claimant medical detail (injury, diagnosis) | **SENSITIVE** | gate to entitled personas; aggregate only (life/health/WC) |
| garaging/property address, ZIP | **AGGREGATE ONLY** | roll to territory/region; small geos re-identify |

Using an identifier as a join key ≠ outputting it. Surfaces join on these and output none.

## 1. Small-cell suppression
Never report a cell whose policy/claimant count < `min_cell_size`; show `<{n}` or suppress.
> **`min_cell_size` = 5** (starter default). Configure in `config/org_context.md`. Tighten freely;
> loosening needs Compliance sign-off. Applies to every count/ratio breakdown (LOB × state × peril
> can re-identify a claimant).

## 2. Fair pricing & unfair discrimination (the insurance-specific one)
Rating and loss analysis by **geography and protected characteristics** is regulated — unfair
discrimination / redlining rules vary by state, and several states restrict using credit, ZIP, or
proxies in rating. When a surface informs pricing/underwriting:
- aggregate geography to the coarsest level that answers the question (territory/region, not address),
- apply `min_cell_size` on the **cross-product** of grouping dimensions,
- never expose protected-class or close-proxy breakdowns at member level,
- flag that rate/underwriting use is subject to filed-rate and state DOI rules.

## 3. Medical & sensitive claim data (life / health / WC / liability injury)
Injury, diagnosis, and treatment detail on claims is sensitive (and HIPAA-adjacent for health/WC).
Gate member-level access by persona; aggregate strictly. Do not surface claimant medical narrative.

## 4. Material non-public information (public carriers)
Reserve adequacy, large-loss, and cat-exposure data can be MNPI for a public insurer. Restrict
reserve/large-loss surfaces to entitled roles (`ana.md`); default personas see aggregates.

## 5. Operating constraints
- **NAIC / state DOI**: market-conduct and data-retention rules apply; preserve auditability.
- **Data residency**: keep data in the contracted region.
- **Audit**: every governed change is proposed → reviewed → approved → audited (like code).
