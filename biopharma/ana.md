# ana.md — context routing for the biopharma commercial ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` (which routes *questions → governed surfaces*); this routes *context → its layer*.

## The three layers
1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed Rx/sales
   logic, classification, governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/`.
   - Change process: **reviewed PR** — an admin approves. Like code.
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples: `field_sales`, `sales_ops`, `brand_marketing`, `market_access`, `analytics`,
     `compliance`, `executive`.
   - **Entitlements live here.** Prescriber-level Rx/decile, sample histories, and HCP-spend
     detail are persona properties (`notes/governance-hcp-pii.md` §2–4) — default personas see
     aggregates; only entitled roles reach named-prescriber grain.
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions (the
governed Rx metric, the market basket, net-revenue basis) are ORG — personas never fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the surface +
  metric (TRx/NBRx, gross/net) + period + **data vintage** (licensed Rx is restated).
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — never free-text brand
  strings; name the ATC/NDC version (`notes/coding-tuple.md`).
- Two definitions (TRx vs NBRx, gross vs net) → name the governed one, flag the other.

## Governance note (HCP/PII aware)
- Prescriber-level Rx/decile, sample histories, and HCP-spend detail are **persona-gated** — the SQL
  alone is not the barrier (`notes/governance-hcp-pii.md`). Default to aggregates.
- Targeting/promotional analysis is subject to PDMA / Sunshine Act / anti-kickback / MLR review.
- RWE/patient data reuses HIPAA governance (the healthcare starter).
- Context files are **definitions and policy, never PII or licensed Rx data.** Personal files hold
  preferences, not prescriber data. No update rights? Tell Ana "update this in context" → PR for an admin.

## Map
```
ana.md                           ← this file (read first)
config/org_context.md            ← ORG: agent instructions, CONFIG, governance
ontology/ + ontology/notes/      ← ORG: the governed model + decision records
behaviors/<role>/org_context.md  ← PERSONA: one folder per role + entitlements (per deployment)
users/<user>.context.md          ← PERSONAL: individual prefs (Ana writes here)
NAVIGATION.md                    ← question → governed surface routing
```
