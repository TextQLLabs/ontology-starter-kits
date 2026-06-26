# Pattern: classification joins with ZERO warehouse writes (federated in Python)

**Status:** Adopted · **Applies to:** MCC/merchant and NAICS/industry classification, and any
crosswalk-backed grouping.

## The rule
Standing up this ontology keeps the customer's warehouse **read-only**. Classification crosswalks
(MCC, NAICS, ISO codes) **live in the ontology repo** (`reference/terminology/*.csv`), not in the
customer's database. When a surface needs to group codes, Ana **joins the CSV to the warehouse data
in its Python sandbox** — no `CREATE`, no load, no schema change.

## How it works
1. The crosswalk CSV is in the connected repo (e.g. `mcc_codes.csv`, `naics_codes.csv`).
2. Ana loads it into a pandas DataFrame.
3. Ana pulls **only what's needed** with read-only SQL — typically distinct codes + counts/sums, not
   bulk customer-level rows.
4. Ana joins in memory and aggregates.

## Join shapes
- **Equality** (MCC → category): `LPAD(mcc,4) == mcc_codes.mcc`.
- **Prefix** (NAICS hierarchy): `LEFT(naics, 2)` → sector; longer prefixes → finer levels.

## Volume discipline
Prefer pulling **distinct codes with aggregates** and joining those to the crosswalk, then weighting
by the aggregate — rather than pulling every transaction row. When customer-level cohorts are needed,
pull only the keys required. Still no writes; still minimal PII.

## When to materialize instead
Only if the customer wants the crosswalk as a warehouse table for BI tools — then
`reference/terminology/load_terminology.py` + a `COPY`/load apply. The `.tql` surfaces are written as
in-warehouse joins to `terminology.*`; when those tables aren't present, Ana satisfies the same
logical join via this federated pattern. The governed definition is identical — only the execution
venue differs. (This pattern was proven out in the healthcare sibling starter.)
