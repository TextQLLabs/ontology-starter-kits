# NOI — the governed definition

**Status:** Adopted · **Surfaces:** `noi.tql`, `operating_expense_ratio.tql`

Net operating income is *the* real-estate profitability metric (it drives valuation via cap rate),
and it is deceptively easy to compute wrong by pulling the wrong lines or the wrong grain.

## NOI = (rental income + other income) − operating expense

- **Source = `property_financial`, the monthly property P&L.** One row per property per month, with
  `rental_income`, `other_income`, `operating_expense`. The surfaces sum the series over the window
  and join to `property` for filtering. NOI margin = NOI / total income; the opex ratio is its
  complement (`opex_ratio + noi_margin ≈ 1`).
- **Included income:** `rental_income` (base + recoverable rental revenue recognized/accrued) plus
  `other_income` (parking, fees, ancillary).
- **Included expense:** `operating_expense` — property opex: taxes, insurance, utilities, R&M,
  management fee.
- **EXCLUDED (below-the-line), by definition:** debt service, capital expenditure (capex),
  depreciation/amortization, and income tax. NOI is the *property-level operating result* before
  financing and capital structure — that is what makes it comparable across assets and the input to
  a cap-rate valuation.

A reported NOI without "from the property P&L, opex excludes debt/capex/depreciation/tax, for
period X" stated is unfooted — say the basis.

## Rejected alternatives (and why)

- **Summing the lease ledger to get income** — wrong grain and wrong concept. `lease_ledger` is
  billing/cash by charge type, not recognized P&L income, and it carries no expense lines. Using it
  for NOI conflates collections with operating results (`notes/grain.md`,
  `notes/collections.md`). The ledger answers *cash*; `property_financial` answers
  *operating performance*.
- **Summing `lease.monthly_rent` as the income line** — that is the *contractual rent roll*
  (`rent_roll.tql`), a forward-looking recurring base, not recognized income with recoveries and
  ancillary revenue. Different number, different question.
- **Including debt service / capex in expense** — produces a levered, post-capital figure (closer to
  cash flow after financing), not NOI. Those belong below the NOI line. Keeping them out is the
  governed choice precisely so NOI stays capital-structure-neutral and valuation-comparable.
- **Net-of-recovery vs. gross presentation** — for NNN leases, recoverable opex (CAM, tax,
  insurance, utility) is largely billed back to tenants. The reference model recognizes recovery
  revenue inside `rental_income`/`other_income` and the full cost inside `operating_expense`
  (gross), so NOI is correct either way; just don't *also* net the recovery out of expense or you
  double-count. The `charge_type` `is_recoverable` flag (`reference/terminology/charge_type.csv`)
  documents which charges are recoveries — confirm your P&L's recovery treatment on re-point.

## On re-point
Confirm `property_financial` carries recognized P&L lines (not a billing extract), that
`operating_expense` truly excludes debt/capex/depreciation/tax, and the period grain is monthly per
property. If opex is stored by GL account rather than a single `operating_expense` column, map the
operating accounts (and exclude the below-the-line ones) before summing — dry-run to confirm.
