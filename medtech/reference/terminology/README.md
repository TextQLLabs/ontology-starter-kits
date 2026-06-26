# reference/terminology — public classification seeds

Seeds that turn raw product/device/complaint attributes into analyzable concepts. The `.tql`
dimensions/filters join to them. **Only free / public classification ships here**; licensed
clinical/market data (e.g. GMDN, vendor IQVIA market shares) is structural-only (`../../LICENSING.md`).

## Two ways to use these seeds
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** Ana loads the CSV into its
Python sandbox and joins it to a read-only warehouse pull in-memory. Default.
**Path 2 — Materialize in the warehouse (optional).** Only for BI tools; needs write access.

| Seed | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.product_category` | product family → category + modality | public convention (override per portfolio) | product_family, category, modality |
| `terminology.device_class` | FDA risk class → risk + description | public 21 CFR 860 | device_class, risk, description |
| `terminology.complaint_type` | complaint type → malfunction / injury / use-error grouping | public convention (align to GMDN/MDR coding) | complaint_type, grouping, description |

## Licensed — source from the customer's feed (DO NOT bundle)
- **GMDN (Global Medical Device Nomenclature)** term codes — membership-licensed; map structurally
  from `product` if the customer subscribes.
- **IQVIA / vendor market-share** datasets — vendor-licensed; modeled structurally, never bundled.

## Why ship the structure, not the data
Product/device/complaint rows come from the customer's ERP/CRM, field-service system, and
post-market quality system (e.g. SAP, Salesforce, ServiceMax, TrackWise/Veeva QMS); we provide the
small, public **grouping logic** (category/modality rollup, FDA risk class, complaint grouping).
Same pattern as the real-estate and provider-ops starters.

## Build / refresh
```bash
python load_terminology.py            # product_category.csv + device_class.csv + complaint_type.csv
```
