# ana.md — context routing for the insurance ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` (which routes *questions → governed surfaces*); this routes *context → its layer*.

## The three layers
1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed ratio/reserve
   logic, classification, governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/`.
   - Change process: **reviewed PR** — an admin approves. Like code.
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples for a carrier: `underwriting`, `actuary`, `claims`, `finance`, `distribution`,
     `compliance`, `executive`.
   - **Entitlements live here.** Medical/sensitive claim detail, reserve/large-loss MNPI, and
     individual-claimant access are persona properties (`notes/governance-pii.md` §3–4) — default
     personas see aggregates; only entitled personas reach claimant/reserve grain.
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions (the
governed loss-ratio basis, earned-premium recognition, a LOB rollup) are ORG — personas never fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the surface +
  basis (incurred/earned/accident-year) + LOB + as-of.
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — never free-text product
  names; name the NAIC/ISO version (`notes/coding-tuple.md`).
- Two definitions (incurred vs paid, accident vs calendar year, written vs earned) → name the
  governed one, flag the other.

## Governance note (PII / fair-pricing aware)
- Claimant-level, medical, reserve, and large-loss detail are **persona-gated** — the SQL alone is
  not the barrier (`notes/governance-pii.md`). Default to aggregates.
- Geographic/protected-class **rating** analysis is regulated — aggregate + cross-product suppress
  (`governance-pii.md` §2).
- Context files are **definitions and policy, never PII or claim narrative.** Personal files hold
  preferences, not policyholder data.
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
