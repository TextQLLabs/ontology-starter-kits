# Licensing — what ships vs. what you source

This starter ships **only free / public-domain** classification. Licensed systems are modeled
**structurally** (columns + join logic exist) but their data is **never bundled** — source it from
the markets division's existing licensed feed and join by code. Same discipline as the sibling
starters (the Wealth & Asset Management starter bundles public asset-class / sector conventions, not
the Bloomberg/Refinitiv security master).

## Ships in this repo (public / redistributable)
| System | Form | Where |
|---|---|---|
| Asset class → super-asset-class + desk grouping | seed CSV | `reference/terminology/asset_class.csv` |
| Rating → grade (IG/HY) + numeric notch (public scale) | seed CSV | `reference/terminology/cpty_rating.csv` |
| Venue → venue type (lit/dark/OTC) + MIC region | seed CSV | `reference/terminology/venue.csv` |

> The `cpty_rating` seed is a generic **public rating-scale convention** (AAA…D → IG/HY + a notch
> number), **not** an agency feed. The `venue` seed uses the **public ISO MIC** convention. Hydrate
> the authoritative mappings from the customer's licensed feed before trusting ratings/venues against
> published references, and note the source + effective date (`SOURCES.md`).

## Structural only — source from the customer's licensed feed (DO NOT bundle)
| System | Why | How it's modeled |
|---|---|---|
| **Bloomberg / Refinitiv reference & market data** | vendor license | the security master, issuer hierarchies, prices, and curves come from the customer's licensed feed; we model `instrument.*` (id, asset_class, sector, currency, issuer) + join, not the descriptions or marks |
| **Authoritative ISIN ↔ FIGI cross-reference** | numbering-agency / vendor license | FIGI is **open** (the recommended `instrument_id`); the full ISIN cross-reference is customer-sourced — structural join key only |
| **Agency credit ratings (S&P / Moody's / Fitch)** | rating-agency license | `counterparty.rating` can carry the agency rating from the customer's licensed feed; the public IG/HY scale seed maps it — the **agency mapping itself** is not bundled |
| **SA-CCR / PFE counterparty exposure** | methodology + market data | counterparty exposure here is **traded notional**, not SA-CCR PFE — netting sets, collateral, and add-on factors require licensed/internal models; add as a backing if present |
| **Regulatory VaR / FRTB capital** | internal model + regulatory methodology | the surface VaR is a **1-day 95% management** figure; the regulatory 10-day 99% / FRTB Expected-Shortfall capital number comes from the customer's approved internal model |

## Rule of thumb
If a number could only be produced with a licensed subscription, an approved internal model, or a
proprietary methodology (a Bloomberg mark, an agency rating mapping, an SA-CCR PFE, a regulatory VaR),
the **data** is the firm's and stays in their warehouse; we provide the **modeling logic** (columns,
joins, classification seeds). When a customer brings a licensed feed, note it here with **license +
effective date**, keep the data in their warehouse, and join by code. Trades, positions, P&L, risk
snapshots, and counterparty records are operational data the customer already owns — those are modeled
fully. **Counterparty identity, position-level holdings, and per-book P&L are commercially sensitive**
and governed under information-barrier / Chinese-wall rules (`config/org_context.md`); they are never
bundled in this repo.
