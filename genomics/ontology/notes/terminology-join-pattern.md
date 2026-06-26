# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public seeds (`reference/terminology/*.csv` — clinical_significance, variant_type, assay_type)
are **not** written to the customer's warehouse. Ana loads the CSV into its Python sandbox and joins
it to a read-only warehouse pull in memory. Nothing is created or loaded in the LIMS/variant store.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** clinical-lab pipelines (CLIA/CAP) are validated, controlled environments; analytics must
not write to them, and genomic data must not be needlessly copied. Federation keeps the source
untouched and the classification logic versioned in git.

**Large public references** (full ClinVar, HGNC, GENCODE) are fetched per release and pinned to a
genome build (`LICENSING.md`) — joined the same federated way (or in-warehouse if the customer
already materializes them).

**Note on the default surfaces:** the shipped surfaces filter on `clinical_significance` / `filter`
/ `qc_status` **on the fact**, so they run with zero terminology dependency. The seeds add the
*rollups* (significance ordinal, variant group, assay category) — join them federated when needed.
Mirrors the healthcare starter's seed-free path.
