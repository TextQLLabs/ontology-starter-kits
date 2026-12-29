# TextQL Ontology Starter Kits

Opinionated, domain-specific **starter ontologies** for TextQL — a running head start for standing up a governed semantic layer in your warehouse. Each kit is a self-contained folder with a North Star, governed metric definitions, terminology groupers, example questions, and getting-started guidance.

> **How these are meant to be used.** An ontology isn't something you finish before you build — it's a living, git-backed layer your agent reads, extends, and commits back to. A starter kit is the **seed**: drop it in, point Ana at your data, and let definitions accrete from the questions people actually ask. (Background: TextQL's [*Malleability Is All You Need*](https://textql.com) — the agent reads prior knowledge → explores only the frontier → answers → persists. Discovery is paid once, not re-incurred per request.)
>
> **Start with your North Star.** Every kit opens with `NORTH_STAR.md` — decide what the ontology is *for* (BI parity vs. analyst self-serve vs. operational) before you build. Each kit is a *document of expertise*, not a form to fill out.

## The kits

| Domain | Folder | What it covers |
|---|---|---|
| Healthcare (payer/provider) | [`healthcare/`](healthcare/) | Members, claims, PMPM & utilization, HCC/RAF risk adjustment, HEDIS/quality |
| Biopharma | [`biopharma/`](biopharma/) | Drug development, commercial, pharmacovigilance, market access |
| Clinical Trials | [`clinical-trials/`](clinical-trials/) | Enrollment, sites, endpoints, safety & operations |
| Capital Markets | [`capital-markets/`](capital-markets/) | Instruments, positions, P&L, risk & exposure |
| Financial Services | [`finserv/`](finserv/) | Accounts, transactions, customers, risk & compliance |
| Genomics | [`genomics/`](genomics/) | Samples, sequencing, variants, pipelines |
| Insurance | [`insurance/`](insurance/) | Policies, claims, underwriting, premiums & loss ratios |
| MedTech | [`medtech/`](medtech/) | Devices, complaints, quality, field actions |
| Provider Operations | [`provider-ops/`](provider-ops/) | Encounters, utilization, throughput, staffing |
| Real Estate | [`realestate/`](realestate/) | Properties, leases, occupancy, NOI |
| Wealth Management | [`wealth/`](wealth/) | Portfolios, holdings, AUM, advisors & performance |

## What's in each kit

A typical folder includes:
- **`NORTH_STAR.md`** — pick your archetype and define what the ontology is for.
- **`GETTING_STARTED.md`** / **`NAVIGATION.md`** — how to load and use the kit.
- **`ontology/`** — governed definitions (entities, metrics, terminology groupers, relations).
- **`QUESTION_LIBRARY.md`** — example questions a mature org in this domain should answer (a reference, not a checklist — Ana generates yours from your data).
- **`DEEP_DIVE.md`**, **`MIGRATION.md`**, **`config/`**, **`databases/`** — domain detail and setup.

## Checking filters

`tools/check_slice_isolation.py` tests every optional filter in every kit: a metric filtered to one state, segment or study must not change when the other slices' data is removed. It runs on synthetic data and needs no warehouse.

```bash
pip install duckdb sqlglot
python tools/check_slice_isolation.py
```

## Hands-on workshop

Each kit pairs with a hands-on workshop at **[textqllabs.github.io/workshops](https://textqllabs.github.io/workshops/)** — and every workshop is runnable directly with Ana (paste one prompt; she walks you through it on your own data).

---
*Synthetic, illustrative starter content. See `LICENSE`.*
