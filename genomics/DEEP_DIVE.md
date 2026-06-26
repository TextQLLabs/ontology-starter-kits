# Deep Dive — everything in this ontology, and how it works

A technical tour: the architecture, every layer, the classification engine, the `.tql` format,
governance, and the acronyms. If `GETTING_STARTED.md` is "how do I use it," this is "what is it,
exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how a genomics lab thinks about its data,
as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Subject, Sample, Assay, Sequencing run, QC metric, Variant, Gene (spine).
2. **Define the metrics** — what "QC pass rate" or "diagnostic yield" precisely means, as one governed
   definition (PASS-only, per-assay threshold, pinned ClinVar version), so the same question always
   returns the same number.
3. **Encode the rules** — PASS-only, single genome build, samples-vs-subjects, and that **genomic
   data is inherently identifying**.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs **read-only**, and shows the SQL. Deterministic generation from reviewed definitions.

## 2. Repository map
```
README.md / GETTING_STARTED.md / MIGRATION.md / DEEP_DIVE.md   orientation
STANDARDS.md   alignment to GA4GH / VCF / HGVS / HGNC / ClinVar / SO / CLIA + sibling convergence
SOURCES.md     citation index (URL, access date)
LICENSING.md   public schemes (ship) vs large public refs (fetch + build-pin) + privacy gates
NAVIGATION.md  routing table — Ana reads FIRST to map intent → files
ana.md         context routing: org / persona / personal (incl. subject-linked gating)
config/org_context.md   agent instructions, CONFIG, governance (genomic privacy)
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   subject, sample, assay, sequencing_run, qc_metric, variant, gene, panel_target
  dimensions/  variant (significance/type/gene), assay, sample, time
  filters/     compare (generic) + variant
  queries/     9 governed surfaces (the metrics)
  notes/       lab-ops, variant-analysis, grain, identity, coding-tuple (build/version),
               governance-genomic-pii, glossary
reference/terminology/   public seeds (ClinVar tiers, variant type, assay type) + loader
databases/lims_core/     the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic LIMS + analysis model; keys `sample_id` / `subject_id` /
  `run_id`. Samples are the rate denominator; variants are event-grain (`notes/grain.md`).
- **Layer 2 — Metrics.** Nine governed surfaces across lab ops, QC, and variant analysis. All
  **aggregate** — none emit subject-linked variant calls.
- **Layer 3 — Classification.** ClinVar significance / SO variant type / assay category over public
  seeds; full ClinVar/HGNC/GENCODE fetched + build-pinned (`LICENSING.md`). Federated, zero writes.
- **Layer 4 — Governance.** **Genomic identifiability** (aggregate-only default), consent scope,
  secondary findings/ACMG, GINA, CLIA/CAP, suppression (`notes/governance-genomic-pii.md`).
- **Layer 5 — Decision records.** The "why" + the traps (PASS-only, ClinVar versioning, genome
  build, samples-vs-subjects).
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns vs
  `information_schema` + a compile test; golden queries pin values (with build + ClinVar version).

## 4. The `.tql` format
Each surface is a `params { … }` block, a `let` block (reusable SQL fragments + `matchSet`/`if`
switches), and an `in sql'' … ''` body that renders to native warehouse SQL. Backings are
`${logical}` names resolved through `schema.tql`; float division uses the portable `* 1.0` idiom.

## 5. Why "just files"
Diff-able, reviewable, portable, never mutating the validated pipeline. Changes go through PRs like
code. Same framework as the Healthcare, FinServ, and other Life-Sciences siblings — different spine,
identical discipline — plus a domain-specific constraint: **genomic data is inherently identifying**.
