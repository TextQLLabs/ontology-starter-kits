# Glossary — canonical wealth & asset-management terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit the *Your definition* column
to your firm's reality and keep the structure. The durable asset is the **pattern**: one term →
one governed definition → one place it resolves. Sub-vertical variance noted (wealth/retail vs.
institutional asset management vs. brokerage).

| Term | Starter definition | Resolves via | Variance to check |
|---|---|---|---|
| **Client** | A covered investor or institutional relationship; grain `client_id`. Distinct from *household* (relationship group) and *account* (portfolio). | `relations/client.tql` | Retail: households matter (joint/trust). Institutional: one client = one entity, no household. |
| **Household / relationship** | Group of clients/accounts managed as one relationship; the unit AUM and segmentation report on. | `relations/client.tql` · `notes/identity-resolution.md` | Multi-custodian firms must resolve households across custodians before counting. |
| **Account / portfolio** | An investment account with a mandate; grain `account_id`. | `relations/account.tql` | "Account" (custody) vs "portfolio" (mandate) may be 1:1 or 1:many. |
| **AUM** | Assets under management = market value of managed portfolios at a valuation date. | `aum.tql` · `notes/aum-definition.md` | AUM vs AUA (administration, not managed) vs AUS (supervision). Decide what counts. |
| **Net flows / net new money** | Client contributions − withdrawals; **excludes** market movement. The organic-growth KPI. | `net_flows.tql` | Reclassifications/transfers in-kind may or may not count — decide. |
| **Return** | **Time-weighted** by default (manager skill, GIPS); money-weighted exposed separately. | `time_weighted_return.tql` · `notes/return-definition.md` | Gross vs net of fees; composite vs single-account. Name which. |
| **Active return / alpha** | Portfolio return − benchmark return over the same window. | `benchmark_relative_return.tql` | Benchmark must match the mandate; gross vs net. |
| **Asset class** | Top-level instrument grouping (equity / fixed income / cash / alternatives / real assets). | `dimensions/asset_class.tql` | Firms differ on where alts/real-assets sit; multi-asset sleeves. |
| **Concentration** | A holding's weight in its portfolio above a threshold (single-position or single-issuer). | `concentration_risk.tql` · `notes/concentration-definition.md` | Look-through (a fund's underlying issuers) vs. top-level only. |
| **Effective fee rate** | Fee revenue / average AUM, in bps. | `effective_fee_rate.tql` · `notes/fee-definition.md` | Recurring vs performance fees; gross vs net of rebates. |
| **Advisor / PM** | The person attributed the book; `advisor_id`. | `relations/advisor.tql` | Advisor (retail) vs portfolio manager (institutional); team vs individual attribution. |
| **Security identifier** | The instrument key — original (ticker) + normalized (FIGI) + system + version. | `notes/coding-tuple.md` | CUSIP/ISIN licensed; FIGI public. Join on the normalized id. |

## How to override
1. Edit the row (or add one) with your firm's definition; long-form reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge. Ana picks it up on the next read.
