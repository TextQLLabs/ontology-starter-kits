# ana.md — context routing for the medical-device / diagnostics ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` / `ontology/queries/` (which route *questions → governed surfaces*); this routes
*context → its layer*.

## The three layers
1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed revenue/installed-
   base/attach/complaint/MDR/service logic, classification, and quality + customer-confidentiality
   governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/`.
   - Change process: **reviewed PR** — an admin approves. Like code. Regulated definitions (MDR,
     serious, complaint) change only with RAQA sign-off.
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples for a device company:
     - *commercial / sales-ops* — product revenue, units, buying accounts, installed base, consumable
       attach by family/channel/region; account-level cuts gated (`governance-quality.md` §4).
     - *RAQA / quality* — complaint rate, closure time, MDR-reportable share, serious-event rate;
       **regulated** measures, reported faithfully and named as auditable (`notes/governance-quality.md`).
     - *field-service ops* — service resolution, first-time-fix, device availability/uptime, service
       cost/backlog by family/region.
     - *regulatory* — MDR reportability timing and trends, device-class context, audit-facing views.
     - *executive* — top-line revenue, installed base, headline attach, fleet availability, post-market
       quality summary.
   - **Entitlements live here.** Account-level (named-customer) complaint/MDR/service/revenue detail is
     a persona property (`governance-quality.md` §4) — default personas see region/segment rollups.
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions (the attach
basis, the installed-base snapshot, the MDR/complaint-rate definitions, the availability proxy) are ORG —
personas never fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the surface + basis
  (which definition) + scope (family / category / channel / region / segment) + window AND as-of date.
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — never free-text product
  category, modality, device class, or complaint type; join the seed federated
  (`notes/terminology-join-pattern.md`).
- Two definitions (capital vs consumable, active vs ever-installed base, received- vs event-date
  complaint cohort, open-corrective vs measured uptime, portfolio vs per-platform attach) → name the
  governed one, flag the other.

## Governance note (regulated-quality & customer-confidentiality aware)
- **Identifiers are join keys only** — `device_id`/`product_id`/`account_id` never in outputs
  (`notes/governance-quality.md` §0).
- **Regulated records** — complaint/MDR/serious counts and reportability come from the FDA-regulated QMS
  (21 CFR 820 / 803); report them faithfully, never re-classify or massage, flag anomalies for QA
  (§1, §5). Reportability timing is auditable (§2).
- **Customer confidentiality / minimum necessary** — default to region/segment rollups; account-level
  (named-customer) detail needs persona entitlement (§4). Small cells (< `min_cell_size`) suppressed,
  including on the cross-product of grouping dimensions (§3).
- Context files are **definitions and policy, never regulated quality records or customer data.**
  Personal files hold preferences. Read-only against the QMS book of record; governed changes audited
  (§6).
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
