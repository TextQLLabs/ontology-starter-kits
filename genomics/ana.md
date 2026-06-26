# ana.md — context routing for the genomics ontology

How context is organized in this workspace and where Ana reads or writes each kind. Sits above
`NAVIGATION.md` (which routes *questions → governed surfaces*); this routes *context → its layer*.

## The three layers
1. **ORG (shared, governed)** — applies to everyone. Enterprise definitions, governed lab-ops/variant
   logic, classification, governance.
   - Location: `config/org_context.md` · `ontology/` · `ontology/notes/`.
   - Change process: **reviewed PR** — an admin approves. Like code (and like a validated lab process).
2. **PERSONA / ROLE (shared within a function, governed)** — the lens + entitlements per role.
   - Location: `behaviors/<role>/org_context.md` (create per deployment).
   - Examples: `lab_operations`, `bioinformatics`, `lab_director`, `clinical_reporting`,
     `genetic_counseling`, `research`, `quality_clia`.
   - **Entitlements live here.** Subject-linked variant calls and rare-variant detail are
     persona-gated (`notes/governance-genomic-pii.md`) — default personas get aggregates;
     genetic-counseling/clinical-reporting roles reach subject-level findings under consent scope.
   - Change process: **reviewed PR**.
3. **PERSONAL (individual, immediate)** — one user's preferences.
   - Location: `users/<email-local-part>.context.md`.
   - Change process: **immediate, private**. Promote to persona/ORG via PR when shared.

## Routing rule
*Everyone? → ORG. A whole function? → persona. Just me? → personal.* Enterprise definitions (the
governed pathogenic-rate definition, the genome build, ClinVar version, per-assay thresholds) are
ORG — personas never fork them.

## Data & definition routing
- A governed surface exists → use it (`NAVIGATION.md` → `ontology/queries/`); name the surface +
  denominator (samples/subjects) + per-assay threshold + ClinVar version/genome build.
- No surface → discover, confirm against `databases/<schema>/`, draft, propose via PR.
- Classification resolves through `dimensions/` + `reference/terminology/` — PASS-only variants,
  approved HGNC symbols, named ClinVar version/build (`notes/coding-tuple.md`).
- Two definitions (pathogenic vs reportable-with-VUS) → name the governed one, flag the other.

## Governance note (genomic privacy aware)
- **Genomic data is inherently identifying.** Default to **aggregate**; subject-linked variant calls
  and rare-variant detail are **persona-gated** under consent scope (`notes/governance-genomic-pii.md`).
  The SQL alone is not the barrier.
- Subject ids are pseudonyms; suppress counts below `min_cell_size`, strictly for rare variants/genes.
- Research-grade calls are not clinical results (CLIA/CAP). Read-only over the validated pipeline.
- No update rights? Tell Ana "update this in context" → Ana opens a PR for an admin.

## Map
```
ana.md                           ← this file (read first)
config/org_context.md            ← ORG: agent instructions, CONFIG, governance (genomic privacy)
ontology/ + ontology/notes/      ← ORG: the governed model + decision records
behaviors/<role>/org_context.md  ← PERSONA: one folder per role + entitlements (per deployment)
users/<user>.context.md          ← PERSONAL: individual prefs (Ana writes here)
NAVIGATION.md                    ← question → governed surface routing
```
