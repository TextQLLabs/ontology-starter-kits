# Deep Dive — everything in this ontology, and how it works

A technical tour for someone who wants to *really* understand the build: the architecture, every
layer, the classification engine, the `.tql` format, governance, and the acronyms. If
`GETTING_STARTED.md` is "how do I use it," this is "what is it, exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how a real-estate owner-operator thinks
about its data, as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Property, Unit, Lease, Tenant, Lease Ledger, Property P&L, Work
   Order, Owner (spine).
2. **Define the metrics** — what "occupancy," "NOI," or "rent roll" precisely means, as one governed
   definition, so the same question always returns the same number.
3. **Encode the rules** — physical vs economic occupancy, contractual vs market rent, what's in
   operating expense (and what's below the line), who may see tenant/arrears detail.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs read-only, and shows the SQL. Deterministic generation from reviewed definitions.

## 2. Repository map
```
README.md / GETTING_STARTED.md / MIGRATION.md / DEEP_DIVE.md   orientation
STANDARDS.md   alignment to BOMA / NCREIF / IREM-NAA / OSCRE / MISMO + sibling convergence
SOURCES.md     citation index (URL, access date)
LICENSING.md   public (ships) vs licensed (structural-only: CoStar/RealPage market rents)
NAVIGATION.md  routing table — Ana reads FIRST to map intent → files
ana.md         context routing: org / persona / personal (incl. tenant/arrears entitlements)
config/org_context.md   agent instructions, CONFIG, governance
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   property, unit, lease, tenant, ledger, property_financial, work_order
  dimensions/  property (type→sector), geography (CBSA market), time
  filters/     compare (generic) + property/lease
  queries/     9 governed surfaces (the metrics)
  notes/       occupancy/rent basis, NOI definition, collections, leasing/renewal, operations,
               grain, governance-pii-fairhousing, glossary
reference/terminology/   public seeds (property-type, charge-type, CBSA) + loader
databases/property_core/  the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries · schema-mapping
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic property-management / asset-management model; keys
  `property_id` / `unit_id` / `lease_id` / `tenant_id`. The hierarchy is property → unit → lease;
  the ledger is per lease/period/charge; `property_financial` is the monthly P&L. The grain
  distinction (property vs unit vs lease vs ledger row) is load-bearing (`notes/grain.md`).
- **Layer 2 — Metrics.** Nine governed surfaces. The headline ones are `occupancy_rate`, `rent_roll`,
  and `noi` — physical occupancy on rentable units, in-place contractual rent, and the
  operating result above debt service (`notes/occupancy-rent.md`, `notes/noi-definition.md`).
- **Layer 3 — Classification.** Property-type → sector + charge-type → recoverable grouping + CBSA
  market over public seeds; licensed CoStar/RealPage market rents structural-only (`LICENSING.md`).
  Federated join, zero warehouse writes.
- **Layer 4 — Governance.** Tenant PII, suppression, **Fair Housing Act** (no protected-class
  attributes in leasing/pricing/screening), owner/fund segregation
  (`notes/governance-pii-fairhousing.md`, `config/org_context.md`).
- **Layer 5 — Decision records.** The "why" + the traps (contractual/market rent, physical/economic
  occupancy, NOI exclusions, grain, renewal modeling).
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns vs
  `information_schema` + a compile test; golden queries pin values.

## 4. The `.tql` format
Each surface is a `params { … }` block, a `let` block (reusable SQL fragments + `matchSet`/`if`
switches), and an `in sql'' … ''` body that renders to native warehouse SQL. Table backings are
`${logical}` names resolved through `schema.tql` — re-pointing is one file. Ratio surfaces keep
distinct grains (units vs leases vs ledger rows vs property P&L) on their own tables to avoid grain
fan-out; `renewal_rate` uses `matchSet basis` to switch between lease-count and rent-weighted
retention.

## 5. Why "just files"
Diff-able, reviewable, portable. Changes go through PRs like code. ANSI-/Spark-portable SQL runs
unmodified across Snowflake, Redshift, Databricks, and BigQuery (`STANDARDS.md`). Same framework as
the Healthcare, Insurance, Banking & Payments, and Wealth & Asset Management siblings — different
spine, identical discipline. The lease → ledger → property-P&L spine is a close cousin of the
contract → transaction → financials spine in the FinServ starters.
