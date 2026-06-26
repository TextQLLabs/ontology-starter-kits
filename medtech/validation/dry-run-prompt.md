# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, the product-category and device-class enums, the channel enum, the device status
enum, the corrective/first-visit/MDR/serious boolean conventions, the date-diff dialect, and the
reporting horizon, then re-point `ontology/schema.tql`. Run once per connector — Step 0 of
`MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list to your books of record — an **ERP/CRM** for sales + installed base (SAP,
Salesforce, Oracle), a **field-service** system (ServiceMax, Salesforce Field Service, SAP CS), and a
**complaint/QMS** (TrackWise, Veeva Vault QMS, MasterControl). Paste output back into
`validation/golden-queries.md`.

---

## Prompt to paste into Ana
```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).
These are aggregate counts only — do NOT output complaint narratives, patient identifiers, or any
free-text MDR/complaint detail (regulated records — see notes/governance-quality.md).

0) Data horizon (the reporting "as-of" date — NOT the wall clock):
   SELECT MAX(order_date) FROM <SCHEMA>.sales_txn;     -- or MAX(received_date) FROM <SCHEMA>.complaint

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Columns for the core entities (adapt names to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('product','account','sales_txn','device','service_order','complaint')
   ORDER BY table_name, ordinal_position;

3) Product category + device class enums (revenue, attach, and class rollups hard-code these):
   SELECT category, COUNT(*) FROM <SCHEMA>.product GROUP BY category;       -- expect capital/consumable/service
   SELECT device_class, COUNT(*) FROM <SCHEMA>.product GROUP BY device_class; -- expect I/II/III

4) Sales channel enum (product_revenue / filters optionally cut on this):
   SELECT channel, COUNT(*) FROM <SCHEMA>.sales_txn GROUP BY channel;       -- expect direct/distributor

5) Device status + install-date basis (the installed-base denominator depends on these):
   SELECT status, COUNT(*) FROM <SCHEMA>.device GROUP BY status;            -- expect active/decommissioned
   SELECT COUNT(*) rows, COUNT(install_date) has_install, COUNT(warranty_end_date) has_warranty
   FROM <SCHEMA>.device;

6) Service-order booleans + close basis (resolution / first-time-fix / availability depend on these):
   SELECT service_type, COUNT(*) FROM <SCHEMA>.service_order GROUP BY service_type; -- repair/pm/install
   SELECT COUNT(*) rows, COUNT(close_date) closed,
          SUM(CASE WHEN is_corrective THEN 1 ELSE 0 END) corrective,
          SUM(CASE WHEN first_visit_resolved THEN 1 ELSE 0 END) ftf
   FROM <SCHEMA>.service_order;

7) Complaint flags + close basis (MDR / serious / closure depend on these literals/booleans):
   SELECT complaint_type, COUNT(*) FROM <SCHEMA>.complaint GROUP BY complaint_type;
   SELECT COUNT(*) rows, COUNT(closed_date) closed,
          SUM(CASE WHEN is_mdr THEN 1 ELSE 0 END) mdr,
          SUM(CASE WHEN is_serious THEN 1 ELSE 0 END) serious
   FROM <SCHEMA>.complaint;

8) Join-key integrity (product_id / account_id / device_id are the spine):
   SELECT COUNT(*) txns, COUNT(DISTINCT product_id) products, COUNT(DISTINCT account_id) accounts
   FROM <SCHEMA>.sales_txn;
   SELECT COUNT(DISTINCT device_id) svc_devices FROM <SCHEMA>.service_order;
   SELECT COUNT(DISTINCT device_id) cmpl_devices FROM <SCHEMA>.complaint;

9) Date-diff dialect (drives complaint_closure_days / service_resolution):
   -- Confirm the warehouse engine (Databricks/Spark, Snowflake, Redshift, BigQuery) so the
   -- DATEDIFF(end, start) 2-arg idiom can be swapped per STANDARDS.md.
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | horizon | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns | repoint backings in `schema.tql`; fix column refs in `relations/*.tql` |
| 3 | category + class enums | adjust `'capital'`/`'consumable'`/`'service'` literals (`attach_rate`, `filters/product.tql`) and `'I'`/`'II'`/`'III'`; tune `reference/terminology/product_category.csv`, `device_class.csv` |
| 4 | channel enum | adjust `'direct'`/`'distributor'` literals in `filters/product.tql` / `product_revenue.tql` |
| 5 | device status + install basis | `installed_base` filters `status='active' AND install_date <= ${analysis_end_date}` — adjust the status literal; confirm `install_date` is placement (not ship) date |
| 6 | service-order booleans | if `is_corrective`/`first_visit_resolved` are status codes (not booleans), map them in `relations/service_order.tql`; confirm `close_date IS NULL` = open |
| 7 | complaint flags | if `is_mdr`/`is_serious` are status codes (not booleans), map them in `relations/complaint.tql`; align `complaint_type` to `reference/terminology/complaint_type.csv` (malfunction/injury/use-error) |
| 8 | join-key integrity | confirm `product_id`/`account_id`/`device_id` join cleanly; record orphan rates in `databases/<schema>/README.md` |
| 9 | date-diff dialect | swap the 2-arg `DATEDIFF(end, start)` in `complaint_closure_days` / `service_resolution` per `STANDARDS.md` and re-pin |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain`. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (`unverified` → `verified`).
4. Assert the invariants there (the shared 42,498-style active-device denominator agrees across the
   five surfaces that use it; rates ∈ [0,1] for `mdr_rate` / `device_availability` /
   `first_time_fix_rate`; availability = 1 − open-corrective/active; open ≤ total on the cycle-time
   surfaces).
