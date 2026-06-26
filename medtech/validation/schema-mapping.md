# Schema mapping — validated against a synthetic `device_core` warehouse

The medical-device / diagnostics operations ontology was validated **2026-06-24** against a
**synthetic device-company operations warehouse** on Databricks
(`wealth_advisory_demo.medtech_demo`), generated server-side with deterministic SQL (hash-based
pseudo-random). This records the mapping + generation so the run is reproducible. The shipped
`ontology/schema.tql` keeps the generic `core.*` template; this is the validation overlay.

## Backing mapping
Column names were designed to match the ontology contract exactly, so the overlay is a pure
schema-prefix swap (no renaming subqueries):

| Logical backing (`schema.tql`) | Physical (`wealth_advisory_demo.medtech_demo`) | Rows |
|---|---|---|
| `product` | `product` (product_id, product_family, product_line, category capital/consumable/service, device_class I/II/III) | **200** |
| `account` | `account` (account_id, account_type hospital/idn/clinic/lab, segment, region) | **2,000** |
| `sales_txn` | `sales_txn` (product_id, account_id, order_date, units, revenue, channel direct/distributor) | **300,000** |
| `device` | `device` (device_id, product_id, account_id, install_date, status active/decommissioned, warranty_end_date) | **50,000** |
| `service_order` | `service_order` (service_order_id, device_id, product_id, open_date, close_date, service_type repair/pm/install, is_corrective, first_visit_resolved, cost) | **80,000** |
| `complaint` | `complaint` (complaint_id, product_id, device_id, received_date, closed_date, complaint_type, is_mdr, is_serious) | **40,000** |
| `analysis_end_date` | `DATE '2024-12-31'` | — |
| `product_category_ref` / `device_class_ref` / `complaint_type_ref` | federated from `reference/terminology/*.csv` (zero warehouse writes) | seeds |

Generation script: `/tmp/gen_medtech.py` (deterministic; rerun to rebuild identically). The synthetic
schema is left in place as a reusable medical-device-operations validation target (sibling of
`wealth_advisory_demo`).

## Notable modeling choices in the synthetic estate
- **Volumes are deliberately high relative to the install base (illustrative).** 40,000 complaints
  and ~$7.6B revenue stand against a **42,498**-unit active install base. This was a deliberate choice
  to exercise the rate math at scale — it makes `complaint_rate` (**941.22 per 1k devices**),
  `serious_event_rate` (**48.47 per 1k**), and `attach_rate` (**$78,303.88/device**) **non-realistic
  as benchmarks**. They validate the arithmetic and the invariants, not the operating profile. A real
  portfolio's per-1k-device complaint rate is orders of magnitude lower (`validation/golden-queries.md`
  states this plainly).
- **The active-device denominator is the spine of five surfaces.** `device.status='active' AND
  install_date <= DATE '2024-12-31'` yields **42,498** active devices, and that *same* count is the
  denominator for `installed_base`, `attach_rate`, `complaint_rate`, `serious_event_rate`, and
  `device_availability`. The generator pins it so the five agree by construction.
- **Cycle-time averages are over the closed complement.** `complaint_closure_days` and
  `service_resolution` average `DATEDIFF` only over rows with a non-null `closed_date`/`close_date`
  (32,013 closed complaints, 68,012 closed orders); the **open** counts (7,987 / 11,988) are reported
  separately as backlog, not folded into the mean. `first_time_fix_rate`, by contrast, is over **all**
  80,000 opened orders.
- **`device_availability` is point-in-time.** It divides `COUNT(DISTINCT device_id)` of devices with an
  open corrective service order (6,445) by the active base (42,498) and subtracts from 1 → **0.8483**.
  A device with multiple open corrective orders counts once.

## Result — 9/9 surfaces validated (see golden-queries.md)
All ran live with internally-consistent values and the invariants held: the shared active-device
denominator agrees at 42,498 across the five surfaces that use it; `mdr_rate` (0.0998),
`device_availability` (0.8483), and `first_time_fix_rate` (0.6976) are ∈ [0,1]; availability =
1 − 6,445/42,498; serious_events (2,060) ≤ complaints (40,000); open ≤ total on both cycle-time
surfaces.

## Dialect notes confirmed during validation
- **`complaint_closure_days`** and **`service_resolution`** use the Spark/Databricks **2-arg
  `DATEDIFF(end, start)`** form (returns days) — native on this warehouse; swap on
  Redshift/BigQuery/Snowflake per `STANDARDS.md` and re-pin.
- `dimensions/time.tql` (`DATEDIFF`, `DATE_TRUNC`, `EXTRACT`, `TO_CHAR`) was not exercised by the nine
  default-param surfaces but carries the same dialect note when composed.

## Validator note (Unity Catalog 3-part names)
`validate_tql.py`'s column manifest / `--check-sql` parses 2-part `schema.table` names; it does not
build a manifest for 3-part `catalog.schema.table` Databricks names (static `${ref}` resolution still
passes). The live run via the SQL API was used to validate columns/compilation here. Note also that
the static manifest only surfaces columns that appear in the **default-param** render (e.g.
`product.product_id`, `product.category`); the full per-table column contract is documented in
`ontology/relations/*.tql` and `databases/device_core/README.md`.
