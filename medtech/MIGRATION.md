# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any medical-device / diagnostics book of record — an **ERP/CRM** for sales + installed base
(**SAP**, **Salesforce**, **Oracle**), a **field-service** system (**ServiceMax**, **Salesforce
Field Service**, **SAP CS**), and a **complaint / QMS** (**TrackWise**, **Veeva Vault QMS**,
**MasterControl**) that feeds post-market quality — on any warehouse (Snowflake, Redshift,
Databricks, BigQuery). Budget: a half-day with warehouse access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories tables/
columns, the product-category and device-class enums, the channel enum, the device-status enum, the
service-order and complaint boolean conventions (`is_corrective`/`first_visit_resolved`/`is_mdr`/
`is_serious`), the date-diff dialect, and the data horizon. An SAP installed-base extract
(`EQUI`/`IBASE`-style) differs from a Salesforce `Asset`/`Order` model; ServiceMax `Work Order` /
Salesforce Field Service `ServiceAppointment` differ from an SAP CS notification; and a TrackWise /
Veeva Vault QMS / MasterControl complaint export differs again — discover, don't assume.

## Step 1 — Determine your grain (before editing)
Is `sales_txn` one row per **order line** (so `SUM(revenue)`/`SUM(units)` are line aggregates), or a
header you must explode? Is `device` one row per **installed unit** (the UDI-DI + serial / `device_id`
grain), or per shipment? Is `service_order` one row per **field-service event** with `open_date` /
`close_date` and the `is_corrective` / `first_visit_resolved` flags, or a multi-task work order you
must roll up? Is `complaint` one row per **complaint record** with `is_mdr` / `is_serious` booleans,
or a case with child investigations? This shapes every metric. Vendor notes: SAP `VBAP` (order line) /
`EQUI`/`IBASE` (installed base), Salesforce `OrderItem` / `Asset`, ServiceMax / FSL work-order tables,
TrackWise / Veeva QMS complaint + MDR-decision objects.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`product`, `account`, `sales_txn`, `device`, `service_order`, `complaint`). Set
`analysis_end_date` to your reporting horizon (Step 0) — it is the as-of date for the installed-base /
availability denominators, not the wall clock.

## Step 3 — Resolve joins & territory
Confirm the spine keys (`product_id`, `account_id`, `device_id`) and that `sales_txn` joins to
`product`/`account`, and `service_order` / `complaint` join back to `device` and `product`. Find the
**territory / segment** mapping (sales and installed base reach geography through `account.region` /
`account.segment` / `account.account_type`) and confirm whether your system defines territory by
account, region, or a separate sales-hierarchy table. Record verdicts in
`databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.
Re-run until clean. (This is the step that catches an ETL/extract column-name mismatch — e.g. a sales
column named `net_revenue` instead of `revenue`, or `complaint_received_dt` instead of
`received_date` — before any number is trusted.)

## Step 5 — Fix dataset-specific literals
- `product.category` (`capital`/`consumable`/`service` — `attach_rate` hard-codes `'consumable'`),
  `product.device_class` (`I`/`II`/`III`), `sales_txn.channel` (`direct`/`distributor`),
  `device.status` (`active`/`decommissioned` — the installed-base/availability denominators), and the
  service/complaint booleans (`is_corrective`, `first_visit_resolved`, `is_mdr`, `is_serious`) →
  relations + queries.
- If `is_mdr` / `is_serious` arrive as **status codes** (e.g. an MDR-decision-tree outcome, an
  IMDRF/AE severity), map them to the booleans in `relations/complaint.tql` — do not re-implement the
  21 CFR 803 reportability logic in SQL; trust the QMS's decision.
- Category / class / complaint-grouping classification →
  `reference/terminology/product_category.csv`, `device_class.csv`, `complaint_type.csv` (align
  `complaint_type` to your GMDN/EMDN/IMDRF coding).

## Step 6 — Tune governance & entitlements
Post-market **complaint and MDR records are FDA-regulated (21 CFR 820.198 / 803)** and auditable.
Define the governance posture: never output complaint narratives, patient identifiers, or free-text
MDR detail; counts and aggregates only. Set small-cell suppression for device/account-level cuts.
Define **persona entitlements** (who reaches complaint/device-level detail vs portfolio/territory
aggregates — e.g. regulatory affairs and quality vs commercial). Quality / regulatory affairs signs
off. (Mirror the provider sibling's `config/org_context.md` + `ana.md` pattern when you add those.)

## Step 7 — Localize the vocabulary
Localize the term → definition → source pattern: installed base (active, as-of horizon), attach
(consumable revenue per device), complaint rate (per 1,000 active devices), MDR-reportable share
(21 CFR 803), serious event (injury/death/serious deterioration), closure / resolution time (over the
*closed* complement), first-time-fix (over all opened orders), availability (1 − open-corrective /
active). Pin the device-class basis (21 CFR 860) and the complaint grouping (GMDN/EMDN/IMDRF).

## Step 8 — Pin golden values
Run each surface, confirm with a business owner (commercial ops / field service / post-market quality
/ regulatory affairs), pin in `validation/golden-queries.md` (`unverified` → `verified`). Re-run on
every schema/seed change; alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **The active-device count is one denominator, shared by five surfaces.** `installed_base`,
   `attach_rate`, `complaint_rate`, `serious_event_rate`, and `device_availability` all divide by
   `device.status='active' AND install_date <= ${analysis_end_date}`. If that predicate is computed
   differently in any one of them, the five disagree and every rate is suspect. Keep it identical.
2. **Cycle-time averages are over the closed complement, not all rows.** `complaint_closure_days` and
   `service_resolution` average `DATEDIFF` only where `closed_date`/`close_date` is non-null; the
   **open** counts are a separate backlog signal. Folding open (null-close) rows into the mean is a
   classic bug. `first_time_fix_rate` is the exception — it is over **all** opened orders.
3. **MDR / serious flags come from the QMS's decision, not from SQL.** Reportability under 21 CFR 803
   is a regulated determination the complaint system already made. Map its boolean/outcome to
   `is_mdr` / `is_serious`; never re-derive the decision tree in the metric.
4. **Per-1k-device rates are not bounded by [0,1] — and on the synthetic estate they are not
   benchmarks.** `complaint_rate` and `serious_event_rate` are *per 1,000 devices*; only `mdr_rate`,
   `device_availability`, and `first_time_fix_rate` are shares ∈ [0,1]. The shipped synthetic volumes
   are deliberately inflated to exercise the math — do not quote 941/1k as a real complaint rate
   (`validation/golden-queries.md`).
5. **`install_date` is placement, `order_date` is booking — and the horizon is as-of, not wall
   clock.** The installed-base denominator is point-in-time as-of `${analysis_end_date}`; the revenue
   numerators window on `order_date`. Mixing a wall-clock "today" into the device count drifts every
   ratio. Confirm `install_date` is the placement (not ship) date.
6. **Validate mechanically, not by stakeholder.** `information_schema` + a compile test catch the
   structural bugs (a sales column named `net_revenue` instead of `revenue`, a missing
   `first_visit_resolved`) before anyone debates a number. → `validation/validate_tql.py`, Step 4
   mandatory.
7. **Dialect idioms are isolated.** The 2-arg `DATEDIFF(end, start)` in `complaint_closure_days` and
   `service_resolution` is Spark/Databricks; swap it per `STANDARDS.md` when re-pointing and re-pin
   the goldens.
