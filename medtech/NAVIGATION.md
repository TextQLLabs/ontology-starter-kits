# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the intent on the left;
open the files on the right; never guess classifications or metric definitions — they're here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   columns against the `relations/` expected-column lists; verify the grain before counting.
2. **Physical names live ONLY in `ontology/schema.tql`.** Surfaces reference `${logical}` backings.
3. **Know the grain** — product (SKU) vs. account vs. sale (order line) vs. device (installed unit)
   vs. service order vs. complaint. Don't fan-out counts; a device is the installed-unit grain, a
   sale is an order line (`relations/`).
4. **The installed-base denominator is *active* devices** — `status = 'active'` and
   `install_date <= ${analysis_end_date}`. Attach, complaint, serious-event, and availability rates
   all divide by it (`queries/installed_base.tql`); never divide by the full ship history.
5. **Point-in-time vs. window.** Installed base and device availability are as-of the reporting date
   (`${analysis_end_date}`); revenue, attach, complaint, MDR, serious-event, closure, and service
   surfaces are over a window. State which, and state the rate basis (per 1k active devices).
6. **Complaints are regulated.** Filter on `received_date` (intake), not the event date; counts, the
   `is_mdr` reportable flag (21 CFR 803), and closure timing (21 CFR 820.198) are auditable — name
   them precisely (`relations/complaint.tql`, `schema.tql` governance header).
7. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files
| If the user asks about… | Open |
|---|---|
| **Product revenue / units / buying accounts** | `queries/product_revenue.tql` · `dimensions/product.tql` |
| **Installed base / units in the field** | `queries/installed_base.tql` · `relations/device.tql` |
| **Attach rate / consumable pull-through** | `queries/attach_rate.tql` · `relations/device.tql` |
| **Complaint rate / post-market signal** | `queries/complaint_rate.tql` · `relations/complaint.tql` |
| **MDR-reportable share (21 CFR 803)** | `queries/mdr_rate.tql` · `relations/complaint.tql` |
| **Serious-event rate (injury / death)** | `queries/serious_event_rate.tql` · `relations/complaint.tql` |
| **Complaint closure / handling cycle time** | `queries/complaint_closure_days.tql` · `relations/complaint.tql` |
| **Field-service resolution / first-time-fix** | `queries/service_resolution.tql` · `relations/service_order.tql` |
| **Device availability / fleet uptime** | `queries/device_availability.tql` · `relations/service_order.tql` |
| **Product family / category / modality rollups** | `dimensions/product.tql` · `reference/terminology/product_category.csv` |
| **FDA device class / risk** | `dimensions/product.tql` (`device_class`, `risk_class`) · `reference/terminology/device_class.csv` |
| **Complaint-type groupings (malfunction / injury / use-error)** | `reference/terminology/complaint_type.csv` · `relations/complaint.tql` |
| **Territory / region / segment / account-type cuts** | `dimensions/geography.tql` · `relations/account.tql` |
| **Time rollups (year / month / quarter, days open)** | `dimensions/time.tql` |
| **Scoping filters (family, channel, active, MDR, serious)** | `filters/product.tql` · `filters/compare.tql` |
| **What a business term means (active base, per-1k basis, first-time-fix, received vs event)** | `NORTH_STAR.md` → *Known failure modes*; the relevant `relations/` header |
| **Why a unit / sale / complaint count looks doubled** | check the grain in `relations/` (device vs. sale vs. complaint) |
| **Setting up against a new warehouse / renaming tables** | `ontology/schema.tql` · `validation/validate_tql.py` |
| **Which market data is licensed vs public** | `reference/terminology/README.md` |
| **How terminology seeds join (federated vs materialized)** | `reference/terminology/README.md` |

## Repo map
```
README.md                   what this is + the six layers + quick start
NORTH_STAR.md               READ FIRST — let Ana propose your North Star from your data
GETTING_STARTED.md          step-by-step: connect Ana, validate, start asking
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + expected key columns
                            (product, account, sales_txn, device, service_order, complaint)
  dimensions/               grouping expressions (product/category/class, geography, time)
  filters/                  reusable predicates (compare + product/device/complaint)
  queries/                  governed query surfaces (the 9 metrics)
reference/terminology/      public classification seeds (product category, device class, complaint type)
validation/                 validate_tql.py — ${ref} resolution + render + information_schema check
```
