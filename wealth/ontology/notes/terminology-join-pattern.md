# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public classification seeds (`reference/terminology/*.csv` — asset_class, gics_structure,
figi) are **not** written to the customer's warehouse. Ana loads the CSV into its Python sandbox
and joins it to a **read-only** pull of warehouse data in memory. Nothing is created or loaded in
the customer's database.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** custody/book-of-record connectors are typically read-only, and firms don't want analytics
artifacts written into the system of record. Federation keeps the warehouse pristine and the
classification logic versioned in git (diff-able, reviewable).

**When to materialize instead (Path 2):** only if the customer wants a seed as a real table for
BI tools — then run the loader's `load.sql` with write access (`reference/terminology/README.md`).

**Note on the default surfaces:** the shipped allocation surface groups on `security.asset_class`
/ `security.gics_sector` **on the fact**, so it runs with zero terminology dependency. The seeds
add the *rollups* (super-class, sector group, names) — join them federated when a question needs
them. This mirrors the healthcare starter's seed-free value-set path.
