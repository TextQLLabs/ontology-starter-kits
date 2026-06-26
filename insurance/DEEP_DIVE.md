# Deep Dive — everything in this ontology, and how it works

A technical tour for someone who wants to *really* understand the build: the architecture, every
layer, the classification engine, the `.tql` format, governance, and the acronyms. If
`GETTING_STARTED.md` is "how do I use it," this is "what is it, exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how an insurance carrier thinks about
its data, as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Policyholder, Policy, Coverage, Premium, Claim, Producer (spine).
2. **Define the metrics** — what "loss ratio" or "combined ratio" precisely means, as one governed
   definition, so the same question always returns the same number.
3. **Encode the rules** — incurred vs paid, earned vs written, accident vs calendar year, who may
   see claimant/reserve detail.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs read-only, and shows the SQL. Deterministic generation from reviewed definitions.

## 2. Repository map
```
README.md / GETTING_STARTED.md / MIGRATION.md / DEEP_DIVE.md   orientation
STANDARDS.md   alignment to ACORD / NAIC / FIBO + sibling convergence
SOURCES.md     citation index (URL, access date)
LICENSING.md   public (ships) vs licensed (structural-only: ISO peril, PCS cat codes)
NAVIGATION.md  routing table — Ana reads FIRST to map intent → files
ana.md         context routing: org / persona / personal (incl. claimant/reserve entitlements)
config/org_context.md   agent instructions, CONFIG, governance
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   policyholder, policy, coverage, premium, claim, claim_transaction, producer
  dimensions/  line_of_business (NAIC), peril, geography, time
  filters/     compare (generic) + policy/claim
  queries/     9 governed surfaces (the metrics)
  notes/       loss-ratio, premium (written/earned), reserves (case/IBNR), frequency/severity,
               grain, identity-resolution, coding-tuple, governance-pii, glossary
reference/terminology/   public seeds (NAIC lines, peril taxonomy) + loader
databases/policy_core/   the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic policy-admin/claims model; keys `policy_id` /
  `policyholder_id` / `claim_id`. Premium is an **earned series**; claims carry paid + case reserve.
  The grain distinction (policy vs coverage vs claim vs transaction) is load-bearing (`notes/grain.md`).
- **Layer 2 — Metrics.** Nine governed surfaces. The headline ones are `loss_ratio` /
  `combined_ratio` — incurred losses / earned premium, accident-year (`notes/loss-ratio-definition.md`).
- **Layer 3 — Classification.** NAIC line-of-business + peril grouping over public seeds; licensed
  ISO/PCS codes structural-only (`LICENSING.md`). Federated join, zero warehouse writes.
- **Layer 4 — Governance.** PII, suppression, **fair-pricing/redlining**, medical-claim sensitivity,
  reserve MNPI (`notes/governance-pii.md`, `config/org_context.md`).
- **Layer 5 — Decision records.** The "why" + the traps (written/earned, paid/incurred/IBNR, grain,
  identity).
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns vs
  `information_schema` + a compile test; golden queries pin values.

## 4. The `.tql` format
Each surface is a `params { … }` block, a `let` block (reusable SQL fragments + `matchSet`/`if`
switches), and an `in sql'' … ''` body that renders to native warehouse SQL. Table backings are
`${logical}` names resolved through `schema.tql` — re-pointing is one file. Ratio surfaces keep
premium and claims in separate scalar subqueries to avoid grain fan-out.

## 5. Why "just files"
Diff-able, reviewable, portable. Changes go through PRs like code. Same framework as the Healthcare,
Banking & Payments, and Wealth & Asset Management siblings — different spine, identical discipline.
The claims/reserve modeling is a close cousin of the healthcare claims spine.
