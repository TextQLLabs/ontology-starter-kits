# Commercial product revenue — the governed definition

**Status:** Adopted · **Surfaces:** `product_revenue.tql`

The top-line commercial KPI: how much revenue, how many units, and how many distinct buying accounts a
product (or family / channel) generated over a window. Reads the **sales_txn** grain (`notes/grain.md`),
optionally joined to `product` for the family cut.

## Revenue = Σ `sales_txn.revenue` over order lines in the window

- **Source = `sales_txn`, the sales order line.** `product_revenue.tql` returns
  `revenue = SUM(s.revenue)`, `units = SUM(s.units)`, and `accounts = COUNT(DISTINCT s.account_id)`
  over lines where `order_date BETWEEN window_start AND window_end`, optionally filtered to a
  `product_family` (joins `product`) and/or a `channel`.
- **Windowed on `order_date`** — the booking / recognition date carried on the line. Revenue is
  attributed to the period the order falls in.
- **`accounts = COUNT(DISTINCT account_id)`** is the buying-account count, not the line count and not
  the installed-account count — it answers "how many customers bought" in the window.

A reported revenue without "Σ sales-line revenue, windowed on order date, for period X, channel/family
Y" stated is unfooted — say the basis.

## The three numbers are one population, three summaries

`revenue`, `units`, and distinct `accounts` come from the *same* windowed cohort of order lines. They
are not interchangeable: revenue ÷ units is an average selling price (mixes capital and consumable
unless you filter category); revenue ÷ accounts is revenue per buying account. Name which.

## Capital vs. consumable vs. service — filter, don't blend

`product.category` is `capital` | `consumable` | `service`. Total `product_revenue` with no category
filter sums all three — a placed imaging system, its reagent reorders, and its service contract all
land in one number. That is fine for a top-line total, but for any per-device or attach view you must
split: attach (`notes/attach.md`) is *consumable* revenue specifically. When asked "revenue per
device," confirm whether they mean consumable attach (the recurring pull-through) or total — they are
different questions on different grains (`notes/grain.md`).

## Rejected / alternative definitions (name which you mean)

- **Bookings vs. recognized revenue vs. shipped vs. invoiced.** `sales_txn.revenue` windowed on
  `order_date` is the line-level booking/recognition figure the reference model carries. Finance may
  recognize capital revenue over an install/acceptance milestone or ratably for service contracts; if
  the source distinguishes booked / shipped / recognized, confirm which `revenue` represents and which
  date drives the window on re-point. Don't present an order-date booking as GAAP recognized revenue
  without confirming.
- **Channel: direct vs. distributor.** `channel` is `direct` | `distributor`. Distributor revenue is
  the price *to the distributor*, not end-customer sell-through; mixing the two distorts ASP and
  account counts (a distributor is one `account_id` masking many end customers). The surface lets you
  filter `channel` — name it; don't blend gross direct and distributor revenue silently.
- **Gross vs. net of returns/rebates/GPO chargebacks.** Whether `revenue` is gross or net of returns,
  rebates, and GPO chargebacks is a source-system question. Confirm on re-point — net-revenue
  conventions vary materially in medtech.
- **Revenue per buying account vs. per installed account.** `COUNT(DISTINCT account_id)` here is
  *buying* accounts in the window. Installed accounts (those with an active device) come from `device`
  (`notes/installed-base.md`) and are a different population. Don't conflate.

## On re-point
Confirm `sales_txn` is the order-line grain (1 row / line), that `revenue` / `units` are populated and
their gross/net basis, that `order_date` is the intended window date, and the `channel` and
`product.category` domains. Dry-run before trusting against finance's reported numbers.
