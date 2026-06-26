# ana.md — context routing for the capital-markets / sell-side ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` / `ontology/queries/` (which route *questions → governed surfaces*); this routes
*context → its layer*.

## The three layers
1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed volume/P&L/
   position/exposure/VaR/DV01/concentration logic, classification, MNPI & barrier governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/`.
   - Change process: **reviewed PR** — an admin approves. Like code.
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role and
   **barrier side**.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples for a markets division: `front-office` (trading desk / desk head), `market-risk`
     (VaR/DV01, limits), `credit-risk` (counterparty / credit exposure), `product-control`
     (finance / product control — official P&L & valuation), `compliance` (surveillance / MNPI /
     barriers), `executive`.
   - **Entitlements live here.** Instrument-/counterparty-/trader-/book-level detail, P&L/VaR detail,
     cross-desk and cross-barrier views, and surveillance-grade granularity are persona properties
     (`notes/governance-mnpi.md` §2–4) — default personas see aggregates within their own scope and
     barrier side. Examples:
     - *front-office (trading desk)* — volume, P&L, positions, exposure, VaR for **their own** books;
       no other desk's book across a barrier; no counterparty/client identities.
     - *market-risk* — VaR utilization, DV01, limit/breach status across books in scope; limit data
       gated to risk/management.
     - *credit-risk* — counterparty exposure and concentration (notional-traded; MTM/PFE if a credit
       feed exists); counterparty detail entitled, output as shares not names by default.
     - *product-control (finance)* — official trading/realized/unrealized P&L by desk/business; the
       authoritative P&L basis; no client identities.
     - *compliance / surveillance* — surveillance-grade trader/order detail under a **distinct, logged**
       entitlement; alerts never leak to trading personas.
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions (the P&L
basis, the net/gross exposure method, the VaR-utilization definition, the asset-class rollup) are ORG
— personas never fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the surface +
  basis (which definition) + scope (desk / asset class / counterparty / book) + as-of.
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — never free-text asset-
  class, rating, or venue names; join the seed federated (`notes/terminology-join-pattern.md`).
- Two definitions (net vs. gross exposure, realized vs. unrealized vs. total P&L, notional-traded vs.
  credit exposure, summed-standalone vs. diversified VaR, amount vs. return vol) → name the governed
  one, flag the other.
- **Mind the grain** — `trade`/`pnl` are flows summed over a window; `position`/`risk` are snapshots
  read as-of and never summed across dates; trade notional ≠ position market value; pnl/risk reach
  only the book grain (`notes/grain.md`, `notes/identity-resolution.md`).

## Governance note (MNPI / barrier / surveillance aware)
- **Identifiers are join keys only** — `counterparty_id`/name, `instrument_id`/issuer, `book_id`/
  trader/client ids never in outputs; report counts, sums, shares (`notes/governance-mnpi.md` §0).
- **MNPI & information barriers** — positions, P&L, risk, order flow are price-sensitive and barrier-
  controlled; default to aggregate, gate detail to entitled roles **and** the requester's barrier
  side; never move information across a Chinese wall (§2–3).
- **Small cells** (< `min_cell_size`) suppressed, including on the cross-product of grouping
  dimensions and complementary cells (§1).
- **Surveillance** is a distinct, gated, audited purpose; **limit breaches** (`var_utilization > 1.0`)
  are escalation events gated to risk/management (§4–5).
- Context files are **definitions and policy, never live positions, client orders, or MNPI.** Personal
  files hold preferences, not the book. Enterprise, barrier-aware, in-region, audit-logged storage
  only (§6).
- No update rights? Tell Ana "update this in context" → Ana opens a PR for an admin.

## Map
```
ana.md                           ← this file (read first)
config/org_context.md            ← ORG: agent instructions, CONFIG, governance
ontology/ + ontology/notes/      ← ORG: the governed model + decision records
behaviors/<role>/org_context.md  ← PERSONA: one folder per role + entitlements + barrier side (per deployment)
users/<user>.context.md          ← PERSONAL: individual prefs (Ana writes here)
NAVIGATION.md                    ← question → governed surface routing
```
