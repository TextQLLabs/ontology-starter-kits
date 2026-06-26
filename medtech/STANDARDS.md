# Standards this ontology stands on

Aligned to the established medical-device / diagnostics quality, regulatory, and nomenclature
standards so it's credible to a device maker's commercial-ops, field-service, post-market-quality, and
regulatory-affairs teams and portable across the ERP/CRM, field-service, and complaint/QMS books of
record. The entity spine (product → device (installed unit) → account, plus sales transaction, service
order, complaint) is a least-common-denominator you can map SAP, Salesforce, ServiceMax, TrackWise, or
Veeva Vault QMS onto.

## Quality & regulatory standards
- **FDA 21 CFR Part 820 — Quality System Regulation (QSR).** The device quality-system rule.
  **§820.198 (complaint files)** governs complaint handling — intake, evaluation, investigation, and
  timeliness — which is exactly what `complaint_closure_days` (open count + average days-to-close over
  the closed complement) measures. Complaint records and closure timing are auditable.
  *(Note: FDA's Quality Management System Regulation (QMSR) final rule harmonizes Part 820 with
  ISO 13485, effective Feb 2026 — the complaint-handling obligation carries over; pin which regime your
  data reflects.)*
- **FDA 21 CFR Part 803 — Medical Device Reporting (MDR).** The mandatory reporting rule for deaths,
  serious injuries, and certain malfunctions. `complaint.is_mdr` and the `mdr_rate` surface trace
  here — an MDR-reportable complaint is one the QMS's decision tree flagged as reportable per Part 803.
  `complaint.is_serious` (injury / death / serious deterioration) maps to the seriousness criteria. We
  model the **flag**, not the decision — the QMS supplies the determination (`MIGRATION.md` Step 5).
- **FDA 21 CFR Part 860 — Device classification (risk class I / II / III).** The risk-based class that
  determines premarket pathway (exempt / 510(k) / PMA). `product.device_class` ∈ {I, II, III} and
  `reference/terminology/device_class.csv` trace here (Class I low / II moderate / III high). Public.
- **UDI / GUDID — Unique Device Identification (21 CFR 830) + the Global UDI Database.** The
  device-identity standard: a **UDI-DI** (device identifier, the production-independent key for the
  catalog/`product`) plus a **UDI-PI** (production identifiers — lot, serial, expiry — that
  distinguish an installed unit / `device`). The `product` ↔ `device` split mirrors the UDI-DI ↔
  UDI-PI distinction; GUDID is the public attribute source for a marketed device.
- **ISO 13485 — Quality management systems for medical devices.** The international QMS standard most
  device makers certify to (and the basis FDA's QMSR harmonizes with). The complaint-handling,
  CAPA-adjacent, and field-service obligations behind `complaint_*` and `service_resolution` /
  `device_availability` align to ISO 13485 clauses (8.2.2 complaint handling, 7.5.x servicing).
- **GMDN / EMDN — device nomenclature.** The **Global Medical Device Nomenclature** (GMDN, used by
  GUDID/FDA) and the **European Medical Device Nomenclature** (EMDN, used by EUDAMED) are the generic
  device-type vocabularies. `product.product_family` and `reference/terminology/complaint_type.csv`
  (malfunction / injury / use-error grouping) are designed to align to GMDN/EMDN + **IMDRF** adverse-
  event/problem coding; the licensed GMDN term codes are sourced structurally from the customer's
  feed (`LICENSING.md`).

## Why this matters
Commercial-ops, field-service, post-market-quality, and regulatory-affairs teams think in **ratios
and classifications** (revenue, attach, installed base, complaint rate, MDR-reportable share,
serious-event rate, closure/resolution time, first-time-fix, availability), not raw transactions or
complaint rows. Anchoring to these standards lets us say "this is the MDR-reportable share per 21 CFR
803," "device class follows 21 CFR 860," or "the complaint grouping aligns to GMDN/IMDRF" and reuse
public classification.

## ANSI / Spark portability
The surfaces are authored in ANSI-/Spark-portable SQL so they run across Snowflake, Redshift,
Databricks, and BigQuery. Date literals use the portable `DATE '…'` form. **One** dialect-sensitive
idiom is isolated and flagged in-line in the `.tql`, and was the one exercised in the synthetic
validation:
- **Date difference in days** (`complaint_closure_days`, `service_resolution`): the **2-arg
  `DATEDIFF(end, start)`** is Spark/Databricks. On Redshift use
  `DATEDIFF(day, received_date, closed_date)` (and `DATEDIFF(day, open_date, close_date)`); on
  BigQuery `DATE_DIFF(closed_date, received_date, DAY)`; on Snowflake
  `DATEDIFF(day, received_date, closed_date)`. The same applies to `dimensions/time.tql`'s
  `days_since` helper and its `DATE_TRUNC`/`EXTRACT`/`TO_CHAR` rollups when composed.
Re-pointing is a `schema.tql` edit; dialect tuning, if any, is confined to that `DATEDIFF` form and
the `dimensions/time.tql` helpers.

## Convergence with the sibling starters
Shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`, governance
template) with the Provider-Ops, Healthcare-Payer, Real Estate, Insurance, Banking & Payments, and
Wealth & Asset Management starters. Same three structural patterns recur:
1. **A code is a tuple** (original + normalized + system + version) — applied to device class
   (21 CFR 860) and complaint grouping (GMDN/EMDN/IMDRF-versioned).
2. **Identity is resolved, not assumed** — the catalog **product** (UDI-DI grain) and the installed
   **device** (UDI-PI / serial grain) are distinct; the active-installed-base denominator is resolved
   once and shared by five surfaces, not recomputed.
3. **Classification is externalized** (product-category / device-class / complaint-type seeds, not
   hard-coded) — federated join, zero warehouse writes.
The product → device → service/complaint spine is the post-market companion to the commercial
(sales/attach) spine, and a cousin of the encounter → charge spine in the provider sibling.

## Sources & citations
Full provenance — every standard above with a stable URL and access date — is in **`SOURCES.md`**.
Cite from there, not from memory.
