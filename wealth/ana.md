# ana.md — context routing for the wealth ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` (which routes *questions → governed surfaces*); this routes *context → its layer*.

## The three layers

1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed metric/return
   logic, classification, governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/` (glossary, return,
     grain, identity, coding, governance).
   - Change process: **reviewed PR** — an admin approves. Like code.
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples for a wealth/asset firm: `portfolio_manager`, `financial_advisor`,
     `research_analyst`, `risk`, `compliance`, `client_reporting`, `operations`.
   - **Entitlements live here.** MNPI / position-level / restricted-list access is a persona
     property (`notes/governance-mnpi-pii.md` §2) — default personas see aggregates; only entitled
     personas reach holding grain. Two roles may share connector scope and differ only in behavior.
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when it's shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions
(AUM basis, the governed return, a benchmark assignment) are ORG — personas never fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the
  surface/definition/benchmark/as-of.
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — never hand-typed
  tickers; name the GICS/asset-class version (`notes/coding-tuple.md`).
- Two definitions (TWR vs MWR, AUM vs AUA) → name the governed one, flag the other.

## Governance note (MNPI/PII-aware)
- Position-level detail, restricted lists, and cross-desk views are **persona-gated** — the SQL
  alone is not the barrier (`notes/governance-mnpi-pii.md`). Default to aggregates.
- Context files are **definitions and policy, never PII or holdings.** No client data, identifiers,
  or query outputs in any layer. Personal files hold preferences, not portfolios.
- No update rights? Tell Ana "update this in context" → Ana opens a PR for an admin.

## Map
```
ana.md                           ← this file (read first)
config/org_context.md            ← ORG: agent instructions, CONFIG, governance
ontology/ + ontology/notes/      ← ORG: the governed model + decision records
behaviors/<role>/org_context.md  ← PERSONA: one folder per role + entitlements (per deployment)
users/<user>.context.md          ← PERSONAL: individual prefs (Ana writes here)
NAVIGATION.md                    ← question → governed surface routing
```
