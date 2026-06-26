# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to a markets business, point it at your warehouse, and
ship. That is the same mistake as building a rigid semantic layer in a BI tool, just
faster to make: you bake in decisions before you know which questions actually matter,
and you end up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary (instrument, book, counterparty, trade, position, P&L, risk), the
governed metric *definitions and the reasoning behind them*, the MNPI / information-barrier /
trade-surveillance governance, the [known failure modes](#known-failure-modes), the asset-class /
rating / venue classification — exists so that **Ana can read it as context** and so that *you*
start a conversation already knowing where this domain gets hard. It is a warm start, not a finished
model.

The model you actually ship is the one **you and Ana build against real questions**, in
your warehouse, committed to git as you go. This repo is the corpus you start from.

**And you won't fill anything out.** There's no questionnaire, no menu to pick from, no
homework. Ana does the work: it scans the data you've connected, proposes your North Star
and the use case that fits, and you confirm or redirect. Start there.

## Let Ana tailor this to you (the actual first step)

Connect your data and any context you have (dbt models, dashboards, docs) to a thread,
then paste this to Ana:

```
Look at the data connected to this thread and any context I've attached (dbt models, dashboards, docs). Based on what you actually see — not assumptions:
1. Summarize in 3-4 lines what we have: the key tables, the grain, and the domains it covers.
2. Ask me 5-7 sharp scoping questions to pin down what we're really doing — who will use this, what decision it changes on Monday morning, which use case fits, what "working" looks like in 30 days, and where our data is messiest. A few at a time, not all at once.
3. From my answers plus the data, recommend the use case that fits and draft our North Star: one short paragraph on what this ontology is for, plus the 6-8 questions it must answer in 30 days.
4. Save it as north_star.md in the ontology and propose it as a reviewed change, so every later step builds toward it.
```

That's the whole flow: **Ana scans → proposes a North Star → asks only what it can't infer
from the data → you confirm or redirect.** It takes minutes, not a survey, and it produces a
North Star grounded in *your* tables rather than a generic template. Everything else in this
repo exists to make that proposal sharper and to give you the vocabulary to refine it.

## What a North Star looks like (examples to spark yours)

Most capital-markets / sell-side teams land on a North Star adjacent to one of the three below.
These are **common examples, not a menu to pick from** — yours might be one of these, a blend,
or something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, terminology, and governance in this repo become
relevant once your North Star is set.

### A. Trading performance & P&L — "read the desk P&L and how stable it is"
**For:** desk heads, the head of trading, and the markets CFO / business-management office who own
the daily P&L narrative across desks and trading businesses.
**Lead with:** `queries/trading_volume.tql`, `trading_pnl.tql`, and `pnl_volatility.tql` — the desk
P&L dashboard: how much flow we did, what we made (split realized vs. unrealized), and how stable
the earnings are (daily and annualized P&L vol).
**The win:** one governed view where trading volume, P&L (with the realized/unrealized split stated),
and P&L volatility all reconcile to the same book grain and the same window — so trading, finance,
and business management stop arguing about whose P&L number is right.
**Failure mode to avoid:** mixing a flow *window* metric (volume, P&L over a period) with a
*snapshot as-of* metric (positions, risk on one date), or reading trading P&L without the sign
convention (gains positive, losses negative; realized + unrealized ≈ trading P&L). State the window
and the sign first.

### B. Market risk & limits — "are we inside our risk limits, and where's the rate exposure"
**For:** the market-risk function, desk risk managers, and the CRO's office monitoring limit
utilization and sensitivities across books.
**Lead with:** `queries/var_utilization.tql`, `dv01_exposure.tql`, and `gross_net_exposure.tql` —
VaR used vs. approved limit (>1.0 is a breach), aggregate DV01 (P&L impact of a 1bp parallel rate
move), and the long/short/gross/net shape of the book.
**The win:** a limit dashboard where VaR utilization is stated *as-of the risk date*, DV01 is summed
across books on that same date, and gross vs. net exposure shows directional bias against
balance-sheet usage — so risk and trading share one as-of picture instead of two.
**Failure mode to avoid:** reading VaR or DV01 as a window total — they are **point-in-time, on the
risk date** (`${analysis_end_date}`); summing them across dates is meaningless. And don't confuse
*net* exposure (directional bias) with *gross* exposure (balance-sheet usage); they answer different
questions. State the risk date and the gross/net basis first.

### C. Exposure & concentration — "where is the book concentrated, by name and by counterparty"
**For:** credit-risk and counterparty-risk teams, plus desk risk managers watching single-name and
single-counterparty concentration.
**Lead with:** `queries/counterparty_exposure.tql`, `position_concentration.tql`, and
`position_value.tql` — total counterparty notional with the top-name share, single-instrument
concentration as a share of gross MV, and net/gross mark-to-market position value as-of the
reporting date.
**The win:** a concentration view that names the largest counterparty and largest single instrument
*and* their share of the total — so credit and trading can see crowding before it becomes a problem,
on one governed footing.
**Failure mode to avoid:** summing **signed** `market_value` when you mean *exposure* — long and
short net against each other, so concentration must use `ABS(market_value)` (gross), while net MV is
the directional figure. And don't mix trade *notional* (a flow over a window) with position *market
value* (a snapshot). State signed-vs-gross and notional-vs-MV first.

*(Other common ones: cross-asset flow analysis — lead with `dimensions/instrument.tql`
(`asset_class`, `super_asset_class`) and `dimensions/book.tql` (`desk`, `trading_business`,
`region`); venue / execution-quality cuts — lead with the `venue` terminology seed. Same idea — Ana
drafts this from your data; you refine it, then lead with the surfaces that serve it.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- Executed trading volume (notional, trade count, quantity) over a window, by asset class and desk. →
  `queries/trading_volume.tql`
- Trading P&L over a window split into realized + unrealized components, by desk. → `queries/trading_pnl.tql`
- Daily P&L volatility — standard deviation of daily trading P&L, plus the annualized figure (× √252).
  → `queries/pnl_volatility.tql`
- Net (signed) and gross (absolute) mark-to-market position value as-of the reporting date. →
  `queries/position_value.tql`
- The book shape: long / short / gross / net exposure as-of the reporting date. → `queries/gross_net_exposure.tql`
- VaR limit utilization (VaR used over approved limit; >1.0 is a breach) on the risk date, by desk. →
  `queries/var_utilization.tql`
- Aggregate DV01 — the dollar P&L impact of a 1bp parallel rate move, summed across books on the risk
  date. → `queries/dv01_exposure.tql`
- Counterparty exposure: total notional traded, distinct counterparties, and the single-name
  concentration (largest counterparty's notional and its share). → `queries/counterparty_exposure.tql`
- Single-name position concentration: the largest instrument's gross MV and its share of total gross
  MV. → `queries/position_concentration.tql`

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate.

| Trap | Where it bites | Anchor |
|---|---|---|
| Signed `market_value` (long +, short −) | Summing positions nets long against short when you wanted exposure; concentration needs `ABS()` | `relations/position.tql`, `queries/position_value.tql`, `queries/gross_net_exposure.tql` |
| Position snapshot as-of date vs. window | Treating a point-in-time position/risk snapshot as additive over a period | `relations/position.tql` (snapshot grain), `queries/position_value.tql` |
| Trade notional vs. position market value | Mixing a flow-over-a-window (notional) with a snapshot mark (MV) | `relations/trade.tql`, `relations/position.tql` |
| VaR is point-in-time on the risk date | Summing VaR / DV01 across dates instead of reading one risk-date snapshot | `relations/risk.tql` (snapshot grain), `queries/var_utilization.tql`, `queries/dv01_exposure.tql` |
| P&L sign conventions | Losses dropped or double-counted; realized + unrealized must ≈ trading P&L | `relations/pnl.tql`, `queries/trading_pnl.tql` |
| Gross vs. net exposure | Reporting net (directional bias) when the question is gross (balance-sheet usage), or vice versa | `queries/gross_net_exposure.tql` |

Lead a stakeholder conversation with these and you are immediately the most credible
person in the room. That is what this repo is *for*.

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. dbt models, the desk P&L dashboard, a risk-limit
report, the spreadsheet where someone defined "the book." **Point Ana at all of it as additional
context.** You are not migrating it into a rigid schema; you are giving Ana more to read. This repo +
your existing definitions together are the starting corpus.

## Use it, and let the model accrete

This is the part the rigid-tool playbook gets wrong. **You do not finish the ontology and
then start asking questions. You ask questions, and the ontology grows from the answers.**

When you ask Ana something this repo doesn't cover — your CVA / counterparty-credit charge, your
intraday VaR backtest, your structured-products P&L attribution — Ana explores the frontier,
answers, and **proposes a write-back** as a git commit you review: a new surface, a discovered join,
a corrected basis. Over time the model gets more complete and exploration shrinks toward a "novelty
floor" instead of being re-paid on every question. (This is the [*malleable semantic
layer*](#why-this-works) idea — discovery paid once, amortized across every future question, with git
provenance on every change.)

Your job is not to author the whole model up front. Your job is to **establish the North
Star, seed it with this corpus, start asking real questions, and ratify what Ana proposes** via
normal git review. High-stakes definitions (anything in MNPI / information-barrier /
trade-surveillance scope, or the core P&L / VaR / exposure surfaces) go through human review before
merge.

## Why this works

The approach behind this repo is documented in TextQL's research:
**"Malleability Is All You Need: A Self-Maintaining Semantic Layer for Data Agents"**
(Baumstark, Tomitsuka, Ma — VLDB 2026). The short version: agents that re-discover a
warehouse on every question pay an "amnesia tax" — most of their tokens go to rediscovery,
results aren't reproducible, and nothing carries across engines. A version-controlled,
agent-writable semantic layer inverts that: read what's known → explore only the frontier
→ answer → commit. The measured result is a ~30% token reduction and a model that gets
*cheaper and more reliable* the more it's used.

This repo is a head start on that layer for capital-markets / sell-side trading — not a substitute
for building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.
