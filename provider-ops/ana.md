# ana.md — context routing for the health-system operations ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` / `ontology/queries/` (which route *questions → governed surfaces*); this routes
*context → its layer*.

## The three layers
1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed LOS/occupancy/
   CMI/readmission/denial/access logic, classification, PHI governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/`.
   - Change process: **reviewed PR** — an admin approves. Like code.
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples for a health system: `operations` (COO / hospital ops), `perioperative` (OR / surgical
     services), `revenue-cycle` (CFO / rev-cycle / patient financial services), `access` (clinic /
     ambulatory operations), `quality` (quality / patient safety), `executive`.
   - **Entitlements live here.** Patient-level access, provider-level performance cuts, and sensitive-
     service-line detail are persona properties (`notes/governance-phi.md` §2, §3, §7) — default
     personas see aggregates. Examples:
     - *operations (COO)* — system-wide throughput, ALOS, bed occupancy, discharge volume by facility/
       service line; no patient PHI.
     - *perioperative* — OR utilization, case volume, block use for **their** ORs; provider-level cuts
       gated.
     - *revenue cycle (CFO)* — denial / clean-claim by payer and service line; no patient PHI.
     - *access (clinic ops)* — no-show / cancellation by department; ambulatory throughput.
     - *quality* — readmissions, mortality disposition, ED LWBS; **operational** measures, named as
       distinct from CMS/HRRP risk-adjusted (`notes/readmission-operational.md`).
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions (the ALOS
basis, the occupancy bed-day method, the operational-readmission definition, the service-line rollup)
are ORG — personas never fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the surface +
  basis (which definition) + scope (facility / service line / payer / encounter type) + as-of.
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — never free-text DRG,
  service-line, or disposition names; join the seed federated (`notes/terminology-join-pattern.md`).
- Two definitions (inpatient vs observation, mean vs median/GMLOS LOS, operational vs CMS readmission,
  dollar- vs count-denial, staffed- vs licensed-bed occupancy) → name the governed one, flag the other.

## Governance note (PHI / minimum-necessary / provider-sensitive aware)
- **Identifiers are join keys only** — `patient_id`/`mrn`/`encounter_id` never in outputs; `birth_date`
  → age/age-band; ZIP → `zip3` (`notes/governance-phi.md` §0).
- **Minimum necessary / default to aggregate** — patient- or encounter-level detail needs an
  authorized, recorded reason (§2). Small cells (< `min_cell_size`) suppressed, including on the
  cross-product of grouping dimensions (§1, §4).
- **Sensitive service lines** (behavioral health, SUD, HIV, reproductive, genetic) and **provider-level**
  cuts are persona-gated (§3, §7).
- Context files are **definitions and policy, never PHI or patient data.** Personal files hold
  preferences, not patient records. BAA-covered, in-region storage only (§6).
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
