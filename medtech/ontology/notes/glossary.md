# Glossary — canonical medical-device / diagnostics operations terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit *Starter definition* to your
company's reality and keep the structure. The durable asset is the pattern: one term → one governed
definition → one place it resolves. The **variance** column matters: the same word is defined
differently across the FDA, your QMS, your finance team, and your commercial org — name which.

| Term | Starter definition | Resolves via | Where definitions vary |
|---|---|---|---|
| **Product / SKU** | One marketed catalog item; grain `product_id`. A dimension, never a fact to count. | `relations/product.tql` · `notes/grain.md` | "Product" can mean SKU, product_line, or product_family; name the level. ERP SKU vs. marketed family differ. |
| **Capital** | A placed instrument (`product.category = 'capital'`) — imaging system, pump, analyzer, robot. The one-time placement. | `relations/product.tql` · `notes/commercial.md` | Some catalogs split capital into systems vs. accessories; lease/reagent-rental placements may not book as capital. |
| **Consumable** | The recurring pull-through (`category = 'consumable'`) — reagents, infusion sets, instruments. The razor-blade. | `notes/attach.md` · `notes/commercial.md` | Whether a given item is consumable vs. accessory vs. capital varies by catalog; name the split. |
| **Installed base** | Devices in the field that are `status = 'active'` and `install_date <= ${analysis_end_date}` — the active fleet, as-of the reporting date. | `installed_base.tql` · `notes/installed-base.md` | Active vs. ever-installed; as-of vs. average-over-window; in-warranty/in-contract subsets. |
| **Device (installed unit)** | One physical placed unit; grain `device_id`. The spine and the rate denominator. | `relations/device.tql` · `notes/grain.md` | One SKU → many devices; device identity (serial/asset-tag/UDI) may differ across sales, service, and quality systems. |
| **Decommissioned** | A retired/removed-from-service unit (`status = 'decommissioned'`) — **excluded** from the installed base and every rate denominator. | `notes/installed-base.md` · `notes/glossary.md` | Stale status (retired in field but still `active`) overstates the base; "decommissioned" vs. "deinstalled" vs. "returned". |
| **Attach rate** | Consumable revenue (windowed) ÷ active installed devices (as-of). The razor/razor-blade KPI. | `attach_rate.tql` · `notes/attach.md` | Revenue vs. unit attach; portfolio vs. per-platform; consumable-only vs. consumable+service. |
| **Complaint** | One post-market complaint; grain `complaint_id`, windowed on `received_date`. An FDA-regulated record. | `relations/complaint.tql` · `notes/complaints.md` | Received-date vs. event-date vs. closed-date cohort; what counts as a reportable "complaint" vs. a service note. |
| **Complaint rate** | Complaints received in the window per 1,000 active devices. | `complaint_rate.tql` · `notes/complaints.md` | Per-1k-installed vs. per-1k-sold vs. raw; by type vs. all. |
| **MDR / reportable** | A complaint flagged reportable to the FDA under **21 CFR 803** (`is_mdr`); death / serious injury / consequential malfunction. | `mdr_rate.tql` · `notes/governance-quality.md` · `filters/product.tql` (`is_mdr`) | Reportability is a QA determination; the 30-day vs. 5-day clock; aware-date vs. event-date. **Auditable.** |
| **Serious event** | A complaint flagged `is_serious` — injury / death / serious deterioration. The patient-safety signal. | `serious_event_rate.tql` · `notes/governance-quality.md` · `filters/product.tql` (`is_serious`) | "Serious" per MDR vs. per ISO/MDR-EU vs. internal; overlaps but not identical to MDR-reportable. |
| **CAPA** | Corrective and Preventive Action — the QSR (21 CFR 820) process triggered by complaint/quality trends. | `notes/governance-quality.md` | Not a column in this kit; complaint/MDR trends *inform* CAPA. Whether a complaint links to a CAPA is QMS-specific. |
| **First-time-fix (FTF)** | Service orders resolved on the first dispatch (`first_visit_resolved`) ÷ all orders in the window. | `service_resolution.tql` · `notes/field-service.md` | Denominator all-orders vs. corrective-only; "first visit" vs. "no repeat within N days". |
| **Device availability / uptime** | 1 − (active devices with an open corrective order ÷ active installed base), point-in-time. A proxy. | `device_availability.tql` · `notes/field-service.md` | Open-corrective proxy vs. measured telemetry uptime; corrective-only vs. all-open as "down"; snapshot vs. period-average. |
| **Service order** | One field-service event; grain `service_order_id`, windowed on `open_date`. | `relations/service_order.tql` · `notes/grain.md` | service_type repair/pm/install; corrective vs. preventive; resolution clock conventions. |
| **Channel** | `sales_txn.channel` = `direct` \| `distributor`. Distributor price ≠ end-customer sell-through. | `notes/commercial.md` · `filters/product.tql` (`of_channel`) | Direct vs. distributor; a distributor masks many end customers under one `account_id`. |
| **Device class (FDA)** | Risk class I / II / III per **21 CFR 860** (`device_class`); rolls to low/moderate/high. | `reference/terminology/device_class.csv` · `notes/terminology-join-pattern.md` | A SKU's actual class is a regulatory record; class drives the premarket pathway (exempt / 510(k) / PMA). |
| **Account** | One customer account (hospital / IDN / clinic / lab); grain `account_id`. Customer-confidential. | `relations/account.tql` · `notes/governance-quality.md` §4 | Buying account vs. installed account; a GPO/IDN parent vs. its member sites; account-level cuts are gated. |
| **Modality** | Product-family rollup (imaging / monitoring / infusion / surgical / in_vitro_diagnostics) from the terminology seed. | `dimensions/product.tql` · `reference/terminology/product_category.csv` | Bespoke per portfolio — override the seed. |

> **Scope note (from `schema.tql`):** this is the *medical-device / diagnostics company* vertical
> (the manufacturer side: commercial, installed base, field service, post-market quality). Hospital
> operations are the **provider-ops** sibling and pharma commercial is the **biopharma** sibling — don't
> stretch these terms onto them.

## How to override
1. Edit the row (or add one) with your company's definition; reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge. Regulated terms (MDR, serious, complaint) change only with
   RAQA sign-off (`notes/governance-quality.md`).
