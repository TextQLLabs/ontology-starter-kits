# Field service — service resolution & device availability (governed)

**Status:** Adopted · **Surfaces:** `service_resolution.tql`, `device_availability.tql`

The field-service efficiency and fleet-uptime KPIs. Resolution and first-time-fix read the
**service_order** grain (`notes/grain.md`); availability reads `service_order` against the active
`device` base. Service efficiency is the upstream driver of uptime — slow or repeat repairs keep
devices down, which is exactly what availability measures.

## Service resolution = of orders opened in the window, how many open, avg days to close, and first-time-fix rate

- **Source = `service_order`, the field-service event.** `service_resolution.tql` returns over orders
  where `open_date BETWEEN window_start AND window_end`:
  - `service_orders = COUNT(*)`
  - `open_orders = SUM(close_date IS NULL)` — the current backlog from this cohort
  - `avg_resolution_days = AVG(DATEDIFF(close_date, open_date))` over *closed* orders only
  - `first_time_fix_rate = SUM(first_visit_resolved) / COUNT(*)`
- **Average resolution is over *closed* orders only** — an open order has no resolution duration yet;
  report `open_orders` alongside so the backlog is visible.

## First-time-fix rate = orders resolved on the first dispatch ÷ all orders in the window

- **`first_time_fix_rate = SUM(first_visit_resolved) / COUNT(*)`** over the windowed cohort.
  `first_visit_resolved` is the boolean carried on the order. First-time-fix is the headline
  field-service efficiency metric: a repeat visit means a second truck roll, more downtime, and higher
  cost. It is the leading indicator of both service cost and device availability.

A reported resolution/FTF without "over service orders opened in period X, FTF = first-visit-resolved ÷
all orders" stated is unfooted — say the basis and the window.

## Device availability = 1 − (active devices with an open corrective order ÷ active installed base)

- **A point-in-time uptime proxy, NOT a windowed rate.** `device_availability.tql` returns:
  - `active_devices` — the active installed base as of `${analysis_end_date}` (identical to
    `installed_base.tql`, `notes/installed-base.md`)
  - `devices_with_open_corrective = COUNT(DISTINCT device_id)` over `service_order` where
    `is_corrective AND close_date IS NULL` — devices **down right now**
  - `availability = 1 − devices_with_open_corrective / active_devices`
- **"Down" = an open corrective order.** A device with an *open corrective* (`is_corrective = true`,
  `close_date IS NULL`) service order is treated as down / impaired. Preventive maintenance (`pm`) and
  install orders are **not** corrective and do **not** count a device as down — only `is_corrective`
  does. This is the governed definition of unavailable.
- **It is a snapshot.** There is no window — it counts open correctives *as of now* against the current
  active base. Don't read it as "availability over the quarter" (`notes/grain.md`).

A reported availability without "share of the active fleet with no open corrective order, as of
`${analysis_end_date}`" stated is unfooted.

## Rejected / alternative definitions (name which you mean)

- **Open-corrective proxy vs. measured uptime.** The governed availability is a *proxy* — it counts
  devices flagged down by an open corrective order, not measured operational uptime (hours up ÷ hours
  scheduled) from device telemetry. If the question is true MTBF/uptime, that needs a telemetry/event
  source the reference model does not carry — flag it; the proxy answers "what share of the fleet has
  no open repair right now."
- **Corrective-only vs. all open orders as "down."** Only `is_corrective` open orders mark a device
  down. Counting *all* open orders (including PM and install) as down overstates downtime — PM is
  planned, not a failure. Don't widen the "down" set without saying so.
- **Point-in-time vs. period-average availability.** The default is point-in-time. A period-average
  (down-device-days ÷ device-days over a window) needs a daily down-status series the model does not
  carry — say the snapshot approximates it only.
- **Mean vs. median resolution; MTTR conventions.** `avg_resolution_days` is the mean over closed
  orders. Offer median for "typical." Whether resolution clocks from open→close or dispatch→close, and
  whether it pauses for parts/customer wait, is a source convention — confirm on re-point.
- **First-time-fix denominator.** FTF here is over *all* orders in the window. Some teams compute FTF
  over *corrective* orders only (PM and install are trivially "fixed"). Name which denominator.

## On re-point
Confirm `service_order` is 1 row / event, the `service_type` domain (`repair` / `pm` / `install`), that
`is_corrective` reliably flags down-causing work, that `first_visit_resolved` is populated, and that
`close_date` is NULL while open. Confirm the availability denominator matches `installed_base.tql`.
Dry-run before trusting against the field-service system's own SLA/uptime reports.
