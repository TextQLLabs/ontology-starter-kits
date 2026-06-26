# Reserves — case, IBNR, incurred, ultimate

**Status:** Adopted · **Surface:** `reserve_position.tql`

"Incurred losses" has layers; conflating them mis-states profitability and solvency.

- **Paid** — cash out the door to date.
- **Case reserve** — the adjuster's estimate of remaining liability on **known, reported** claims.
- **Case-incurred = paid + case reserve.** What the claim system knows. ← *what this ontology computes.*
- **IBNR** (incurred but not reported) — actuarial estimate for claims that occurred but aren't yet
  in the system, plus development on known claims. **NOT in raw claims data** — it's a reserving
  study output. The reference model has no IBNR; case-incurred understates ultimate for recent
  accident periods.
- **Ultimate = case-incurred + IBNR.** The actuary's best estimate of final cost. Only available if
  the warehouse carries a reserving/actuarial output table.

## What the surface does and doesn't do
`reserve_position.tql` reports paid, case reserves, case-incurred, and reserve ratio (reserves /
incurred) from the **claim snapshot**. It is honest about being **case-incurred, not ultimate** —
when reporting recent periods, state that IBNR is excluded. If the customer has an actuarial
ultimate/IBNR table, add it as a backing and a surface; don't fabricate IBNR from raw claims.

Loss **development** (how incurred matures by accident year × age) is built from
`claim_transaction` (the payment/reserve ledger) — out of scope for v1 ratio surfaces.
