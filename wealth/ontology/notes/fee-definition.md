# Effective fee rate — definition

**Status:** Adopted · **Surface:** `effective_fee_rate.tql`

Realized fee yield = **fee revenue over a window / average AUM over the window × 10,000**, in bps.
The revenue-quality metric: what the book actually earns per dollar managed.

## Decisions to pin
- **Numerator scope.** `fee_type` filters to recurring (`advisory`/`management`) for a clean
  **run-rate**, or all-in for **realized** yield. Performance fees are lumpy (crystallize at
  period end) — including one quarter's perf fee and annualizing overstates the run-rate. Default
  is all fee types; set `fee_type` to isolate.
- **Denominator.** Average AUM over the **same** window (not point-in-time) — billing is on
  average balances. Uses the `average_12m`-style mean of period-end book totals (`aum.tql`).
- **Annualization.** bps is period-specific; if the window ≠ 1 year, annualize before comparing
  across periods. The surface returns the window figure — annualize in the report and say so.
- **Gross vs net.** Decide whether rebates, fee waivers, and third-party splits are netted. A
  gross headline overstates firm economics.
