# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public seeds (`reference/terminology/*.csv` — therapeutic_area, atc, nucc_specialty, ndc) are
**not** written to the customer's warehouse. Ana loads the CSV into its Python sandbox and joins it
to a read-only warehouse pull in memory. Nothing is created or loaded in the customer's database.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** commercial-data and licensed-Rx connectors are read-only, and vendors restrict copying
licensed data. Federation keeps the warehouse pristine and the grouping logic versioned in git.

**When to materialize instead (Path 2):** only if the customer wants a seed as a real table for BI
tools — run the loader's `load.sql` with write access (`reference/terminology/README.md`).

**Note on the default surfaces:** the shipped surfaces filter on `is_own` / `therapeutic_area` /
`market_id` **on the fact/product table**, so they run with zero terminology dependency. The seeds
add the *rollups* (ATC anatomy, specialty groups) — join them federated when a question needs them.
Mirrors the healthcare starter's seed-free path.
