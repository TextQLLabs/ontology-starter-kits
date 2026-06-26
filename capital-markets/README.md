# Capital Markets / Sell-Side Trading Ontology

A **document of expertise** for capital-markets / sell-side trading data — the entity vocabulary,
governed metric definitions, asset-class / counterparty-rating / venue classification, the MNPI &
information-barrier & trade-surveillance governance that markets businesses live under, and the
hard-won *known failure modes* of working with instruments, trading books, counterparties, trades,
positions, P&L, and market/credit risk across a markets division of a bank or broker-dealer.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or
> a form to fill out** — treating it that way is the fastest way to build a model nobody trusts.
> It is a warm-start *corpus* that Ana reads as context, and a head start on the model **you and
> Ana build against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how:
> connect your data and let **Ana scan it and propose your North Star and the use case that fits**
> (trading performance & P&L, market risk & limits, or exposure & concentration) — you just confirm
> or redirect — then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. For the file-by-file map, see [`NAVIGATION.md`](NAVIGATION.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy (signed market value for
long vs. short, a position *snapshot as-of date* vs. a flow *window*, trade notional vs. position
market value, VaR as a point-in-time risk-date number, P&L sign conventions, gross vs. net
exposure), and why each metric is shaped the way it is. The `.tql` files are the **governed metric
layer you grow into** — one file type among many, not where you start. When you connect the repo to
Ana, Ana reads all of it as context and proposes its own additions back as git commits you review —
a **malleable, self-maintaining semantic layer** (see `NORTH_STAR.md` → *Why this works*), not a
static template.

> 🧭 **Scope.** This is the **markets / sell-side trading book of record** specifically — a markets
> division of a bank or broker-dealer (instrument → book → counterparty → trade → position → P&L →
> risk). It models **trading flow, P&L, positions, and market/credit risk**. Buy-side wealth / asset
> management is the separate sibling **wealth** starter, and retail / commercial banking is the
> separate sibling **finserv** starter — neither is part of this spine. Same six-layer framework,
> different spine.

> 🔒 **No customer data.** Built from public conventions + a generic reference model; nothing here is
> real trading data and the reference model is synthetic. Ships only free / public classification (an
> asset-class → super-asset-class rollup, an IG/HY rating-grade convention, and a lit/dark/OTC venue
> typing). Licensed market & reference data (Bloomberg, Refinitiv, rating-agency feeds) is modeled
> **structurally** and sourced from the customer's licensed feed — never bundled. See
> [`reference/terminology/README.md`](reference/terminology/README.md). Runs **read-only**.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | [`ontology/schema.tql`](ontology/schema.tql), [`ontology/relations/`](ontology/relations/) | Instrument, Book (desk), Counterparty, Trade (execution), Position (snapshot), P&L (daily), Risk (daily). |
| **2 — Metrics** | [`ontology/queries/`](ontology/queries/) | Nine governed surfaces: trading volume, trading P&L, position value, gross/net exposure, VaR utilization, DV01 exposure, counterparty exposure, P&L volatility, position concentration. |
| **3 — Classification** | [`ontology/dimensions/`](ontology/dimensions/), [`ontology/filters/`](ontology/filters/), [`reference/terminology/`](reference/terminology/) | asset_class / counterparty rating / venue terminology — as dimensions, filters & public seeds (super-asset-class rollup, IG/HY grade, lit/dark/OTC venue type). |
| **4 — Governance** | [`config/`](config/), the warnings inline in `relations/` & `schema.tql` | MNPI handling, information barriers between desks/sides of the house, and trade-surveillance boundaries — modeled as access/persona policy, not analyzed attributes. |
| **5 — Decision records** | inline headers in [`ontology/schema.tql`](ontology/schema.tql), [`ontology/relations/`](ontology/relations/), [`ontology/queries/`](ontology/queries/) | Why each metric is shaped this way: signed MV, snapshot vs. window grain, notional vs. MV, VaR risk-date, P&L sign, gross vs. net — flagged at the point of use. (A `notes/` decision-record set accretes here as you and Ana ratify definitions.) |
| **6 — Validation** | [`validation/validate_tql.py`](validation/validate_tql.py) | Every `${ref}` resolves and all 9 governed surfaces render against the reference model; checks each referenced column against the live `information_schema` when you point it at a warehouse. |

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits; you
   confirm or redirect ([`NORTH_STAR.md`](NORTH_STAR.md) has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (an execution / trade store, a position/risk system, a P&L/PAA store,
   and a counterparty/reference-data master; read-only is enough). Point Ana at any existing context
   you have too (dbt models, a desk P&L dashboard, the risk report) — as corpus, not migration.
3. **Validate before you trust** — run [`validation/validate_tql.py`](validation/validate_tql.py)
   against your schema and fix what it finds (usually just [`ontology/schema.tql`](ontology/schema.tql)).
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**.
   The model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

The terminology seeds are already in the repo, so the grouping logic (super-asset-class rollup, IG/HY
classification, lit/dark/OTC venue typing) works with **zero writes to your warehouse** — Ana joins
them in its Python sandbox by default. See [`reference/terminology/README.md`](reference/terminology/README.md).

## Default model / dialect

Authored against a generic **sell-side markets** model (join keys `instrument_id` / `book_id` /
`counterparty_id`), ANSI/Spark-portable SQL. The semantic layer is fully separated from the physical
mapping: **every physical table name lives in [`ontology/schema.tql`](ontology/schema.tql)** as
generic `core.*` backings — so re-pointing the spine at *your* systems (an execution / trade store
for `trade`, a position/risk system for `position` and `risk`, a P&L / PAA store for `pnl`, and a
counterparty / reference-data master for `instrument` / `book` / `counterparty`) is one file, not a
dozen edits across surfaces.

> **Status:** v1 — statically validated and **live-validated** ([`validation/validate_tql.py`](validation/validate_tql.py)):
> every `${ref}` resolves and all 9 governed surfaces render and run against the reference model.
> Confirm table and column names against your own systems before trusting a number on a new connector.
