# Governance — fail-closed rules for real-estate / property-management data

**Status:** Adopted (TEMPLATE — tune §0 + thresholds to YOUR regime) · **Owner:** Compliance +
Data Governance · **Enforced via:** `config/org_context.md`

Non-negotiable defaults. A deployment branch can tighten, never loosen, without a reviewed,
attributable decision. Leasing, screening, and pricing analysis is **Fair Housing Act regulated**
(plus state/local fair-housing law and, for residential screening, FCRA); residential tenant data
carries PII (name, SSN). The starter ships conservative.

## 0. Direct-identifier inventory (fill in per warehouse)
| Identifier (typical columns) | Role | Rule |
|---|---|---|
| `tenant_id`, `lease_id`, `unit_id`, `property_id`, `owner_id` | **JOIN KEY ONLY** | allowed in `ON`/`WHERE`/`GROUP BY`; never an output column, chart, or log |
| tenant name, SSN (residential applicant/tenant), DOB | **NEVER OUTPUT** | exclude from SELECT; SSN/DOB only for internal match/age math, never displayed |
| tenant address / unit-level street address, contact (phone, email) | **AGGREGATE ONLY** | roll to property/market; a single unit address re-identifies a household |
| protected-class attributes & close proxies (race, color, national origin, religion, sex, familial status, disability — and proxies: source of income, ZIP-as-proxy, age) | **NEVER ANALYZE** | not an output, grouping, filter, or model feature — see §2 |

Using an identifier as a join key ≠ outputting it. Surfaces join on these and output none.

## 1. Small-cell suppression
Never report a cell whose tenant/unit/lease count < `min_cell_size`; show `<{n}` or suppress.
> **`min_cell_size` = 5** (starter default). Configure in `config/org_context.md`. Tighten freely;
> loosening needs Compliance sign-off. Applies to every count/ratio breakdown — property × unit_type
> × segment, or a small-property rent roll, can re-identify an individual household.

## 2. Fair housing & disparate impact (the real-estate-specific one)
Leasing, tenant screening, pricing, renewal, and marketing are regulated under the **Fair Housing
Act** (and many stricter state/local laws). When a surface informs leasing, pricing, screening, or
renewal decisions:
- **never** group, filter, score, or model on a protected class or a close proxy (source of income,
  ZIP-as-proxy, familial-status signals, age, disability/accommodation status);
- watch **disparate-impact proxies** — a facially neutral cut (e.g. screening-denial rate by
  property where property correlates with protected class) can be a proxy; aggregate to a level that
  cannot re-identify a protected group and apply `min_cell_size` on the **cross-product** of
  grouping dimensions;
- **no steering** — do not produce analysis that routes prospects toward/away from properties or
  units on any protected basis;
- flag that leasing/pricing/screening use is subject to fair-housing and (for screening) FCRA
  adverse-action rules.

## 3. Residential vs. commercial scope
Fair-housing protections attach to **residential** (multifamily, single-family) tenants. Commercial
leasing (office/retail/industrial) is not fair-housing regulated, but commercial tenant financials
and lease terms are often confidential/contractual. Scope §2 to residential
(`tenant.tenant_type = 'residential'`, `property.property_type` in the residential sector); keep
commercial tenant terms persona-gated.

## 4. Owner / fund segregation (multi-owner managers)
A property manager operating on behalf of many owners/funds (`owner.owner_id`, `owner.fund`,
`owner.sponsor`) must **not** let one owner see another owner's properties, rents, NOI, or tenants.
Owner is a hard partition, not a convenience filter: default every surface to the requesting
persona's entitled `owner_id` set (`property.owner_id`), and treat cross-owner aggregates as a
privileged, separately entitled view. This is the real-estate analog of carrier MNPI segregation.

## 5. Material non-public information (public REITs / funds)
Property-level NOI, occupancy, large-tenant exposure, acquisition/disposition, and valuation data
can be MNPI for a public REIT or fund. Restrict property-level financial and disposition surfaces to
entitled roles (`ana.md`); default personas see aggregates.

## 6. Operating constraints
- **Fair housing / FCRA / state law**: preserve auditability of any leasing/pricing/screening
  analysis; market-conduct exposure is real.
- **Data residency**: keep data in the contracted region.
- **Audit**: every governed change is proposed → reviewed → approved → audited (like code).
