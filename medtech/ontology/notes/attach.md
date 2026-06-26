# Attach rate — the governed definition

**Status:** Adopted · **Surfaces:** `attach_rate.tql`

The razor/razor-blade KPI: how much recurring consumable revenue each placed device pulls through.
It crosses two grains and two clocks deliberately — windowed *consumable revenue* over an as-of
*active installed base* (`notes/grain.md`, `notes/installed-base.md`).

## Attach rate = Σ consumable revenue (windowed) ÷ active installed devices (as-of)

- **Numerator = `sales_txn.revenue` for consumable products in the window.**
  `Σ s.revenue` over `sales_txn` joined to `product` on `product_id` where
  `product.category = 'consumable'` and `order_date BETWEEN window_start AND window_end`.
- **Denominator = the active installed base as of the reporting date** — `COUNT(*)` of `device` where
  `status = 'active'` and `install_date <= ${analysis_end_date}` — **identical** to `installed_base.tql`
  (`notes/installed-base.md`).
- `attach_rate.tql` returns `consumable_revenue`, `active_devices`, and
  `attach_rate = consumable_revenue / active_devices`.

So attach rate is **consumable revenue per active installed device** over the window. A high attach
rate means each placed capital unit is generating strong recurring pull-through — the economic engine
of the razor/razor-blade model (place the analyzer, sell the reagents; place the pump, sell the sets).

A reported attach without "consumable revenue over period X ÷ active devices as of `${analysis_end_date}`"
stated is unfooted — name both the window and the as-of date, because they are different clocks.

## Why consumable in the numerator, all active devices in the denominator

- **Numerator is *consumable* only, by design.** Capital revenue is the one-time placement; service
  revenue is the contract. Attach measures the *recurring* pull-through, so the numerator filters
  `category = 'consumable'` (`notes/commercial.md`). Including capital or service revenue would inflate
  attach with one-time and contract dollars and break the razor/razor-blade meaning.
- **Denominator is the *whole active fleet*, not just consumable-capable units.** The shipped surface
  divides by all active devices. If a portfolio has capital lines that take no consumables (or
  consumable lines sold standalone), the headline attach is a portfolio average — see the alternatives
  below for the per-platform refinement.

## Rejected / alternative definitions (name which you mean)

- **Per-platform attach vs. portfolio attach.** The governed surface is a portfolio-level ratio (all
  consumable revenue ÷ all active devices). The sharper, often-wanted view is **per capital platform**:
  reagent revenue ÷ active analyzers, infusion-set revenue ÷ active pumps. That needs the numerator
  scoped to the consumables that pair with a family and the denominator scoped to that family's active
  devices (`installed_base.tql` takes `product_family`). Compute it per platform and name it — don't
  present the portfolio average as a platform attach.
- **Revenue attach vs. unit attach vs. attach %.** This surface is *revenue* per device. "Attach" can
  also mean *consumable units* per device, or the *share* of placements that ever buy a consumable.
  Different numerators, different questions — say which.
- **Windowed numerator vs. as-of denominator (the clock mismatch).** A full-year consumable numerator
  over an end-of-year installed base slightly mismatches: units placed mid-year contributed a partial
  year of consumables but count fully in the as-of denominator. For a strict like-for-like, scope to
  units installed before the window or use an average installed base (history needed,
  `notes/installed-base.md`). The shipped default is the simple, reconcilable version — flag the
  mismatch when precision matters.
- **Including service contracts as "attach."** Service-contract revenue (`category = 'service'`) is
  sometimes folded into an "aftermarket attach." The governed attach is *consumable* only; if you mean
  consumable + service aftermarket per device, name it and widen the category filter explicitly.

## On re-point
Confirm `product.category` reliably tags consumables (the numerator filter), that the consumable lines
actually pair with the installed devices in the denominator (portfolio vs. per-platform), and that
`order_date` and the installed-base predicate use the intended window and as-of date. Dry-run and
sanity-check attach against a known platform's reagent/instrument pull-through before trusting.
