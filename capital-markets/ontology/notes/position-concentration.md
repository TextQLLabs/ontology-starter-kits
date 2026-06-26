# Position concentration — the governed definition (top-instrument gross MV share)

**Status:** Adopted · **Surfaces:** `position_concentration.tql`

How concentrated the book is in a single name, **as of the reporting date**. Reads the **position**
snapshot (one row per book × instrument × `as_of_date`, `notes/grain.md`) filtered to
`${analysis_end_date}`. Built on **gross** (absolute) market value — concentration is about *size*,
regardless of direction.

## Position concentration = largest single instrument's gross MV / total gross MV

- **Source = `position`, filtered to `as_of_date = ${analysis_end_date}`.**
  `position_concentration.tql` returns `instruments = COUNT(DISTINCT pos.instrument_id)`,
  `top_instrument_gross_mv` (the largest single instrument's `SUM(ABS(market_value))`), and
  `top_instrument_share = top_instrument_gross_mv / NULLIF(SUM(ABS(pos.market_value)), 0)`.
- **Concentration uses ABS — gross, not net.** `market_value` is signed (+ long / − short,
  `notes/position-value.md`). A large short is as concentrated as a large long, so concentration sums
  `ABS(market_value)` per instrument and divides by total gross MV. Using net MV would let a long and
  short net to ~0 and hide a large two-sided position.
- **Single-name share.** `top_instrument_share` is the fraction of total gross MV in the single
  largest instrument — higher = more concentrated. The subquery groups gross MV by `instrument_id`,
  sums per name, and takes the max.
- **Point-in-time.** Snapshot read of one `as_of_date`; never summed across dates (`notes/grain.md`).

A reported concentration without "top-instrument share of total gross MV, as of date X, scope Y"
stated is unfooted — say the as-of.

## Rejected / alternative definitions (name which you mean)

- **Gross MV vs. net MV basis.** Governed concentration is on **gross** (`ABS`). A net-MV concentration
  is a different (and usually misleading) number — it can hide hedged two-sided exposure. Don't swap.
- **By instrument vs. by issuer vs. by asset class.** This is single-**instrument** concentration. An
  *issuer* concentration (many instruments from one issuer) or *sector* concentration is a different
  cut — join `instrument` and group by `issuer` / `sector` (`dimensions/instrument.tql`). Single-name
  risk is usually issuer-level; confirm which the risk team wants.
- **Top-1 share vs. HHI vs. top-N share.** `top_instrument_share` is the **single largest** name. A
  Herfindahl index or top-5/top-10 share captures the distribution differently — pick the team's
  measure.
- **Position concentration vs. counterparty concentration.** This is *what we hold*
  (`instrument_id`); counterparty concentration is *whom we traded with*
  (`notes/counterparty-exposure.md`). Different risks.
- **As-of snapshot vs. average concentration.** Point-in-time at `${analysis_end_date}`; an average
  over a window is separate (and must not naively sum snapshots).

## On re-point
Confirm whether single-name risk should be instrument- or issuer-level (join `instrument.issuer` if
issuer). Confirm `market_value` is signed and the snapshot date exists. Dry-run against the risk
team's concentration report.
