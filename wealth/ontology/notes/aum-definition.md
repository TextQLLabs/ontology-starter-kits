# AUM & net flows — definition

**Status:** Adopted · **Surfaces:** `aum.tql`, `net_flows.tql`

## AUM
Assets under management = market value of **managed** portfolios at a valuation date.

- **Basis.** `point_in_time` (horizon snapshot) vs `average_12m` (mean of period-end book totals;
  smooths flows/markets — the billing and KPI basis). Pick one as governed per use; both ship.
- **What counts.** Managed AUM only (`mandate IN discretionary/advisory`). Decide explicitly
  whether to include **AUA** (assets under administration) and **AUS** (supervision) — they are
  *not* AUM. Document the inclusion rule here on deployment.
- **Source of truth.** Portfolio-level `account_value.market_value` (governed), not summed
  positions — see `notes/grain.md` for why they can diverge and which wins.
- **Open accounts only** (`close_date IS NULL`) for a current snapshot.

## Net flows (net new money)
Client contributions − withdrawals over a window, **excluding market movement** — the organic
growth number, separate from market beta. Sourced from `account_value.net_external_flow`; if
absent, derive from `transaction` where `flow_type='external'`.

- **In-kind transfers / reclassifications** may or may not count as flows — decide and document.
- Net flows + market return should reconcile to the AUM change over the window (a useful check):
  `AUM_end ≈ AUM_begin + net_flows + market_gain`.
