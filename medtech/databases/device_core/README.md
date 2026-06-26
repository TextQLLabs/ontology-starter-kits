# Database: `core` (reference model) — NOT YET VALIDATED on a customer warehouse

The reference physical model the ontology is authored against — a generic **medical-device /
diagnostics operations** book of record (the shape an SAP / Salesforce / Oracle ERP-CRM extract, a
ServiceMax / Salesforce Field Service work-order extract, and a TrackWise / Veeva Vault QMS /
MasterControl complaint export land in). ⚠️ This documents the *reference* model, not your warehouse;
**copy this folder shape and rewrite it for yours** during the dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render) and
> **validated live against a synthetic `device_core` warehouse** (`validation/schema-mapping.md`,
> `validation/golden-queries.md`); **not yet run against a live customer connector** — confirm
> names/values via `validation/dry-run-prompt.md`.

## Join keys
- **product_id** · **account_id** · **device_id**
  (the **product** is the catalog/UDI-DI grain and the **device** is the installed-unit/UDI-PI grain;
  `sales_txn` joins to product/account, and `service_order` / `complaint` join back to device + product)

## Tables (expected)
| Table | Grain | Key columns |
|---|---|---|
| `product` | 1 / product (SKU) | product_id, product_family, product_line, category (capital/consumable/service), device_class (I/II/III) |
| `account` | 1 / customer account | account_id, account_type (hospital/idn/clinic/lab), segment, region |
| `sales_txn` | 1 / sales order line | product_id, account_id, order_date, units, revenue, channel (direct/distributor) |
| `device` | 1 / installed unit | device_id, product_id, account_id, install_date, status (active/decommissioned), warranty_end_date |
| `service_order` | 1 / field-service event | service_order_id, device_id, product_id, open_date, close_date, service_type (repair/pm/install), is_corrective, first_visit_resolved, cost |
| `complaint` | 1 / complaint (regulated) | complaint_id, product_id, device_id, received_date, closed_date, complaint_type, is_mdr, is_serious · ⚠️ FDA-regulated (21 CFR 820.198 / 803) |

## Synthetic `device_core` validation estate (the live run)
The model was validated against a deterministic synthetic warehouse on Databricks
(`wealth_advisory_demo.medtech_demo`); row counts: product **200** / account **2,000** / sales_txn
**300k** / device **50k** / service_order **80k** / complaint **40k**. Horizon **2024-12-31**, window
**2024-01-01 … 2024-12-31**. Mapping, generation, and modeling choices (notably the **deliberately
inflated complaint/revenue volumes relative to the install base** — illustrative, not benchmarks) are
recorded in `validation/schema-mapping.md`; the pinned values and invariants are in
`validation/golden-queries.md`.

## Structural facts to confirm on YOUR warehouse (dry-run)
- **Active-device denominator**: is `device.status` literally `active`/`decommissioned`, and is
  `install_date` the **placement** (not ship) date? Five surfaces (`installed_base`, `attach_rate`,
  `complaint_rate`, `serious_event_rate`, `device_availability`) divide by
  `status='active' AND install_date <= ${analysis_end_date}` — it must be identical across all five.
- **Sales grain**: is `sales_txn` one row per **order line** (so `SUM(revenue)`/`SUM(units)` are line
  aggregates) and does `category='consumable'` correctly scope the attach-rate numerator?
- **Service-order booleans**: are `is_corrective` and `first_visit_resolved` true booleans (or status
  codes to map)? Is `close_date IS NULL` the open convention? `device_availability` keys off
  `is_corrective AND close_date IS NULL`.
- **Complaint flags**: are `is_mdr` (MDR-reportable per 21 CFR 803) and `is_serious` (injury / death /
  serious deterioration) true booleans the **QMS decided**, or codes to map? Align `complaint_type` to
  GMDN/EMDN/IMDRF (`reference/terminology/complaint_type.csv`).
- **Device class**: is `product.device_class` ∈ {I, II, III} per 21 CFR 860
  (`reference/terminology/device_class.csv`)?
- **Channel**: real `sales_txn.channel` values (`direct`/`distributor`).
- **Dialect**: the engine (Databricks/Spark vs Snowflake/Redshift/BigQuery) — swap the 2-arg
  `DATEDIFF(end, start)` in `complaint_closure_days` / `service_resolution` per `STANDARDS.md`.
- **Regulated records**: complaint/MDR rows are FDA-regulated and auditable; never output narratives
  or identifiers — counts and aggregates only (`MIGRATION.md` Step 6).

Per-table detail: add `tables/*.md` as you document the customer's real schema.
