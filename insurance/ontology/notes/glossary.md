# Glossary — canonical insurance terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit *Your definition* to your
carrier's reality and keep the structure. The durable asset is the pattern: one term → one governed
definition → one place it resolves. P&C-leaning; life/health variance noted.

| Term | Starter definition | Resolves via | Variance to check |
|---|---|---|---|
| **Policy** | A contract; grain `policy_id`. | `relations/policy.tql` | Life: policy ≈ contract on a life; P&C: term policy renewing annually. |
| **Policyholder / insured** | The covered party; grain `policyholder_id`. Resolve multi-policy insureds to a party. | `relations/policyholder.tql` · `notes/identity-resolution.md` | Named vs additional insured; commercial = entity. |
| **Coverage** | A peril/limit line on a policy (many per policy). | `relations/coverage.tql` | Mono-line vs package; sub-limits. |
| **Written premium** | Booked at inception for the term. Growth measure. | `notes/premium-definition.md` | Gross vs net of reinsurance; endorsements. |
| **Earned premium** | Recognized pro-rata over the term. **Ratio denominator.** | `earned_premium.tql` · `notes/premium-definition.md` | Earning pattern (pro-rata vs non-uniform for warranty/cat). |
| **Loss ratio** | Incurred losses / earned premium (governed = incurred, accident-year). | `loss_ratio.tql` · `notes/loss-ratio-definition.md` | Accident vs calendar year; gross vs net; w/ or w/o LAE. |
| **Combined ratio** | Loss ratio + expense ratio. <100% = u/w profit. | `combined_ratio.tql` | Net vs gross; LAE & ULAE treatment. |
| **Incurred / case reserve / IBNR / ultimate** | paid+case = case-incurred (what we compute); IBNR + ultimate are actuarial, not in raw claims. | `reserve_position.tql` · `notes/reserve-definition.md` | Whether an actuarial ultimate table exists. |
| **Frequency / severity** | Claims per exposure / avg incurred per claim. | `claim_frequency.tql` · `claim_severity.tql` · `notes/frequency-severity.md` | Exposure base (PIF vs earned car-years). |
| **Retention / persistency** | Renewed / up-for-renewal. | `retention_rate.tql` | Policy vs premium retention; renewal-as-flag vs successor-policy link. |
| **Policies in force (PIF)** | Active policies covering the horizon date. | `policies_in_force.tql` | In-force definition (bound vs issued vs paid). |
| **Line of business** | NAIC major line rollup of a granular LOB. | `dimensions/line_of_business.tql` | Carrier-specific product taxonomies; ISO lines. |
| **Peril / cause of loss** | Cause grouped to a peril group + cat flag. | `dimensions/peril.tql` · `notes/coding-tuple.md` | ISO codes (licensed); cat tagging (PCS). |

## How to override
1. Edit the row (or add one) with your carrier's definition; reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge.
