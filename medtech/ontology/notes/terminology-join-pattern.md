# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public seeds (`reference/terminology/*.csv` — `product_category`, `device_class`, `complaint_type`)
are **not** written to the customer's warehouse. Ana loads the CSV into its Python sandbox and joins it
to a read-only warehouse pull in memory. Nothing is created or loaded in the customer's database.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** ERP/CRM (SAP, Salesforce), field-service (ServiceMax), and post-market quality systems
(TrackWise / Veeva QMS) are typically read-only to analytics, and medical-device companies do not want
analytics artifacts written into the regulated quality book of record (`notes/governance-quality.md`).
Federation keeps it pristine and the grouping logic versioned in git — and keeps regulated/confidential
data out of the seed entirely (the seeds are public classification only).

## What each seed adds (the rollups, not the facts)

| Seed (`schema.tql` backing) | Join | Adds |
|---|---|---|
| `product_category_ref` (`terminology.product_category`) | `pc.product_family = p.product_family` | `category` (capital/consumable/service) + `modality` rollup (imaging / monitoring / infusion / surgical / in_vitro_diagnostics) — the catalog rollup behind the attach split and modality cuts (`notes/commercial.md`, `notes/attach.md`) |
| `device_class_ref` (`terminology.device_class`) | `dc.device_class = p.device_class` | `risk` (low/moderate/high) + `description` — the FDA risk-class label per public **21 CFR 860** (Class I/II/III) (`notes/governance-quality.md`) |
| `complaint_type_ref` (`terminology.complaint_type`) | `cr.complaint_type = c.complaint_type` | `grouping` (malfunction / injury / use_error) + `description` — the complaint rollup for cutting complaint rate by type (`notes/complaints.md`) |

## Note on the default surfaces — they run seed-free

The shipped surfaces filter on attributes **already on the fact**: `product.category`,
`product.product_family`, `product.device_class`, `sales_txn.channel`, `complaint.is_mdr`,
`complaint.is_serious`, `device.status`. So `product_revenue`, `attach_rate`, `installed_base`,
`complaint_rate`, `mdr_rate`, `serious_event_rate`, `service_resolution`, and `device_availability` all
run with **zero terminology dependency**. The seeds add the *rollups* — the modality grouping, the
FDA-risk label, the complaint grouping — which you join federated only when a question needs them.
Mirrors the real-estate and provider-ops starters' seed-free path.

## When to materialize instead (Path 2)
Only if the customer wants a seed as a real table for BI tools — run the loader
(`reference/terminology/load_terminology.py`) with write access. Default stays federated.

## These seeds are illustrative conventions — override per portfolio

- **`product_category` is a convention, not the customer's catalog.** The bundled family→category→
  modality map (`imaging_ct → capital/imaging`, `diagnostics_reagent → consumable/in_vitro_diagnostics`,
  …) is an illustrative seed. A real company's product families, the capital/consumable/service split,
  and the modality taxonomy are **bespoke** — override the seed from the customer's ERP product master.
- **`device_class` is public (21 CFR 860)** and stable, but a given SKU's actual class comes from the
  customer's regulatory records — `product.device_class` should be fed from the source, not assumed.
- **`complaint_type` should align to the customer's QMS coding** (and ideally to GMDN/MDR coding) —
  override the grouping to match how the regulated complaint system classifies events.

## Licensed clinical / market content is NOT a seed

Full coded content beyond the public risk class is vendor-licensed — modeled **structurally**, never
bundled (`reference/terminology/README.md`, `LICENSING.md`):
- **GMDN (Global Medical Device Nomenclature)** term codes — membership-licensed; map structurally from
  `product` if the customer subscribes.
- **IQVIA / vendor market-share** datasets — vendor-licensed; modeled structurally, never bundled.
