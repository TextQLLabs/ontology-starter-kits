# ana.md — context routing for the clinical-trials ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` (which routes *questions → governed surfaces*); this routes *context → its layer*.

## The three layers
1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed enrollment/
   safety logic, classification, governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/`.
   - Change process: **reviewed PR** — an admin approves. Like code (and like a validated system).
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples: `clinical_operations`, `data_management`, `site_management`, `safety_pv`,
     `medical_monitor`, `quality_gcp`, `biostatistics`, **`unblinded_dsmb`**.
   - **Entitlements live here — and BLINDING is the key one.** Arm-level / unblinded analysis is
     restricted to `unblinded_dsmb` / unblinded-statistician personas (`notes/governance-blinding-pii.md`
     §1); every default persona is arm-agnostic. Individual-SAE narratives are gated to safety/PV.
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions (the
governed "enrolled" definition, the MedDRA version, the data-cut) are ORG — personas never fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the surface +
  denominator (enrolled/screened) + data-cut + coding version.
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — never free-text verbatim
  AE terms; name the MedDRA/CTCAE version (`notes/coding-tuple.md`).
- Two definitions (enrolled vs randomized, severity vs serious) → name the governed one, flag the other.

## Governance note (blinding / PII aware)
- **Treatment arm is blinded** — never group/split by `arm`; arm-level + individual-SAE detail are
  **persona-gated** (`notes/governance-blinding-pii.md`). The SQL alone is not the barrier.
- Subject PII (initials/DOB/MRN) are join keys only; subject_id is a study pseudonym. Suppress
  subject counts below `min_cell_size`.
- The ontology is **read-only** over a validated EDC/CTMS (21 CFR Part 11); it never mutates source data.
- No update rights? Tell Ana "update this in context" → Ana opens a PR for an admin.

## Map
```
ana.md                           ← this file (read first)
config/org_context.md            ← ORG: agent instructions, CONFIG, governance (incl. blinding)
ontology/ + ontology/notes/      ← ORG: the governed model + decision records
behaviors/<role>/org_context.md  ← PERSONA: one folder per role + entitlements (incl. unblinded_dsmb)
users/<user>.context.md          ← PERSONAL: individual prefs (Ana writes here)
NAVIGATION.md                    ← question → governed surface routing
```
