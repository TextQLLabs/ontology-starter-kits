# Deep Dive — everything in this ontology, and how it works

A technical tour for someone who wants to *really* understand the build: the architecture, every
layer, the classification engine, the `.tql` format, governance, and the acronyms. If `SKILL.md` is
"when do I reach for it," this is "what is it, exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how a medical-device company thinks about
its operational data, as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Product, Account, Sales Transaction, Device (installed unit),
   Service Order, Complaint (spine).
2. **Define the metrics** — what "installed base," "attach rate," "complaint rate," "MDR-reportable
   share," or "device availability" precisely means, as one governed definition, so the same question
   always returns the same number.
3. **Encode the rules** — the active-device denominator (status='active', as-of the horizon) shared by
   five surfaces; closure/resolution time over the *closed* complement only; MDR/serious flags trusted
   from the QMS, not re-derived; device class per 21 CFR 860; who may see complaint/device detail.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs read-only, and shows the SQL. Deterministic generation from reviewed definitions.

## 2. Repository map
```
MIGRATION.md / DEEP_DIVE.md   orientation + the 8-step re-point checklist
STANDARDS.md   alignment to FDA 21 CFR 820 (QSR) / 803 (MDR) / 860 (class) / UDI-GUDID / ISO 13485 / GMDN-EMDN + siblings
SOURCES.md     citation index (URL, access date)
LICENSING.md   public (ships) vs licensed (structural-only: GMDN term codes / IQVIA / proprietary CAPA)
SKILL.md       when to reach for this starter (skill front-matter)
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   product, account, sales_txn, device, service_order, complaint
  dimensions/  product (family/category/class/modality/risk), geography, time
  filters/     compare (generic) + product (family/category/channel/device-state/quality-flag)
  queries/     9 governed surfaces (the metrics)
reference/terminology/   public seeds (product_category, device_class, complaint_type) + loader
databases/device_core/   the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries · schema-mapping
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic medical-device operations model; keys `product_id` /
  `account_id` / `device_id`. The **product** is the catalog grain (UDI-DI), the **device** is the
  installed-unit grain (UDI-PI / serial), and the grain distinction between them is load-bearing:
  `sales_txn` is per order line, `service_order` per field-service event, `complaint` per complaint
  record. Fanning out between device and complaint/service double-counts (`relations/*.tql`).
- **Layer 2 — Metrics.** Nine governed surfaces across three areas: **commercial** (`product_revenue`,
  `attach_rate`), **installed base** (`installed_base`, `device_availability`), and **regulated post-
  market quality** (`complaint_rate`, `mdr_rate`, `complaint_closure_days`, `serious_event_rate`) plus
  **field service** (`service_resolution`). The structural keystone: the **active-device denominator**
  (`status='active' AND install_date <= ${analysis_end_date}`) is computed identically in five
  surfaces (`installed_base`, `attach_rate`, `complaint_rate`, `serious_event_rate`,
  `device_availability`) so they agree by construction — pinned at 42,498 on the synthetic estate.
- **Layer 3 — Classification.** Product → category/modality (`product_category_ref`), device class →
  risk per 21 CFR 860 (`device_class_ref`), complaint type → malfunction/injury/use-error grouping
  (`complaint_type_ref`) over public seeds; licensed GMDN term codes / IQVIA market data structural-
  only (`LICENSING.md`). Federated join, zero warehouse writes.
- **Layer 4 — Governance.** Post-market complaint and MDR records are FDA-regulated (21 CFR 820.198 /
  803) and auditable; never output complaint narratives, patient identifiers, or MDR free-text —
  counts and aggregates only; small-cell suppression on device/account-level cuts (`MIGRATION.md`
  Step 6).
- **Layer 5 — Decision records.** The "why" + the traps (the shared active-device denominator;
  cycle-time averages over the *closed* complement while first-time-fix is over *all* opened orders;
  MDR/serious trusted from the QMS, not re-derived; per-1k-device rates are not [0,1]-bounded and on
  the synthetic estate are not benchmarks). Carried in the `.tql` headers and
  `validation/golden-queries.md`.
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns vs
  `information_schema` + a compile test; golden queries pin values (validated live against a synthetic
  `device_core` warehouse, 2026-06-24).

## 4. The `.tql` format
Each surface is a `params { … }` block, a `let` block (reusable SQL fragments + `if` switches for the
optional `product_family` / `channel` filters), and an `in sql'' … ''` body that renders to native
warehouse SQL. Table backings are `${logical}` names resolved through `schema.tql` — re-pointing is
one file. Ratio surfaces keep the active-device denominator on its own `${device}` subquery so the
flow (revenue/complaints over a window) and the stock (active devices as-of the horizon) never
fan out against each other; `attach_rate`, `complaint_rate`, `serious_event_rate`, and
`device_availability` all reuse the identical device predicate, and `device_availability` subtracts
the open-corrective subset from 1.

## 5. Why "just files"
Diff-able, reviewable, portable. Changes go through PRs like code. ANSI-/Spark-portable SQL runs
across Snowflake, Redshift, Databricks, and BigQuery (`STANDARDS.md`); the only dialect-sensitive
idiom — the 2-arg `DATEDIFF(end, start)` in `complaint_closure_days` and `service_resolution`
(and `dimensions/time.tql`'s `days_since`) — is isolated and flagged in-line. Same framework as the
Provider-Ops, Healthcare-Payer, Real Estate, Insurance, Banking & Payments, and Wealth & Asset
Management siblings — different spine, identical discipline. The product → device → service/complaint
spine is the post-market companion to the commercial (sales/attach) spine, and a cousin of the
encounter → charge spine in the provider sibling.
