# Standards this ontology stands on

Aligned to the established capital-markets / sell-side trading data and reporting standards so it's
credible to a markets division's front-office, market-risk, product-control, and credit-risk teams
and portable across trading books of record. The entity spine (instrument → trade → book, plus
position, P&L, risk, and counterparty) is a least-common-denominator you can map an OMS-EMS / FIX
execution store, Murex, Calypso, or an in-house risk engine onto.

## Instrument & trade identification standards
- **FIX Protocol** (Financial Information eXchange) — the messaging standard for trade execution. The
  `trade` spine (`side` = FIX `Side`, `quantity` = `OrderQty`, `price` = `Price`, `notional`, `venue`)
  is a FIX-mappable shape, so the model lines up with an OMS-EMS drop-copy or FIX trade capture.
- **FIGI** (Financial Instrument Global Identifier, OMG / Bloomberg OpenFIGI) — the **open, free**
  instrument identifier. `instrument.instrument_id` maps to a FIGI (or the customer's internal
  security master key); FIGI is the redistributable join key we recommend (`LICENSING.md`,
  `SOURCES.md`).
- **ISIN** (ISO 6166) and **CFI** (ISO 10962, instrument classification) — the
  international securities identifier and the classification code. `instrument.asset_class` /
  `sector` map to the CFI category/group; ISIN is a customer-sourced cross-reference (numbering-agency
  licensed in some jurisdictions — modeled structurally, not bundled).
- **ISO 4217 currency codes** — `instrument.currency` follows the three-letter ISO currency standard.

## Risk & exposure standards
- **Basel market-risk framework / FRTB** (Fundamental Review of the Trading Book, BCBS) — the
  market-risk capital and VaR conventions. `risk.var_95` is a **1-day 95%** Value-at-Risk in this
  model; regulatory market risk uses a 10-day 99% VaR (or FRTB Expected Shortfall) — the surface is
  the **management** VaR-utilization metric, explicitly **not** the regulatory capital number. VaR is
  **not additive** across books (diversification); `var_utilization` sums per-book VaR/limit as a
  limit-headroom proxy (`notes/var-utilization.md`, `STANDARDS` note below).
- **DV01 / PV01 (rates sensitivity convention)** — `risk.dv01` is the dollar P&L impact of a 1bp
  parallel rate move, the standard first-order rates-risk measure; it is **signed** and not additive
  in the risk-reducing sense across offsetting books (`notes/dv01-exposure.md`).
- **ISDA / SA-CCR (Standardised Approach for Counterparty Credit Risk, BCBS)** — the counterparty
  credit-exposure convention. `counterparty_exposure` here measures **traded notional concentration**,
  explicitly **not** SA-CCR potential-future-exposure (PFE) or current exposure — those require
  netting sets, collateral, and add-on factors not modeled in v1 (`notes/counterparty-exposure.md`,
  `LICENSING.md`).
- **External credit ratings (IG / HY)** — `counterparty.rating` and
  `reference/terminology/cpty_rating.csv` map a rating to investment-grade / high-yield and a numeric
  notch on a **public-scale convention**; the authoritative agency mapping is the customer's licensed
  feed (`LICENSING.md`).

## Venue & reporting standards
- **MiFID II / MIC (ISO 10383 Market Identifier Code)** — the execution-venue and venue-type
  convention. `trade.venue` and `reference/terminology/venue.csv` map a venue to a type
  (lit / dark / OTC) and a MIC region; the seed uses the public MIC convention (XNYS, XLON, XTKS, …)
  and lit/dark/SI/OTC venue typing that MiFID II transaction/transparency reporting organizes around.

## Why this matters
Front-office, market-risk, product-control, and credit-risk teams think in **identifiers, ratios, and
classifications** (notional, P&L, gross/net exposure, VaR utilization, DV01, single-name
concentration), not raw trade or position rows. Anchoring to these standards lets us say "this
instrument keys on FIGI," "this VaR is a 1-day 95% management figure, not the FRTB regulatory number,"
"counterparty exposure here is traded notional, not SA-CCR PFE," or "venue typing follows the ISO MIC
convention" and reuse public classification.

## ANSI / Spark portability
The surfaces are authored in ANSI-/Spark-portable SQL so they run across Snowflake, Redshift,
Databricks, and BigQuery. Date literals use the portable `DATE '…'` form; aggregates are `SUM`,
`COUNT`, `AVG`, `ABS`, `NULLIF`, `MAX`. **One** statistical surface is mildly dialect-sensitive and
was the one exercised in the synthetic validation:
- **Sample standard deviation + square root** (`pnl_volatility`, daily P&L volatility): `STDDEV(...)`
  and `SQRT(...)` are broadly cross-dialect — `STDDEV` / `STDDEV_SAMP` / `STDDEV_POP` and `SQRT` exist
  on Snowflake, Redshift, Databricks, and BigQuery. The one portability nuance is the **sample vs
  population** convention: bare `STDDEV` is sample on most engines but aliases to population on some —
  use `STDDEV_SAMP` explicitly to match and re-pin. The √252 annualization (trading days) is a
  modeling convention — adjust per calendar.
Re-pointing is a `schema.tql` edit; dialect tuning, if any, is confined to that one stdev choice and
the `DATE_TRUNC` / `EXTRACT` / `TO_CHAR` / `DATEDIFF` in `dimensions/time.tql`.

## Convergence with the sibling starters
Shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`, governance
template, `ana.md`) with the Wealth & Asset Management, Banking & Payments, Insurance, Healthcare-Payer,
Provider Operations, and Real Estate starters. Same three structural patterns recur:
1. **A code is a tuple** (original + normalized + system + version) — applied to instrument
   identification (FIGI / ISIN / CFI) and venue (MIC) classification.
2. **Identity is resolved, not assumed** (instrument / counterparty master) — multi-listing
   instruments and multi-entity counterparties are resolved through the reference master, not counted
   raw (concentration counts depend on it).
3. **Classification is externalized** (asset-class / rating / venue seeds, not hard-coded) —
   `notes/terminology-join-pattern.md` (federated, zero warehouse writes).
The instrument → trade → position → P&L spine is the **sell-side (markets)** companion of the
**buy-side** holdings → transaction → performance spine in the Wealth & Asset Management sibling, and a
close cousin of the contract → transaction → financials spine in the Banking & Payments sibling.

## Sources & citations
Full provenance — every standard above with a stable URL and access date — is in **`SOURCES.md`**.
Cite from there, not from memory.
