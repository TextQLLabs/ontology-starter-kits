# Governance — fail-closed rules for biopharma commercial data

**Status:** Adopted (TEMPLATE — tune §0 + thresholds to YOUR regime) · **Owner:** Compliance +
Data Governance · **Enforced via:** `config/org_context.md`

Non-negotiable defaults. Biopharma commercial data carries HCP-level identifiers, competitively
sensitive licensed Rx data, and is subject to several regulations. Tighten freely; loosen only by
reviewed, attributable decision.

## 0. Direct-identifier inventory (fill in per warehouse)
| Identifier (typical columns) | Role | Rule |
|---|---|---|
| HCP `npi`, name, DEA, address | **JOIN KEY ONLY** | allowed in `ON`/`WHERE`/`GROUP BY`; never an output column, chart, or log |
| `hcp_id`, `rep_id`, prescriber license # | join key | internal keys; not surfaced as labels |
| patient identifiers (RWE) | **JOIN KEY ONLY** | RWE reuses healthcare-claims governance — HIPAA (see sibling healthcare starter) |

Using an identifier as a join key ≠ outputting it. Surfaces aggregate to product/territory/segment.

## 1. Small-cell suppression
Never report an HCP/patient count < `min_cell_size`; show `<{n}` or suppress.
> **`min_cell_size` = 5** (starter default). Configure in `config/org_context.md`. Applies to HCP
> counts, prescriber-level cuts, and any patient-level RWE output (where 11 is the HIPAA-aligned default).

## 2. HCP-level prescribing data (competitively sensitive + privacy)
Prescriber-level Rx/decile data is **licensed and sensitive**. Default personas see aggregates
(territory/segment/decile-band), not named-prescriber Rx. Prescriber-level detail is gated to
entitled field/analytics roles (`ana.md`). Honor the data vendor's contractual use restrictions.

## 3. Sample accountability (PDMA)
Drug-sample distribution is federally regulated (Prescription Drug Marketing Act). Sample surfaces
(`sample_to_script`) report aggregates; reconciliation/diversion analysis is a compliance function,
not open analytics. Don't expose individual-HCP sample histories outside that function.

## 4. Aggregate spend on HCPs (Sunshine Act / Open Payments)
Payments and transfers of value to HCPs are federally reportable. Any spend-on-HCP analysis must
align with Open Payments reporting and is gated; do not surface individual HCP payment detail in
general analytics.

## 5. Promotional compliance (fair balance / anti-kickback)
Commercial analytics must not become a tool to target prescribing in ways that violate anti-kickback
/ off-label promotion rules. Keep call/targeting analytics descriptive; flag that promotional use is
subject to medical/legal/regulatory (MLR) review.

## 6. RWE / patient data
Real-world-evidence surfaces (patient outcomes, adherence) reuse the **healthcare-claims governance**
(HIPAA minimum-necessary, <11 suppression, sensitive-condition gating) — see the sibling healthcare
starter's `governance-phi.md`. Patient identifiers are join keys only.
