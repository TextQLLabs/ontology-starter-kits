# Deep Dive — everything in this ontology, and how it works

A technical tour: the architecture, every layer, the classification engine, the `.tql` format,
governance, and the acronyms. If `GETTING_STARTED.md` is "how do I use it," this is "what is it,
exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how a biopharma commercial org thinks
about its data, as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Product, Market, HCP, HCO, Territory/Rep, Rx, Sales, Call, Formulary (spine).
2. **Define the metrics** — what "market share" or "gross-to-net" precisely means, as one governed
   definition, so the same question always returns the same number.
3. **Encode the rules** — TRx vs NBRx, gross vs net, who sees prescriber-level data, how products classify.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs read-only, and shows the SQL. Deterministic generation from reviewed definitions.

## 2. Repository map
```
README.md / GETTING_STARTED.md / MIGRATION.md / DEEP_DIVE.md   orientation
STANDARDS.md   alignment to NDC / RxNorm / ATC / IDMP / OMOP / Open Payments + sibling convergence
SOURCES.md     citation index (URL, access date)
LICENSING.md   public (ships) vs licensed (structural-only: IQVIA/Symphony Rx, full WHO ATC)
NAVIGATION.md  routing table — Ana reads FIRST to map intent → files
ana.md         context routing: org / persona / personal (incl. prescriber-level entitlements)
config/org_context.md   agent instructions, CONFIG, governance
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   product, market, hcp, hco, payer_plan, territory, rep, rx, sales, call_activity, formulary
  dimensions/  product (TA/ATC), hcp (specialty/decile), geography, time
  filters/     compare (generic) + product/hcp
  queries/     9 governed surfaces (the metrics)
  notes/       rx-metrics (TRx/NRx/NBRx), gross-to-net, targeting, grain (+restatement), identity,
               coding-tuple, governance-hcp-pii, glossary
reference/terminology/   public seeds (therapeutic area, ATC level-1, specialty, NDC) + loader
databases/commercial_core/  the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic commercial model; keys `product_id` / `hcp_id` /
  `territory_id`. Rx is the demand signal (prescriber-grain), sales the revenue (territory-grain),
  calls the field activity (event-grain). The grain distinctions are load-bearing (`notes/grain.md`).
- **Layer 2 — Metrics.** Nine governed surfaces. Headlines: `market_share` (own/basket, TRx/NBRx)
  and `gross_to_net` (net/gross erosion — the pharma money metric).
- **Layer 3 — Classification.** Therapeutic area / ATC + specialty + NDC over public seeds; licensed
  Rx + full ATC structural-only (`LICENSING.md`). Federated join, zero warehouse writes.
- **Layer 4 — Governance.** HCP privacy, suppression, **PDMA samples, Sunshine Act spend,
  anti-kickback**, RWE-HIPAA (`notes/governance-hcp-pii.md`).
- **Layer 5 — Decision records.** The "why" + the traps (TRx/NBRx, gross/net, grain + licensed-data
  restatement, identity).
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns vs
  `information_schema` + a compile test; golden queries pin values (with data vintage).

## 4. The `.tql` format
Each surface is a `params { … }` block, a `let` block (reusable SQL fragments + `matchSet`/`if`
switches), and an `in sql'' … ''` body that renders to native warehouse SQL. Backings are
`${logical}` names resolved through `schema.tql`; float division uses the portable `* 1.0` idiom.

## 5. Why "just files"
Diff-able, reviewable, portable. Changes go through PRs like code. Same framework as the Healthcare,
Banking & Payments, Wealth, and Insurance siblings — different spine, identical discipline. **RWE**
(patient outcomes) reuses the healthcare-claims starter rather than duplicating it — the deliberate
line between "biopharma commercial" and "expand healthcare beyond payer/provider."
