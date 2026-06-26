# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public seeds (`reference/terminology/*.csv` — naic_lob, peril, fips_state) are **not** written
to the customer's warehouse. Ana loads the CSV into its Python sandbox and joins it to a read-only
warehouse pull in memory. Nothing is created or loaded in the customer's database.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** policy-admin / claims connectors are typically read-only, and carriers don't want analytics
artifacts written into the book of record. Federation keeps it pristine and the grouping logic
versioned in git.

**When to materialize instead (Path 2):** only if the customer wants a seed as a real table for BI
tools — run the loader's `load.sql` with write access (`reference/terminology/README.md`).

**Note on the default surfaces:** the shipped ratio/frequency surfaces filter on
`line_of_business` **on the fact**, so they run with zero terminology dependency. The seeds add the
*rollups* (major line, peril group) — join them federated when a question needs them. Mirrors the
healthcare starter's seed-free path.
