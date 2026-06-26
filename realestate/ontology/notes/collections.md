# Collections & delinquency — the governed definition

**Status:** Adopted · **Surfaces:** `collections_rate.tql`, `delinquency_rate.tql`

The cash-efficiency and arrears metrics, both built from `lease_ledger` (1 row / lease / period /
charge — `notes/grain.md`). The recurring trap is conflating *billed* with *collected* and
forgetting that the ledger mixes charge types.

## Collections rate = collected / billed over the window

- **Source = `lease_ledger`.** `collections_rate.tql` = `SUM(amount_paid) / SUM(amount_billed)` over
  `period_month` in the window.
- **Billed (`amount_billed`)** = what was charged. **Collected (`amount_paid`)** = what was paid
  against that charge. They are different columns and different concepts — "rent collected" is
  `amount_paid`, not `amount_billed`, and neither is the contractual rent roll
  (`notes/occupancy-rent.md`).

## Delinquency rate = past-due unpaid balance / billed, as of the reporting date

- **Source = `lease_ledger` + `analysis_end_date`.** `delinquency_rate.tql` =
  `SUM(amount_billed − amount_paid WHERE due_date < analysis_end_date) / SUM(amount_billed)`.
- **Outstanding** = `amount_billed − amount_paid` (the `outstanding` predicate in
  `relations/ledger.tql`). **Delinquent** = outstanding *and* past `due_date` as of the reporting
  date. A charge not yet due is outstanding but not delinquent.

A reported collections/delinquency number without "which charge types, billed-vs-collected, as-of
date" stated is unfooted.

## Rejected / alternative definitions (name which you mean)

- **Charge-type scope.** The shipped surfaces sum **all** charge types (rent, CAM, utility, parking,
  fee). Many operators report **rent collections** specifically — scope to
  `charge_type = 'rent'` (or `grouping = 'base_rent'` via the `charge_type` seed) for that. CAM and
  recovery true-ups have very different payment patterns than base rent, so an all-charges
  collections rate and a rent-only rate are different numbers; say which. (The recoverable groupings
  live in `reference/terminology/charge_type.csv` — `notes/terminology-join-pattern.md`.)
- **Billed-as-denominator vs. scheduled/expected charges** — the governed denominator is *billed*
  (`amount_billed`). If a unit should have been billed but wasn't (a billing gap), billed-based
  collections won't catch it; an "expected charges" denominator from the rent roll would. The
  reference model uses billed; flag the gap risk if asked about under-billing.
- **Delinquency as a point-in-time balance vs. a flow.** The governed delinquency is the *past-due
  outstanding balance* as of the reporting date over billed. An alternative is a *flow* (share of a
  period's billings unpaid by due date). Different framings; the surface computes the balance ratio.
- **Aging buckets.** The shipped delinquency is a single past-due figure. Operators usually want
  **aging** (current / 1–30 / 31–60 / 61–90 / 90+ past due). That is `due_date` bucketed against
  `analysis_end_date` — a natural extension, not in v1. When asked for "aging," build the buckets
  from `due_date`; don't present the single past-due ratio as if it were aged.
- **Write-offs / concessions** — collected excludes amounts written off or concession-credited
  unless the ledger posts a credit row. Confirm how write-offs and concessions are represented
  (negative charge? separate type? status?) on re-point, or delinquency will look permanently high
  for amounts that were forgiven.

## On re-point
Verify `charge_type` domain and which map to base rent vs. recoverable vs. other income; confirm
`due_date` is populated (required for delinquency); confirm whether `amount_paid` is allocated per
charge or at the lease/period level; and confirm write-off/concession representation.
