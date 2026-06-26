# Occupancy & rent roll — the governed definition

**Status:** Adopted · **Surfaces:** `occupancy_rate.tql`, `rent_roll.tql`

Two of the most-asked operations numbers, and two of the most-confused — physical vs. economic, and
point-in-time vs. period-average.

## Physical occupancy = occupied units / rentable units (point-in-time)

- **Source = `unit`, the unit snapshot.** `occupancy_rate.tql` counts units where
  `status = 'occupied'` over units where `status <> 'down'`.
- **Down units are excluded from the denominator** (`is_rentable` in `relations/unit.tql`). A `down`
  unit is off-line / not rentable (major renovation, casualty); including it in the denominator
  understates occupancy of the *available* portfolio. Down units are a separate availability/capex
  question, not vacancy.
- **It is point-in-time.** `unit.status` is a *snapshot* — it answers "occupied as of now (the
  reporting date)." That is the governed default.

A reported occupancy without "physical, point-in-time, down units excluded" stated is unfooted.

## Rent roll = Σ contractual `monthly_rent` for leases in force at the reporting date

- **Source = `lease`, filtered in-force** (`start_date <= analysis_end_date AND
  end_date >= analysis_end_date AND status = 'active'`). `rent_roll.tql` sums `lease.monthly_rent`
  and annualizes (×12). This is the *recurring revenue base* — contractual in-place rent, not cash
  and not recognized P&L income.

## Rejected / alternative definitions (name which you mean)

- **Economic occupancy** — in-place rent / gross potential rent (market rent × all units). It
  measures *revenue* capture, not *space*, and diverges from physical occupancy via concessions,
  free rent, and below-market in-place leases (loss-to-lease). The reference model carries
  `unit.market_rent`, so this is computable, but it is **not** the shipped headline; if asked for
  "occupancy" without qualification, the governed answer is **physical**. Name "economic" explicitly
  when you mean it.
- **Period-average (average daily) occupancy** — occupied unit-days / rentable unit-days over a
  month/quarter. This is what asset managers often mean by "occupancy for Q3," and it is **NOT** what
  `occupancy_rate.tql` computes. It requires a unit-day series or move-in/move-out event history the
  reference model does not carry. Don't silently present the point-in-time snapshot as a
  period-average — if the question is "average occupancy over the quarter," flag that the snapshot
  approximates it only and a unit-day source is needed.
- **Occupancy by sqft instead of unit count** — retail/industrial portfolios often prefer occupied
  *sqft* / rentable sqft (units vary wildly in size). The default is unit count; switch to `u.sqft`
  in numerator/denominator for sqft-weighted occupancy and say so.
- **Counting all units (incl. down) in the denominator** — a different, lower number ("occupancy of
  total physical stock"). Sometimes wanted for capex/repositioning views; not the operating default.
- **Leased vs. occupied** — a *leased* unit (signed lease, not yet moved in) differs from an
  *occupied* unit. The reference `unit.status = 'occupied'` is physical occupancy; leased occupancy
  would come from in-force leases against units. Confirm which the system records on re-point.

## On re-point
Verify `unit.status` domain (`occupied`/`vacant`/`down` — others?), that `down` is the correct
off-line flag, and whether occupancy is expected by unit or by sqft for the sector. For a true
period-average, look for a unit-status history / occupancy snapshot table before claiming it.
