# Gross-to-net — the pharma revenue distinction

**Status:** Adopted · **Surfaces:** `gross_to_net.tql`, `sales_revenue.tql`

The single most important revenue concept in pharma, and the easiest to get wrong.

- **Gross sales (WAC)** — list-price × units. The headline, but **not** money the manufacturer keeps.
- **Gross-to-net deductions** — rebates (PBM/payer), chargebacks, 340B discounts, Medicaid rebates,
  copay assistance, returns, fees. Large and channel-specific.
- **Net sales** — gross − GTN deductions. **The real revenue.**
- **GTN erosion** = 1 − net/gross. Routinely **40–70%** in rebate-heavy classes (e.g. diabetes,
  immunology). Reporting gross as "revenue" overstates economics by 2–3× in those classes.

## Rules
- **Net is governed for revenue.** Gross is exposed alongside it (`sales_revenue.tql` returns both),
  never as a standalone "revenue" number. `gross_to_net.tql` surfaces the erosion explicitly.
- **GTN is channel-specific.** Medicaid/340B erode far more than cash/commercial; a blended GTN hides
  the mix. Cut by channel when the question is about profitability.
- **Accrual vs realized.** Booked net sales use *accrued* rebate estimates; true-ups lag. For a point
  estimate, note whether the figure is accrual-based (it usually is).
- **Name the basis.** "$X in sales" must say gross or net; they differ by more than half in some classes.
