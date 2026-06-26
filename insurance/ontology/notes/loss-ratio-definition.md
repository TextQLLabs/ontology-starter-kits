# Loss ratio & combined ratio — the governed definition

**Status:** Adopted · **Surfaces:** `loss_ratio.tql`, `combined_ratio.tql`

The two headline P&C profitability metrics. Both are deceptively easy to compute wrong.

## Loss ratio = losses / earned premium
- **Numerator = INCURRED** losses (paid + case reserve), governed. Paid-only is exposed separately
  and **understates** immature periods (claims paid lag the loss). Never default to paid.
- **Denominator = EARNED** premium, never written (`notes/premium-definition.md`). Written/earned
  mismatch distorts the ratio in any growing or shrinking book.
- **Incurred here is case-incurred, not ultimate** — it excludes IBNR (an actuarial estimate not in
  raw claims). State that when reporting recent accident periods (`notes/reserve-definition.md`).

## Combined ratio = loss ratio + expense ratio
= (incurred losses + underwriting expenses) / earned premium. **< 100% = underwriting profit;
> 100% = underwriting loss** (the carrier may still profit overall via investment income).
Expenses here = commission + underwriting expense from the premium fact.

## Accident year vs. calendar year (name which)
- **Accident year**: losses grouped by `loss_date` (when the loss occurred), matched to premium
  earned in that year. The actuarial standard for profitability — the surfaces default to this
  (claims filtered by `loss_date`).
- **Calendar year**: all transactions booked in the period regardless of accident date — includes
  prior-year reserve development. Different number; name it if you switch.

A loss ratio without "incurred / earned / accident-year, LOB X" stated is unfooted — say the basis.
