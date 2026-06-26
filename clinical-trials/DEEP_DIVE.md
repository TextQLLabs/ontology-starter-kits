# Deep Dive — everything in this ontology, and how it works

A technical tour: the architecture, every layer, the classification engine, the `.tql` format,
governance, and the acronyms. If `GETTING_STARTED.md` is "how do I use it," this is "what is it,
exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how a clinical-operations org thinks
about its data, as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Study, Site, Subject, Visit, AE, Deviation, Query (the spine).
2. **Define the metrics** — what "enrollment vs target" or "SAE rate" precisely means, as one
   governed definition, so the same question always returns the same number.
3. **Encode the rules** — enrolled vs screened, severity vs seriousness, that **arm is blinded**,
   who sees what.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs **read-only**, and shows the SQL. Deterministic generation from reviewed definitions.

## 2. Repository map
```
README.md / GETTING_STARTED.md / MIGRATION.md / DEEP_DIVE.md   orientation
STANDARDS.md   alignment to CDISC (SDTM/CDASH/CT) / MedDRA / CTCAE / ICH-GCP + sibling convergence
SOURCES.md     citation index (URL, access date)
LICENSING.md   public (ships) vs licensed (structural-only: MedDRA, WHODrug)
NAVIGATION.md  routing table — Ana reads FIRST to map intent → files
ana.md         context routing: org / persona / personal (incl. the BLINDING gate)
config/org_context.md   agent instructions, CONFIG, governance
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   study, site, subject, visit, adverse_event, deviation, query
  dimensions/  study (phase/TA), adverse_event (SOC/CTCAE), geography, time
  filters/     compare (generic) + subject
  queries/     9 governed surfaces (the metrics)
  notes/       enrollment, safety (AE/SAE), data-management, grain, identity, coding-tuple,
               governance-blinding-pii, glossary
reference/terminology/   public seeds (phase, CTCAE grade, subject status) + loader
databases/ctms_core/     the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic CTMS/EDC model; keys `study_id` / `site_id` / `subject_id`.
  Subjects are the rate denominator; visits/AEs/deviations/queries are event-grain
  (`notes/grain.md`).
- **Layer 2 — Metrics.** Nine governed surfaces across enrollment, site startup, safety, quality,
  and data management. All **arm-agnostic** by construction.
- **Layer 3 — Classification.** Trial phase / subject status / CTCAE over public CDISC+NCI seeds;
  MedDRA SOC structural-only (`LICENSING.md`). Federated join, zero warehouse writes.
- **Layer 4 — Governance.** **Blinding** (no arm-level cuts), patient PII, suppression, the
  safety-reporting boundary, GCP/21 CFR Part 11 read-only (`notes/governance-blinding-pii.md`).
- **Layer 5 — Decision records.** The "why" + the traps (enrolled/screened, severity/seriousness,
  grain, identity, MedDRA versioning).
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns vs
  `information_schema` + a compile test; golden queries pin values (with data-cut + MedDRA version).

## 4. The `.tql` format
Each surface is a `params { … }` block, a `let` block (reusable SQL fragments + `matchSet`/`if`
switches), and an `in sql'' … ''` body that renders to native warehouse SQL. Backings are
`${logical}` names resolved through `schema.tql`; float division uses the portable `* 1.0` idiom.

## 5. Why "just files"
Diff-able, reviewable, portable, and never mutating the validated EDC. Changes go through PRs like
code. Same framework as the Healthcare, FinServ, and other Life-Sciences siblings — different spine,
identical discipline — plus a domain-specific first-class governance constraint: **blinding**.
