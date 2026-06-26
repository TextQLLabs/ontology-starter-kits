# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated end-to-end (synthetic `device_core` warehouse on Databricks, 2026-06-24).**
> All 9 surfaces ran live; the **exact** values below are locked from that run and the invariants
> hold. Mapping + deterministic generation in `schema-mapping.md`; horizon **2024-12-31**, window
> **2024-01-01 … 2024-12-31**. The shipped `schema.tql` stays on the generic `core.*` template (it
> was repointed to `wealth_advisory_demo.medtech_demo.*` only for the run, then reverted).
>
> **These values are exact for the deterministic demo estate** (product 200 / account 2,000 /
> sales_txn 300k / device 50k / service_order 80k / complaint 40k) and exist to catch drift —
> **re-pin against your warehouse**; they assert nothing about a real medical-device company's
> operations.
>
> ⚠️ **Read this caveat before quoting any rate.** The synthetic **complaint and revenue volumes are
> deliberately high relative to the install base** (illustrative — they exist to exercise the math at
> scale, not to model a realistic post-market profile). So the per-1,000-device complaint rate
> (**941.22**) and the per-device attach figure (**$78,303.88**) are **not** benchmarks — a real
> portfolio's complaint rate is orders of magnitude lower. Use these to verify the arithmetic and the
> invariants, not to set expectations.

| # | Surface | Call (params) | Expected (synthetic `device_core` warehouse) | Status |
|---|---|---|---|---|
| 1 | `product_revenue` | window 2024 | revenue **$7,645,996,192** · units **7,643,333** · accounts **2,000** | ✅ verified |
| 2 | `installed_base` | as-of 2024-12-31 | active_devices **42,498** | ✅ verified |
| 3 | `attach_rate` | window 2024 | consumable_revenue **$3,327,758,085** / active 42,498 = **$78,303.88/device** | ✅ verified |
| 4 | `complaint_rate` | window 2024 | complaints **40,000** / active 42,498 = **941.22 per 1k devices** | ✅ verified |
| 5 | `mdr_rate` | window 2024 | complaints 40,000 · mdr_reportable **3,990** = **0.0998** | ✅ verified |
| 6 | `complaint_closure_days` | window 2024 | complaints 40,000 · open **7,987** · avg_closure_days **30.48** | ✅ verified |
| 7 | `service_resolution` | window 2024 | service_orders **80,000** · open **11,988** · avg_resolution_days **20.52** · first_time_fix **0.6976** | ✅ verified |
| 8 | `device_availability` | as-of 2024-12-31 | active 42,498 · open-corrective **6,445** = availability **0.8483** | ✅ verified |
| 9 | `serious_event_rate` | window 2024 | serious_events **2,060** / active 42,498 = **48.47 per 1k devices** | ✅ verified |

## What each surface measures (and the governed definition it relies on)

1. **`product_revenue` — commercial top-line.** `SUM(revenue)`, `SUM(units)`, and
   `COUNT(DISTINCT account_id)` over sales order lines in the window. The headline commercial KPI.
   Caveat: windows on `order_date` (booking/recognition date — confirm which on your warehouse); a
   distinct **account** count is buying accounts, not orders. Relies on the sales-line grain in
   `relations/sales_txn.tql`. Pinned revenue **$7,645,996,192** across **7,643,333** units and
   **2,000** distinct accounts.
2. **`installed_base` — active devices in the field.** `COUNT(*)` of devices whose `status='active'`
   and `install_date <= ${analysis_end_date}`. This is the **shared denominator** behind attach,
   complaint, serious-event, and availability rates. Caveat: it is point-in-time *as-of the horizon*
   (not the wall clock), and counts only **active** units — a decommissioned device drops out. Relies
   on `relations/device.tql` (`is_active`). Pinned **42,498** active devices.
3. **`attach_rate` — consumable pull-through per device (razor/razor-blade).** Consumable revenue in
   the window (`product.category='consumable'`) divided by the active installed base — how much
   recurring consumable revenue each placed unit generates. Caveat: numerator windows on `order_date`
   while the denominator is point-in-time as-of the horizon (a flow over a stock); the per-device
   figure scales with the synthetic's inflated revenue (see top caveat). Relies on
   `relations/sales_txn.tql` + `relations/product.tql` (`is_consumable`) + `relations/device.tql`.
   Pinned consumable_revenue **$3,327,758,085** / **42,498** = **$78,303.88/device**.
4. **`complaint_rate` — post-market complaint rate.** Complaints received in the window per **1,000**
   active installed units. The headline post-market quality signal (raw counts normalized by install
   base). Caveat: windows on `received_date`; the per-1k figure is inflated by the synthetic's
   complaint volume (40,000 complaints against a 42,498-unit base — **not** a realistic rate, see top
   caveat). FDA-regulated counts (21 CFR 820.198 / 803) — auditable. Pinned **941.22 per 1k**
   (40,000 / 42,498).
5. **`mdr_rate` — MDR-reportable share.** Of complaints received in the window, the share that are
   **MDR-reportable per 21 CFR 803** (`is_mdr`). A rising MDR rate is an auditable safety/escalation
   signal. Caveat: a ratio of complaints (not normalized by install base), so it is **not** affected
   by the inflated-volume caveat the same way — it is a clean share ∈ [0,1]. Relies on
   `relations/complaint.tql`. Pinned **0.0998** (3,990 MDR-reportable of 40,000 complaints).
6. **`complaint_closure_days` — complaint-handling cycle time.** Complaints received in the window,
   how many remain **open** (`closed_date IS NULL`), and the average days to close those that closed.
   Complaint-handling timeliness is auditable under **21 CFR 820.198**. Caveat: the average is over
   **closed** complaints only (40,000 − 7,987 = 32,013 closed); the open count is a backlog signal,
   not part of the mean. Uses `DATEDIFF(closed_date, received_date)` — the Spark/Databricks 2-arg
   form (see dialect note). Pinned **30.48** avg closure days; **7,987** open of 40,000.
7. **`service_resolution` — field-service resolution & first-time-fix.** Service orders opened in the
   window, how many remain open, average days to close, and the **first-time-fix rate**
   (`first_visit_resolved`). The field-service efficiency / uptime-driver KPI. Caveat: the average is
   over **closed** orders only (80,000 − 11,988 = 68,012 closed), but the first-time-fix rate is over
   **all** opened orders in the window (denominator 80,000). Uses
   `DATEDIFF(close_date, open_date)` — the Spark/Databricks 2-arg form (see dialect note). Pinned
   avg_resolution_days **20.52**, first_time_fix **0.6976**, **11,988** open of 80,000.
8. **`device_availability` — installed-base uptime proxy.** Share of the active installed base **not**
   currently down on an open corrective service order: `1 − (devices_with_open_corrective /
   active_devices)`. A point-in-time fleet-uptime proxy. Caveat: the down-set is
   `COUNT(DISTINCT device_id)` over open corrective orders (a device with two open corrective orders
   counts once); availability is point-in-time as-of the horizon. Relies on
   `relations/service_order.tql` (`is_corrective`, `is_open`) + `relations/device.tql`. Pinned
   **0.8483** = 1 − 6,445/42,498.
9. **`serious_event_rate` — patient-safety escalation signal.** Serious complaints
   (`is_serious` — injury / death / serious deterioration) received in the window per **1,000**
   active installed units. Caveat: a strict subset of all complaints (serious ⊂ complaints), so its
   count (2,060) is below the complaint count (40,000); same inflated-volume caveat on the per-1k
   normalization. FDA-regulated. Pinned **48.47 per 1k** (2,060 / 42,498).

## Invariants asserted
- **Rates ∈ [0, 1]:** `mdr_rate` **0.0998** ✅; `device_availability` **0.8483** ✅;
  `service_resolution.first_time_fix_rate` **0.6976** ✅. (The per-1k-device rates — complaint
  **941.22**, serious **48.47** — are intentionally > 1 because they are *per 1,000 devices*, not
  shares; they are not bounded by [0,1].)
- **The active-device denominator is shared** by `installed_base`, `attach_rate`, `complaint_rate`,
  `serious_event_rate`, and `device_availability` and is identical across all five = **42,498** ✅
  (same `${device}` predicate `status='active' AND install_date <= ${analysis_end_date}`). Drift in
  any one of these denominators is a bug, not a metric change.
- **`device_availability` = 1 − devices_with_open_corrective / active_devices** → 1 − 6,445 / 42,498 =
  **0.8483** ✅ (availability cannot exceed 1; the open-corrective set is a subset of the fleet).
- **`mdr_rate` = mdr_reportable / complaints** → 3,990 / 40,000 = **0.0998** ✅ (MDR-reportable
  complaints are a subset of all complaints).
- **`serious_events ≤ complaints`** → 2,060 ≤ 40,000 ✅ (serious is a flagged subset of complaints).
  Both `complaint_rate` and `serious_event_rate` share the same 42,498 denominator, so
  `serious_per_1k (48.47) ≤ complaints_per_1k (941.22)` ✅.
- **`open ≤ total` on the cycle-time surfaces** → complaints open 7,987 ≤ 40,000 ✅; service orders
  open 11,988 ≤ 80,000 ✅ (the average-cycle-time numerators are computed over the *closed*
  complement: 32,013 closed complaints, 68,012 closed orders).
- **`first_time_fix_rate ∈ [0,1]`** → 0.6976 ✅ (first-visit-resolved orders ≤ all opened orders).

## Dialect-sensitive spots (pinned on Spark/Databricks)
Two surfaces use the **Spark/Databricks 2-arg `DATEDIFF(end, start)`** form (returns days); the
pinned values were produced with it. When you re-point to another warehouse, swap these (and re-pin)
— they are flagged in-line in the `.tql` and in `STANDARDS.md`:
- **`complaint_closure_days`** uses `DATEDIFF(c.closed_date, c.received_date)`. On Redshift use
  `DATEDIFF(day, c.received_date, c.closed_date)`; on BigQuery
  `DATE_DIFF(c.closed_date, c.received_date, DAY)`; on Snowflake
  `DATEDIFF(day, c.received_date, c.closed_date)`.
- **`service_resolution`** uses `DATEDIFF(so.close_date, so.open_date)`. On Redshift use
  `DATEDIFF(day, so.open_date, so.close_date)`; on BigQuery
  `DATE_DIFF(so.close_date, so.open_date, DAY)`; on Snowflake
  `DATEDIFF(day, so.open_date, so.close_date)`.

`dimensions/time.tql` also uses `DATEDIFF(${analysis_end_date}, ${col})` (`days_since`) and
`DATE_TRUNC`/`EXTRACT`/`TO_CHAR` — same dialect note applies if you compose those.

## How to re-pin against your warehouse
Run `validation/dry-run-prompt.md`, repoint `schema.tql`, then `python3 validation/validate_tql.py
--check-sql` into Ana (or `--dsn … --explain`). Run each surface with the pinned params against your
data, confirm with a business owner (commercial ops / field service / post-market quality / regulatory
affairs), and replace the synthetic values above (`verified` → re-pinned on your estate). Re-run on
every schema/seed change; alert on drift.

> A real ERP/CRM (SAP, Salesforce/Oracle), field-service system (ServiceMax, Salesforce Field
> Service), and complaint/QMS (TrackWise, Veeva Vault QMS, MasterControl) book of record — with true
> UDI/GUDID device identity, full GMDN/EMDN device nomenclature, and a complete 21 CFR 803 MDR
> decision tree — remains the target for the regulated post-market extensions. This synthetic run
> validates the governed surfaces end-to-end and exercises the rate math; **the volumes are
> illustrative, not benchmarks.**
