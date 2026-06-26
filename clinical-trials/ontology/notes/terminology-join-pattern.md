# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public seeds (`reference/terminology/*.csv` — trial_phase, ctcae_grade, subject_status) are
**not** written to the customer's warehouse. Ana loads the CSV into its Python sandbox and joins it
to a read-only warehouse pull in memory. Nothing is created or loaded in the EDC/CTMS database.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** EDC/CTMS systems are validated, regulated, read-only environments (21 CFR Part 11) —
analytics must not write to them. Federation keeps the source system untouched and the grading/phase
logic versioned in git.

**MedDRA SOC** mapping is licensed and large — it is sourced from the customer's MedDRA subscription
(`LICENSING.md`), joined the same federated way (or in-warehouse if the customer already loads it).

**Note on the default surfaces:** the shipped surfaces filter on `status` / `severity` / `serious`
**on the fact**, so they run with zero terminology dependency. The seeds add the *rollups* (CTCAE
labels, phase ordinal, status groups) — join them federated when a question needs them. Mirrors the
healthcare starter's seed-free path.
