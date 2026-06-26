# ana.md — context routing for the real-estate ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` / `ontology/queries/` (which route *questions → governed surfaces*); this routes
*context → its layer*.

## The three layers
1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed NOI/occupancy/
   collections logic, classification, governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/`.
   - Change process: **reviewed PR** — an admin approves. Like code.
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples for an operator: `asset-management`, `property-management`, `leasing`, `finance`,
     `accounting`, `facilities`, `compliance`, `executive`.
   - **Entitlements live here.** Owner/fund scope, property-level financial / disposition MNPI, and
     residential tenant-level access are persona properties (`notes/governance-pii-fairhousing.md` §4–5) —
     default personas see aggregates and only their entitled owners; leasing personas are
     fair-housing constrained (§2). Examples:
     - *asset manager* — portfolio NOI / occupancy / valuation across **their** funds; no tenant PII.
     - *property manager* — operations (occupancy, work orders, delinquency) for **their** properties.
     - *leasing* — rent roll, expirations, renewals; **fair-housing constrained**, no protected-class
       or proxy analysis, no steering.
     - *finance / accounting* — collections, P&L, NOI; owner-segregated; REIT MNPI aware.
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions (the
governed NOI line scope, the physical-occupancy basis, the sector rollup) are ORG — personas never
fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the surface +
  basis (which definition) + scope (property type / market / owner) + as-of.
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — never free-text property
  or charge names; join the seed federated (`notes/terminology-join-pattern.md`).
- Two definitions (physical vs economic occupancy, rent roll vs billed vs collected, all-charge vs
  rent-only collections, NOI line scope) → name the governed one, flag the other.

## Governance note (PII / fair-housing / owner-segregation aware)
- **Owner/fund is a hard partition** — default to the persona's entitled `owner_id`; cross-owner
  views are separately entitled (`notes/governance-pii-fairhousing.md` §4). The SQL alone is not the barrier.
- **Fair housing** — leasing/pricing/screening/renewal analysis must not group, filter, or model on
  protected class or close proxies; aggregate + cross-product suppress; no steering
  (`governance-pii-fairhousing.md` §2–3).
- **Tenant-level / property-financial / disposition detail** is persona-gated; default to aggregates.
- Context files are **definitions and policy, never PII or tenant data.** Personal files hold
  preferences, not tenant records.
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
