# Identity resolution — the device → product, device → account, and complaint → device chains

**Status:** Adopted · **Applies to:** every join across the model · **Pairs with:** `notes/grain.md`

The model is a star around the **device** spine (the installed unit), held together by three join
keys. Most fan-out bugs (`notes/grain.md`) are really *which key joins to which, and is it 1:1 or
1:N*. Verify the keys and cardinalities on re-point before trusting any cross-grain number.

## The join keys and the chains

| Key | Lives on (PK) | Referenced as FK by | Cardinality |
|---|---|---|---|
| `product_id` | `product` | `sales_txn`, `device`, `service_order`, `complaint` | 1 product : N sales lines / devices / orders / complaints |
| `account_id` | `account` | `sales_txn`, `device` | 1 account : N sales lines / devices |
| `device_id` | `device` | `service_order`, `complaint` | 1 device : N service orders / complaints over its life |

**The chains:**
- `device → product`: `device.product_id = product.product_id` (every installed unit is one SKU; a SKU
  has many installed units — installed-base, attach, complaint, and availability denominators all read
  `device`, optionally joined to `product` to cut by family/category/class).
- `device → account`: `device.account_id = account.account_id` (every installed unit sits at one
  customer account; an account has many devices). The bridge for installed base / quality **by region
  or segment** — join `device` to `account` and read `account.region` / `account.segment`
  (`dimensions/geography.tql`).
- `complaint → device (→ product / account)`: `complaint.device_id = device.device_id`. A complaint
  also carries `product_id` directly. Reach the device's account/region through `device.account_id`.
  Many complaints per device — never count complaints as devices (`notes/grain.md`).
- `service_order → device (→ product / account)`: `service_order.device_id = device.device_id`; also
  carries `product_id` directly. `device_availability` reads `service_order` against `device` on
  `device_id`; resolution/first-time-fix read `service_order` alone (no device join needed).
- `sales_txn → product / account`: `sales_txn.product_id` and `sales_txn.account_id` directly. A sales
  line has **no** `device_id` — booked revenue does not resolve to a specific installed unit. This is
  why attach is *consumable revenue (windowed) ÷ active devices (as-of)* and not a per-device join
  (`notes/attach.md`); the two sides live on different grains and clocks.

## What to do on re-point

1. **Confirm each PK is unique** (1 row per id) — a non-unique `device_id`, `product_id`, or
   `account_id` silently fans out:
   ```sql
   SELECT device_id, COUNT(*) c FROM core.device GROUP BY device_id HAVING COUNT(*) > 1; -- expect 0
   ```
   Repeat for `product.product_id` and `account.account_id`.
2. **Verify FK overlap** — does every `device.product_id` resolve to a `product`? Orphan FKs drop rows
   on INNER JOIN:
   ```sql
   SELECT COUNT(*) FROM core.device d LEFT JOIN core.product p USING (product_id)
     WHERE p.product_id IS NULL; -- expect 0
   ```
   Repeat for `device.account_id → account`, `sales_txn.{product,account}_id`,
   `complaint.device_id → device`, `complaint.product_id → product`,
   `service_order.device_id → device`, `service_order.product_id → product`.
3. **Confirm the device ↔ sales relationship.** A device row is the system of record for the installed
   base; a capital `sales_txn` line places it. There is no FK from `sales_txn` to `device` — confirm
   that placements in `sales_txn` are reflected as `device` rows (and decommissions as `status =
   'decommissioned'`), so the installed base and the sales ledger agree on re-point.
4. **Confirm `device_id` stability across systems.** The ERP/CRM (sales), the field-service system,
   and the post-market quality system may each carry their own unit identifier (serial number, asset
   tag, UDI). If `device_id` is not a single enterprise key shared across all three, a crosswalk must
   resolve them — otherwise complaint/service activity won't tie back to the right installed unit and
   per-device rates are wrong. UDI (Unique Device Identification, FDA 21 CFR 830) is the natural
   enterprise key where present.

## Governance
`device_id` / `product_id` / `account_id` are join keys only — never output columns
(`notes/governance-quality.md` §0). Account-level identity is customer-confidential; account/customer
names and `account_id` are join keys, and account-level cuts are persona-gated and small-cell
suppressed. Complaint/MDR records are FDA-regulated — see `notes/governance-quality.md`.
