# Deep Dive — everything in this ontology, and how it works

A technical tour for someone who wants to *really* understand the build: the architecture, every
layer, the classification engine, the `.tql` format, governance, and the conventions. If
`GETTING_STARTED.md` is "how do I use it," this is "what is it, exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how a markets division thinks about its
trading data, as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Instrument, Book, Counterparty, Trade, Position, P&L, Risk (spine).
2. **Define the metrics** — what "trading volume," "gross/net exposure," "VaR utilization," or
   "counterparty exposure" precisely means, as one governed definition, so the same question always
   returns the same number.
3. **Encode the rules** — notional is gross activity (not risk-weighted); `market_value` is SIGNED
   (+ long / − short); positions are a point-in-time snapshot; total P&L is not always realized +
   unrealized; summed per-book VaR overstates portfolio VaR; who may see position/P&L/counterparty
   detail.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs read-only, and shows the SQL. Deterministic generation from reviewed definitions.

## 2. Repository map
```
README.md / GETTING_STARTED.md / MIGRATION.md / DEEP_DIVE.md   orientation
STANDARDS.md   alignment to FIX / FIGI / ISIN / CFI / Basel-FRTB / SA-CCR / MiFID-MIC + siblings
SOURCES.md     citation index (URL, access date)
LICENSING.md   public (ships) vs licensed (structural-only: Bloomberg/Refinitiv/agency feeds)
NAVIGATION.md  routing table — Ana reads FIRST to map intent → files
ana.md         context routing: org / persona / personal (incl. position/P&L entitlements)
config/org_context.md   agent instructions, CONFIG, governance
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   instrument, book, counterparty, trade, position, pnl, risk
  dimensions/  instrument (asset-class/sector/currency/issuer), book (desk/business/region), time
  filters/     compare (generic) + trade (asset-class/desk/side, long/short)
  queries/     9 governed surfaces (the metrics)
  notes/       notional-vs-risk, market_value sign, gross/net, VaR utilization, DV01, P&L
               decomposition, counterparty exposure, governance, glossary
reference/terminology/   public seeds (asset_class, cpty_rating, venue) + loader
databases/markets_core/  the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries · schema-mapping
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic sell-side trading model; keys `instrument_id` / `book_id` /
  `counterparty_id`. The **trade** is the execution grain; `position` is per book/instrument at an
  `as_of_date` (a point-in-time snapshot), `pnl` and `risk` are per book/day. The grain distinction
  (execution vs snapshot vs book-day) is load-bearing — fan-out between them, or summing a snapshot
  across dates, double-counts (`notes/position-value.md`).
- **Layer 2 — Metrics.** Nine governed surfaces. The headline ones are `trading_volume`,
  `trading_pnl`, and `gross_net_exposure` — gross flow notional off the execution store, desk P&L
  split into realized/unrealized, and the long/short/gross/net book-shape from the SIGNED position
  snapshot (`notes/trading-pnl.md`, `notes/gross-net-exposure.md`).
- **Layer 3 — Classification.** Instrument → asset class / super-asset-class / desk grouping, book →
  desk / trading-business / region, counterparty → IG/HY rating, venue → lit/dark/OTC + MIC region,
  over public seeds; licensed Bloomberg/Refinitiv/agency feeds structural-only (`LICENSING.md`).
  Federated join, zero warehouse writes.
- **Layer 4 — Governance.** Sensitive-identifier inventory (counterparty identity, position-level
  holdings, and per-book P&L are commercially sensitive — aggregate before output), small-cell
  suppression, **information-barrier / Chinese-wall** controls; persona entitlements gate who reaches
  position/P&L/counterparty detail vs desk/business-line aggregates (`config/org_context.md`).
- **Layer 5 — Decision records.** The "why" + the traps (notional is gross activity not risk; SIGNED
  `market_value`; snapshot-not-additive positions; total P&L ≠ realized + unrealized in general;
  summed VaR overstates portfolio VaR; counterparty notional ≠ SA-CCR PFE).
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns vs
  `information_schema` + a compile test; golden queries pin values (validated live against a synthetic
  `markets_core` warehouse, 2026-06-24).

## 4. The `.tql` format
Each surface is a `params { … }` block, a `let` block (reusable SQL fragments + `if` switches for the
optional `asset_class` / `desk` filters), and an `in sql'' … ''` body that renders to native warehouse
SQL. Table backings are `${logical}` names resolved through `schema.tql` — re-pointing is one file.
The optional `asset_class` / `desk` cuts render as empty join/filter fragments under default params
(so the default surfaces touch only the fact table). Concentration surfaces
(`counterparty_exposure`, `position_concentration`) use a `MAX` over a grouped subquery for the
single-name top share; position surfaces share the same `as_of_date = ${analysis_end_date}` snapshot
predicate so `position_value` and `gross_net_exposure` agree by construction.

## 5. Why "just files"
Diff-able, reviewable, portable. Changes go through PRs like code. ANSI-/Spark-portable SQL runs
across Snowflake, Redshift, Databricks, and BigQuery (`STANDARDS.md`); the only mildly
dialect-sensitive idiom — `STDDEV(...)` (sample vs population) with `SQRT(252)` in `pnl_volatility` —
is isolated and flagged. Same framework as the Wealth & Asset Management, Banking & Payments,
Insurance, Healthcare-Payer, Provider Operations, and Real Estate siblings — different spine,
identical discipline. The instrument → trade → position → P&L spine is the **sell-side (markets)**
companion to the **buy-side** holdings → performance spine in the Wealth & Asset Management sibling,
and a close cousin of the contract → transaction → financials spine in the Banking & Payments sibling.
