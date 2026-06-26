# Deep Dive — everything in this ontology, and how it works

A technical tour for someone who wants to *really* understand the build: the architecture, every
layer, the classification engine, the `.tql` format, governance, and the acronyms. If
`GETTING_STARTED.md` is "how do I use it," this is "what is it, exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how a wealth/asset firm thinks about its
data, as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Client, Household, Account/Portfolio, Position, Security,
   Transaction, Advisor, Benchmark, Fee (the *entity spine*).
2. **Define the metrics** — what "AUM" or "return" precisely means, as one governed definition, so
   the same question always returns the same number.
3. **Encode the rules** — what counts as AUM, time-weighted vs money-weighted return, who may see
   holdings, how instruments classify.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs read-only, and shows the SQL. Deterministic generation from reviewed definitions,
not probabilistic text-to-SQL.

## 2. Repository map
```
README.md / GETTING_STARTED.md / MIGRATION.md / DEEP_DIVE.md   orientation
STANDARDS.md   alignment to FIBO / ISO 20022 / OpenFIGI / GICS / GIPS + sibling convergence
SOURCES.md     citation index (URL, version, access date)
LICENSING.md   public (ships) vs licensed (structural-only: CUSIP, GICS mapping)
NAVIGATION.md  routing table — Ana reads FIRST to map intent → files
ana.md         context routing: org / persona / personal (incl. MNPI entitlements)
config/org_context.md   agent instructions, CONFIG, governance
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   client, account, account_value, position, security, transaction, advisor, benchmark, fee
  dimensions/  asset_class, sector (GICS), client, time
  filters/     compare (generic) + security (asset-class/sector/FIGI)
  queries/     9 governed surfaces (the metrics)
  notes/       return-definition (TWR vs MWR), grain, identity-resolution, coding-tuple,
               asset-classification, aum/fee/concentration definitions, governance-mnpi-pii, glossary
reference/terminology/   public seeds (asset_class, gics_structure, FIGI) + loader
databases/custody_core/  the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic custody/portfolio model; keys `client_id` / `account_id` /
  `security_id`. `account_value` (series) drives AUM + returns; `position` (snapshot) drives
  composition. The grain distinction is load-bearing (`notes/grain.md`).
- **Layer 2 — Metrics.** Nine governed surfaces in `ontology/queries/`. The headline one is
  `time_weighted_return` — TWR governed, MWR exposed separately (`notes/return-definition.md`).
- **Layer 3 — Classification.** Asset class + GICS structure + FIGI, as dimensions/filters over
  public seeds; the licensed per-security GICS/CUSIP mapping is structural-only (`LICENSING.md`).
  Federated join, zero warehouse writes (`notes/terminology-join-pattern.md`).
- **Layer 4 — Governance.** PII, small-cell suppression, **MNPI / information barriers** (persona-
  gated holdings), GIPS-aligned return (`notes/governance-mnpi-pii.md`, `config/org_context.md`).
- **Layer 5 — Decision records.** The "why" behind each definition + the cross-cutting traps
  (grain, identity, identifier tuple).
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns against
  `information_schema` + a compile test; golden queries pin values.

## 4. The `.tql` format
Each surface is a `params { … }` block (typed params with defaults), a `let` block (reusable SQL
fragments + `matchSet`/`if` switches), and an `in sql'' … ''` body that renders to native warehouse
SQL. Table backings are `${logical}` names resolved through `schema.tql` — re-pointing is one file.

## 5. Why "just files"
Everything is diff-able, reviewable, portable. Changes go through PRs like code: propose → diff →
review → approve → audit. No proprietary store, no lock-in. Same framework as the Healthcare and
Banking & Payments siblings — different spine, identical discipline.
