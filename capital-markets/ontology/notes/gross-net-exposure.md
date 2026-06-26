# Gross / net exposure — the governed definition (long / short / gross / net via signed MV)

**Status:** Adopted · **Surfaces:** `gross_net_exposure.tql`

The book-shape metric: directional bias (net) vs. balance-sheet usage (gross), decomposed into long
and short legs. Reads the **position** snapshot (one row per book × instrument × `as_of_date`,
`notes/grain.md`) filtered to `${analysis_end_date}`. Built entirely on the **signed**
`market_value` (+ long / − short — `notes/position-value.md`).

## The four numbers, all from signed market_value as of one date

`gross_net_exposure.tql` returns, over `pos.as_of_date = ${analysis_end_date}`:

- **`long_mv` = SUM(CASE WHEN market_value > 0 THEN market_value ELSE 0 END)** — the long leg
  (positive total).
- **`short_mv` = SUM(CASE WHEN market_value < 0 THEN market_value ELSE 0 END)** — the short leg
  (**negative** total; it keeps its sign).
- **`gross_mv` = SUM(ABS(market_value))** — long leg plus the *magnitude* of the short leg
  (`long_mv − short_mv` in signed terms). Balance-sheet footprint / capital usage.
- **`net_mv` = SUM(market_value)** — longs minus the magnitude of shorts (`long_mv + short_mv` in
  signed terms). Directional bias.

The identities hold by construction: `gross_mv = long_mv + ABS(short_mv)` and
`net_mv = long_mv + short_mv` (short_mv ≤ 0). Net/gross is the standard "directionality ratio" — near
0 means market-neutral, near ±1 means directional.

A reported exposure without "long / short / gross / net from signed MV, as of date X, scope Y" stated
is unfooted — say which leg and the as-of.

## Sign discipline (the one that bites)

- **`short_mv` is negative.** It is the signed sum of short positions, not their magnitude. Gross
  therefore uses `ABS` (`SUM(ABS(market_value))`), not `long_mv + short_mv` (that would be net). If you
  want short *size* as a positive number, take `ABS(short_mv)`.
- **Net can be small while gross is large.** A hedged / market-neutral book nets to ≈ 0 but carries
  large gross. Reporting only net hides the balance-sheet usage; reporting only gross hides the
  directional bet. Keep both — that is the whole point of the surface.

## Rejected / alternative definitions (name which you mean)

- **Gross vs. net exposure.** The two answer different questions (capital usage vs. directional bias).
  Never silently swap; a long/short book looks empty on net and full on gross.
- **MV-based vs. notional-based vs. delta-adjusted (beta-adjusted) exposure.** This surface measures
  exposure in **market value of positions**. A derivatives or rates book may want *delta-adjusted* or
  *notional* exposure (DV01 for rates — `notes/dv01-exposure.md`), and an equity book may want
  *beta-adjusted* net. Those are different, model-dependent exposure definitions — name which; this
  one is MV.
- **Position exposure vs. counterparty exposure.** This is *market* exposure (how the book is
  positioned). *Counterparty* exposure (credit risk to whom we traded with) is a different metric off
  `trade` (`notes/counterparty-exposure.md`).
- **As-of snapshot vs. average exposure.** Point-in-time at `${analysis_end_date}`; an average over a
  window is a separate metric (and must not naively sum snapshots — `notes/grain.md`).

## On re-point
Confirm `market_value` is signed as assumed (longs +, shorts −) — if shorts are stored positive with a
separate direction flag, the CASE logic must change. Confirm the snapshot date exists. Decide whether
the desk wants MV, notional, or delta-adjusted exposure before trusting against their risk report.
