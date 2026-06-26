# Installed base — the governed definition

**Status:** Adopted · **Surfaces:** `installed_base.tql` · **The denominator behind attach, complaint, and availability rates**

The count of devices in the field that are live as of the reporting date. It is the single most
important number in the kit because it is the denominator for attach (`notes/attach.md`), complaint
rate, serious-event rate (`notes/complaints.md`), and device availability (`notes/field-service.md`).
Get this wrong and every per-1k-device and per-device rate is wrong.

## Active installed base = COUNT of devices where `status = 'active'` and `install_date <= ${analysis_end_date}`

- **Source = `device`, the installed-unit snapshot** (`notes/grain.md`). `installed_base.tql` returns
  `active_devices = COUNT(*)` over `device` where `status = 'active'` and
  `install_date <= ${analysis_end_date}`, optionally filtered to a `product_family` (joins `product`).
- **It is an as-of snapshot, not a windowed flow.** The two conditions define "live as of the
  reporting date": placed on or before `${analysis_end_date}` (not yet installed → not in the base)
  and currently `active` (decommissioned → out of the base). This is the same predicate every rate
  denominator uses — `attach_rate`, `complaint_rate`, `serious_event_rate`, and `device_availability`
  all recompute exactly this count in a subquery so the denominators are identical.
- **`status = 'active'` excludes decommissioned units.** A `decommissioned` device is retired /
  removed from service and is **not** in the installed base — it generates no consumable pull-through,
  carries no current uptime obligation, and should not be in any rate denominator
  (`notes/glossary.md`).

A reported installed base without "active devices, installed on or before the reporting date, as of
`${analysis_end_date}`" stated is unfooted — say the basis and the as-of date.

## Why pin the snapshot to `${analysis_end_date}`

The installed base moves every day (placements add, decommissions remove). Pinning the count to the
reporting date (`${analysis_end_date}` in `schema.tql`, the last date in the data — **not** the wall
clock) makes every rate that divides by it reconcile to the same moment. If you measure complaints
over a full year but the installed base "as of today," the numerator and denominator describe
different fleets (`notes/grain.md`, window-vs-as-of).

## Rejected / alternative definitions (name which you mean)

- **Active vs. ever-installed.** The governed base is *active* units. "Ever-installed" (drop the
  `status = 'active'` filter) counts decommissioned units too — a different, larger number that
  answers "lifetime placements," not "current fleet." Don't use it as a rate denominator.
- **As-of-reporting-date vs. as-of-today vs. average-over-window.** The governed base is the snapshot
  at `${analysis_end_date}`. An average installed base over a window (to pair with a windowed flow
  numerator) requires a device-status history the reference model does not carry — if asked for "rate
  over the year," flag that the snapshot approximates the average only.
- **Warranty / in-contract subset.** `device.warranty_end_date` lets you scope to in-warranty units,
  and a service-contract join (`product.category = 'service'`) to under-contract units. These are
  useful availability/attach sub-denominators but are **not** the headline installed base — name them
  explicitly.
- **Installed accounts vs. installed devices.** Distinct accounts with an active device
  (`COUNT(DISTINCT account_id)` off active `device`) is the *installed-account* count — a different
  population from buying accounts in `product_revenue` (`notes/commercial.md`). Don't conflate.

## On re-point
Confirm `device.status` domain (`active` / `decommissioned` — others?), that `install_date` is reliably
set and that `status` flips to `decommissioned` on retirement (not left `active`), and that
`${analysis_end_date}` is the intended reporting date. A stale `status` (units retired in the field but
still `active` in the system) overstates the base and understates every rate — dry-run and reconcile
against the field-service / asset register before trusting.
