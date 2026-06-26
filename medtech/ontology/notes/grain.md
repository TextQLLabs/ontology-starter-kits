# Grain — product vs. account vs. sales_txn vs. device vs. service_order vs. complaint

**Status:** Adopted · **Read before any revenue, installed-base, attach, complaint, MDR, or service count**

Medical-device / diagnostics operations data has several grains that fan out into each other; joining
across them without care multiplies counts and double-states activity. This is the central trap of
the medtech vertical — the analog of the real-estate property/unit/lease/ledger fan-out and the
provider-ops encounter/census/charge trap. Every governed surface anchors on exactly one grain and
reaches the others only through declared keys (`notes/identity-resolution.md`).

| Backing (`schema.tql`) | Grain | Count / sum this for… |
|---|---|---|
| `product` | 1 / product (SKU) | catalog rollups; the capital/consumable/service split; FDA class — **a dimension, never a fact to count** |
| `account` | 1 / customer account | distinct buying/installed entities; segment + region cuts — NOT order volume |
| `sales_txn` | 1 / sales order line (many per account, per product) | revenue, units, consumable attach — NOT device counts |
| `device` | 1 / **installed unit** in the field | installed base, and the denominator behind attach, complaint, and availability rates — **the spine** |
| `service_order` | 1 / field-service event (many per device over time) | resolution time, first-time-fix, corrective backlog → availability — NOT device counts |
| `complaint` | 1 / complaint (regulated) | complaint rate, MDR share, closure time, serious-event rate — NOT device counts ⚠️ FDA-regulated |

## The traps

- **The installed device is the denominator, not the SKU.** Per-1k-device rates (complaint rate,
  serious-event rate) and per-device attach all divide by **active installed units** (`device` where
  `status = 'active' AND install_date <= ${analysis_end_date}`), not by distinct products. A SKU is a
  catalog row; a device is a physical unit placed at a customer site. One product can have thousands
  of installed devices. Counting products where you meant devices collapses the denominator and
  inflates every rate.

- **Counting sales lines as devices.** `sales_txn` is one row per order line, and a capital placement,
  many consumable reorders, and a service contract for the *same* installed unit are all separate
  lines. `COUNT(*)` on `sales_txn` is a line count, never a device count or an account count — for the
  installed base use `device`; for buying accounts use `COUNT(DISTINCT account_id)`. A device is not
  reliably one-to-one with a sales line: a capital sale *places* a device, but consumable/service
  revenue keeps flowing against that already-installed unit with no new device row.

- **Capital vs. consumable vs. service revenue are different concepts.** `product.category` splits the
  catalog into `capital` (the placed instrument — imaging system, pump, analyzer, robot),
  `consumable` (the recurring pull-through — reagents, infusion sets, instruments), and `service`
  (service contracts). The attach metric (`notes/attach.md`) deliberately puts *consumable* revenue
  over *active devices* — the razor/razor-blade view. Blending capital and consumable into one
  "revenue per device" mixes a one-time placement with recurring pull-through and answers neither
  question. Filter by category, name which.

- **Complaints and service orders are per-event, windowed on different dates.** A complaint is windowed
  on `received_date` (intake), a service order on `open_date`. Both fan out N-per-device. Never
  `COUNT(DISTINCT device_id)` off `complaint` or `service_order` and call it an installed-base count —
  it silently drops every device with no complaint / no service event and is the wrong grain anyway.
  Count complaints/orders on their own grain; reach the installed base through `device`.

- **Window vs. as-of.** Two clocks coexist (`notes/identity-resolution.md`, this kit's surfaces):
  - **Window** (`received_date` / `open_date` / `order_date` `BETWEEN window_start AND window_end`) —
    flow counts: complaints received, orders opened, revenue booked *during* a period.
  - **As-of** (`install_date <= ${analysis_end_date}` and `status = 'active'`) — the installed-base
    **snapshot**: which units are live *as of the reporting date*. Every per-1k-device and per-device
    denominator is this as-of snapshot, NOT a windowed count.
  Mixing them — e.g. dividing a full-year complaint flow by an installed base measured at a different
  point — is the most common reconciliation error against a quality team's own numbers. The headline
  surfaces pin the snapshot to `${analysis_end_date}` (`schema.tql`); state it.

- **`device_availability` is a point-in-time snapshot, not a windowed rate.** It counts active devices
  with an *open* corrective order *right now* (`is_corrective AND close_date IS NULL`) against the
  active installed base — a current uptime proxy, no window (`notes/field-service.md`). Don't read it
  as "availability over the quarter."

## Why these live apart

Booked revenue (`sales_txn`), the installed fleet (`device`), service activity (`service_order`), and
post-market complaints (`complaint`) are four different denominators for four different questions. They
reconcile through `product_id` / `account_id` / `device_id` (`notes/identity-resolution.md`) but are
never interchangeable counts — keep each in its own scalar subquery rather than one joined SELECT,
exactly as the governed surfaces do (every per-1k-device surface computes the active-device count as a
separate subquery for precisely this reason).
