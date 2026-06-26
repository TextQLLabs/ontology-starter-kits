# Counterparty exposure — the governed definition (notional-based; concentration / top-counterparty share)

**Status:** Adopted · **Surfaces:** `counterparty_exposure.tql`

Who we traded with and how concentrated that activity is, over a window. Reads the **trade** grain
(one row per execution, `notes/grain.md`), windowed on `trade_date`. Aggregated by
`counterparty_id`; the surface never outputs a counterparty identifier (`notes/governance-mnpi.md`).

## Counterparty exposure = total notional, distinct counterparties, single-name concentration

- **Source = `trade`, windowed on `trade_date`.** `counterparty_exposure.tql` returns
  `total_notional = SUM(t.notional)`, `counterparties = COUNT(DISTINCT t.counterparty_id)`,
  `top_counterparty_notional` (the largest single counterparty's summed notional in the window), and
  `top_counterparty_share = top_counterparty_notional / NULLIF(SUM(t.notional), 0)`.
- **This is a notional-traded / activity measure, NOT a current credit exposure.** It answers "how
  much did we transact with each counterparty, and how concentrated is that flow" — a flow over a
  window, summed off `trade`. It is **not** mark-to-market credit risk, current/potential future
  exposure, or net settlement risk (see Rejected, below).
- **Concentration via top-counterparty share.** `top_counterparty_share` is the fraction of total
  windowed notional booked against the single largest counterparty — the simplest single-name
  concentration measure. Higher = more concentrated. The `top_counterparty_notional` subquery groups
  notional by `counterparty_id`, sums per name, and takes the max.

A reported counterparty exposure without "notional traded / top-name share, over window X" stated is
unfooted — say it is notional-based and name the window.

## Rejected / alternative definitions (name which you mean)

- **Notional traded vs. current credit exposure (MTM + add-on).** The governed metric is **executed
  notional over a window** — *activity*, not *risk*. True counterparty credit exposure is the
  mark-to-market replacement cost plus a potential-future-exposure add-on, netted by ISDA agreement
  and reduced by collateral/CSA — a different, snapshot, position-based number this model does not
  carry. Never present notional-traded as "credit exposure to" a counterparty; say "notional
  transacted with."
- **Gross notional vs. net of buys/sells.** Total notional is **gross** (both sides count). A net
  (buy − sell) view is different — use `side` (`filters/trade.tql`). For credit risk, netting is by
  legal agreement, not by trade side.
- **Top-name share vs. HHI vs. top-N share.** `top_counterparty_share` is the **single largest** name's
  share. A Herfindahl index (sum of squared shares) or a top-5/top-10 share captures concentration
  differently; pick the measure the credit-risk team uses.
- **Counterparty exposure vs. market (position) exposure.** This is credit-side (whom we faced);
  market/position exposure (how the book is positioned) is `notes/gross-net-exposure.md`. Different
  risks.
- **By counterparty vs. by counterparty parent / group.** Concentration should usually roll up to the
  ultimate parent (a banking group trades under many legal entities). This model keys on
  `counterparty_id`; if that is legal-entity-level, true group concentration is understated — confirm
  a parent hierarchy on re-point.

## Governance
Counterparty identity is sensitive (`notes/governance-mnpi.md`): the surface aggregates by
`counterparty_id` and outputs **counts and shares**, never a counterparty name/id. Apply small-cell
suppression to per-counterparty breakdowns; "the top counterparty" should be reported as a share, not
named, unless the requester is entitled.

## On re-point
Confirm `trade.notional` and `counterparty_id` grain, and whether `counterparty_id` is legal-entity or
parent-group level. If the question is credit risk (not activity), this surface is the wrong tool —
that needs an MTM/PFE exposure feed. Dry-run against the credit-risk team's exposure report.
