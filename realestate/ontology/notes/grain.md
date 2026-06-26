# Grain — property vs. unit vs. lease vs. ledger vs. financial vs. work order

**Status:** Adopted · **Read before any rent, occupancy, NOI, or collections count**

Real-estate data has several grains that fan out into each other; joining across them without care
multiplies counts and double-states revenue. This is the central trap of the vertical — the analog
of the insurance policy/coverage/claim fan-out and the healthcare claim header/line trap.

| Backing (`schema.tql`) | Grain | Count / sum this for… |
|---|---|---|
| `property` | 1 / property | property counts, sqft, portfolio rollups — the asset |
| `unit` | 1 / leasable unit (many per property) | physical occupancy, availability, down units — NOT property counts |
| `lease` | 1 / lease (one in force per occupied unit) | rent roll, expirations, renewals, retention |
| `tenant` | 1 / tenant | segmentation only — NEVER the grain for occupancy (units are) |
| `lease_ledger` | 1 / lease / period_month / charge_type | collections, delinquency, aging — NOT "rent" |
| `property_financial` | 1 / property / month | NOI, total income, operating-expense ratio (the P&L series) |
| `work_order` | 1 / maintenance work order | resolution time, maintenance cost, open backlog |

## The traps

- **Double-counting rent across ledger rows.** `lease_ledger` is one row per lease *per month per
  charge type* (rent, cam, utility, parking, fee). Summing `amount_billed` and calling it "rent"
  silently includes CAM, utilities, parking, and fees, and sums every month in the window. For the
  *in-place recurring rent* use `rent_roll.tql` (contractual `lease.monthly_rent` for leases in
  force at the reporting date), not a ledger sum. The ledger is for *cash* questions (billed vs
  collected), scoped by `charge_type` (`notes/collections.md`).

- **Joining `unit` to count properties** multiplies a property by its unit count. Anchor on
  `property` for property/sqft counts; use `unit` only for occupancy and availability.

- **Occupancy as point-in-time unit status vs. period-average.** `unit.status`
  (`occupied`/`vacant`/`down`) is a *snapshot* — it answers "occupied right now," and that is what
  `occupancy_rate.tql` computes. It is NOT a period-average (average daily occupancy over a month/
  quarter), which requires a unit-day or move-in/move-out event series the reference model does not
  carry. Down units are excluded from the denominator (`is_rentable`). Name which you mean
  (`notes/occupancy-rent.md`).

- **NOI built from `property_financial`, never summed from the ledger.** NOI is
  (rental_income + other_income) − operating_expense from the monthly property P&L
  (`property_financial`). The ledger has no expense lines and its income side is billing, not the
  accrued/recognized revenue in the P&L — summing ledger charges to approximate NOI is wrong and
  unfooted (`notes/noi-definition.md`).

- **Summing the `property_financial` series over the window is correct** (it's a monthly P&L series;
  the NOI/opex surfaces sum it). But summing it *joined to the ledger or to leases* fans out — keep
  the P&L, the rent roll, and the ledger in **separate scalar subqueries**, never one joined SELECT.

- **Lease status vs. in-force-at-a-date.** Rent roll and expirations filter active leases whose term
  covers the reporting date (`lease.start_date <= d AND lease.end_date >= d AND status='active'`,
  the `in_force_at` predicate). Counting all `lease` rows includes expired/terminated leases and
  overstates the recurring base.

## Rent roll ≠ Σ ledger billings ≠ NOI income

Three different numbers from three grains: contractual in-place rent (`lease.monthly_rent`, the
recurring base), cash billed/collected (`lease_ledger`, the collections question), and recognized
operating income (`property_financial.rental_income + other_income`, the NOI input). They reconcile
but are not interchangeable — name which one a question wants.
