# Operations: work-order resolution

The decision record behind `work_order_resolution.tql`. It reads the `work_order` grain
(1 row / maintenance work order — see [grain.md](grain.md)).

## Governed definition

Over work orders **opened** in the window:

```
open_work_orders    = COUNT(closed_date IS NULL)
total_work_orders   = COUNT(*)
avg_resolution_days = AVG( DATEDIFF(closed_date, opened_date) )  -- closed work orders only
total_cost          = SUM(cost)
```

This is the operations / resident-experience signal: backlog, speed, and spend.

## The traps

- **Average resolution is over *closed* work orders only.** `avg_resolution_days` conditions on
  `closed_date IS NOT NULL`. Including open work orders here is the classic error — an open ticket
  has no resolution time yet, and treating "today − opened_date" as its duration silently inflates
  (and keeps changing) the average. Backlog is measured separately by `open_work_orders`.
- **The window is keyed on `opened_date`, not `closed_date`.** We're describing the *cohort of
  work opened* in the period and how it was handled. A `closed_date`-keyed window answers a
  different question (throughput of the maintenance team that period) — both are valid, but they
  are not the same number; name which one you mean. A long-open ticket opened before the window
  won't appear here even if it closes inside it.
- **`avg_resolution_days` is a mean — watch the tail.** A few months-old tickets drag the mean up.
  When operators care about SLA, a median or a "% closed within N days" is more honest; offer it as
  a write-back rather than redefining the governed mean.
- **`total_cost` sums all work orders in the window** (open and closed). Open tickets may carry an
  estimated or partial cost depending on the source system — confirm in the dry run whether `cost`
  on an open work order is committed, estimated, or null.

## Dialect note
`DATEDIFF(closed_date, opened_date)` is the Spark/Databricks two-arg form (returns days). On
Redshift use `DATEDIFF(day, opened_date, closed_date)`; on BigQuery `DATE_DIFF(closed_date,
opened_date, DAY)`. This is the one engine-specific spot in the surface — flag it in the dry run
([../../validation/dry-run-prompt.md](../../validation/dry-run-prompt.md)) when re-pointing.

## Linking to property
`work_order.property_id` always resolves; `work_order.unit_id` is **nullable** (common-area and
building-level work has no unit — see [identity-resolution.md](identity-resolution.md)). Per-unit
operations cuts must tolerate the null rather than inner-joining it away, which would silently drop
all common-area work.
