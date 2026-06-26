# Leasing: renewals & expirations

The decision record behind `renewal_rate.tql` and `lease_expirations.tql`. Both surfaces
read the `lease` grain (1 row / lease — see [grain.md](grain.md)); neither touches the ledger.

## Renewal rate (retention)

**Governed definition.** Of the leases that *came up for renewal* in the window, the share
that renewed:

```
renewal_rate = renewed leases / leases up for renewal in the window
```

- **The window is keyed on `lease.end_date`** — a lease is "up for renewal" when its term ends
  in `[window_start, window_end]`. We count only leases whose `renewal_status` is a real renewal
  *outcome* (`renewed`, `non_renewed`, `month_to_month`); leases still mid-term (no outcome yet)
  are excluded from the denominator so the rate isn't diluted by leases that never had the chance
  to renew.
- **`basis` switches the weighting.** `basis="lease"` (default) counts leases — the headcount
  retention number. `basis="rent"` weights by `monthly_rent` — **dollar retention**, which is the
  number asset managers actually care about (losing one big anchor tenant ≠ losing one studio).
  Report both when they diverge; a high lease-count renewal with low dollar retention means you
  kept the small leases and lost the valuable ones.
- **`month_to_month` is its own outcome**, not a renewal and not a move-out. Decide per portfolio
  whether MTM counts as retained — the governed surface treats it as *not renewed* (only
  `renewal_status = 'renewed'` is in the numerator). If your operators treat MTM as retained,
  that's a one-line change to record here, not a silent reinterpretation.

### The big modeling fork: outcome flag vs. successor lease
This kit assumes renewal is captured as a **`renewal_status` column on the lease**. Many systems
(Yardi, MRI, RealPage) instead model a renewal as a **new successor lease** linked to the prior
one (a `prior_lease_id` / lease-version chain). If that's your shape, `renewal_rate` must be
rebuilt as "leases whose tenant+unit has a successor lease starting at/after end_date" rather than
a flag lookup — a different query, same definition. Confirm which world you're in during the dry
run ([../../validation/dry-run-prompt.md](../../validation/dry-run-prompt.md)) before trusting the
number; this is the most common reason a renewal rate is quietly wrong.

## Lease expirations (rollover exposure)

**Governed definition.** Count and rent of **active** leases whose term ends in the window:

```
expiring_leases       = COUNT(active leases with end_date in window)
expiring_monthly_rent = SUM(monthly_rent of those leases)
expiring_annual_rent  = expiring_monthly_rent * 12
```

This is the **re-leasing / rollover risk** view — "how much of our income is up for grabs next
year." Two disciplines:

- **`status = 'active'` only.** Already-expired or terminated leases aren't *exposure*; they've
  already rolled. Including them double-counts churn you've already absorbed.
- **Expirations ⊆ in-force.** Every expiring lease is, by construction, a subset of the current
  rent roll ([occupancy-rent.md](occupancy-rent.md)). If `expiring_monthly_rent` ever exceeds the
  rent roll, the status filter or the window is wrong.

`property_type` is an optional filter (joins `property` only when supplied — the param-vs-backing
discipline in [grain.md](grain.md) keeps the join out of the FROM clause when unused).

## Why these live together
Renewal rate is *backward*-looking (what happened to leases that already expired); lease
expirations are *forward*-looking (what's about to expire). Read together they're the leasing
team's core planning pair: "we renewed X% of last year's roll, and here's next year's roll to go
get." Keep their windows explicit and distinct — a renewal rate over 2024 expirations and an
exposure view over 2025 expirations is the normal, correct pairing.
