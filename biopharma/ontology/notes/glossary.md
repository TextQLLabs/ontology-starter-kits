# Glossary — canonical biopharma commercial terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit *Your definition* to your org's
reality and keep the structure. One term → one governed definition → one place it resolves.

| Term | Starter definition | Resolves via | Variance to check |
|---|---|---|---|
| **TRx / NRx / NBRx** | total / new / new-to-brand prescriptions. | `rx_volume.tql` · `notes/rx-metrics.md` | Vendor projection method; scripts vs standard units. |
| **Market / basket** | the competing product set for share (`market_id`). | `relations/product.tql` · `market_share.tql` | Basket definition is a governed business call. |
| **Market share** | own volume / market volume within the basket. | `market_share.tql` | TRx vs NBRx share; basket scope. |
| **Decile** | 1–10 prescribing-volume rank in the market (10 = top). | `dimensions/hcp.tql` · `notes/targeting.md` | Market used to rank; refresh cadence. |
| **Reach / frequency** | % of targets called / avg calls per reached HCP. | `reach_frequency.tql` | Target-list definition; call vs detail. |
| **Gross / net sales** | list-price (WAC) vs after gross-to-net deductions. | `sales_revenue.tql` · `notes/gross-to-net.md` | Accrual vs realized; channel mix. |
| **Gross-to-net (GTN)** | 1 − net/gross; rebate/discount erosion. | `gross_to_net.tql` | By-channel (Medicaid/340B erode most). |
| **Formulary access** | % of covered lives with favorable coverage. | `formulary_access.tql` | Tier definition; lives source; channel. |
| **HCP / HCO** | prescriber / organization (account). | `relations/hcp.tql` · `relations/hco.tql` · `notes/identity-resolution.md` | NPI vs vendor id; affiliation many-to-many. |
| **Sample-to-script** | sample units / NRx. | `sample_to_script.tql` | PDMA compliance scope. |
| **RWE** | real-world evidence (patient outcomes from claims/EHR). | *extension* — reuse the healthcare-claims spine | A distinct build; HIPAA governance applies. |

## Scope note
This starter is **biopharma commercial + RWE**, *not* clinical-trials/R&D (CDISC SDTM/ADaM),
genomics/lab, or medtech device telemetry — those are separate future siblings (the same
don't-over-broaden lesson as payer-vs-pharma in healthcare). RWE patient-outcome surfaces reuse the
healthcare-claims starter rather than duplicating it.

## How to override
1. Edit the row (or add one) with your org's definition; reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge.
