# Governance — fail-closed rules for wealth & asset-management data

**Status:** Adopted (TEMPLATE — tune §0 + thresholds to YOUR regime) · **Owner:** Compliance +
Data Governance · **Enforced via:** `config/org_context.md`

Non-negotiable defaults. A deployment branch can tighten, never loosen, without a reviewed,
attributable decision. Client financial data is sensitive PII and the domain is regulated
(SEC / FINRA in the US; MiFID II in the EU) — the starter ships conservative.

## 0. Direct-identifier inventory (fill in per warehouse)

Inventory every identifier on day one and classify each into exactly one role:

| Identifier (typical columns) | Role | Rule |
|---|---|---|
| client/account/household IDs, SSN/tax_id | **JOIN KEY ONLY** | allowed in `ON`/`WHERE`/`GROUP BY`; **never** an output column, chart label, or log |
| client name, address, email, phone, DOB | **NEVER OUTPUT** | not needed for analytics; exclude from SELECT |
| account number | **NEVER OUTPUT** | aggregate to advisor/segment/household instead |
| advisor_id | internal key | OK in internal book reporting; not a client identifier |

Using an identifier as a join key ≠ outputting it. The surfaces join on client/account ids and
output none of them — only aggregates.

## 1. Small-cell suppression

Never report a cell whose **client/household count < `min_cell_size`**; show `<{n}` or suppress.

> **`min_cell_size` = 5** (starter default for wealth — books and segments are smaller than
> payer populations). Configure in `config/org_context.md`. Tighten freely; loosening needs
> Compliance sign-off. Applies to every count/AUM breakdown, including advisor × segment cuts.

## 2. Material non-public information (MNPI) & information barriers

Asset managers run **information barriers** ("Chinese walls") between functions (e.g. research,
trading, banking). The ontology must not become a side channel around them:
- Holdings, orders, and pipeline can be **MNPI**. Restrict holdings-level surfaces to entitled
  roles; default personas see aggregates, not position-level detail for restricted lists.
- Honor any **restricted/watch list** — exclude or gate securities on it before output.
- Cross-fund or cross-desk queries that would reveal another desk's positions are gated.

This is enforced by **persona + RBAC** (`ana.md`), not by the SQL alone — note which personas
may reach position grain.

## 3. Suitability, best-interest & fair dealing (SEC/FINRA, Reg BI)

Concentration, allocation, and performance surfaces feed suitability reviews. When a surface
informs a client-facing recommendation, it must name its definition and as-of date — a stale or
mis-benchmarked number is a compliance risk, not just a data-quality one (`return-definition.md`).

## 4. Performance-reporting standards (GIPS)

Composite/return reporting to clients should follow **GIPS** (time-weighted return, consistent
composites, disclosed methodology). The governed return surface defaults to TWR for this reason
(`return-definition.md`); don't substitute money-weighted in a client report without disclosure.

## 5. Operating constraints

- **Data residency / books-and-records** (SEC Rule 17a-4) — keep data in the contracted region;
  preserve auditability. No consumer cloud drives.
- **Audit** — every governed change is proposed → reviewed → approved → audited (like code).
- **Least privilege** — connector + persona scope is the enforcement layer; this repo is the
  definition layer.
