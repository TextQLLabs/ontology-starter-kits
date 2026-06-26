# Identity resolution — subjects, samples, and re-draws

**Status:** Adopted · **Applies to:** subject vs sample counts · **Pairs with:** `coding-tuple.md`

Genomics has a built-in fan-out: one **subject** has many **samples** (re-draws, tumor + matched
normal, longitudinal timepoints), and a subject may appear under different ids across the LIMS, the
sequencing core, and a biobank. Counting samples when you mean people (or vice versa) is the most
common error.

The shared pattern: resolve the local `(source_system, source_id)` to a canonical subject id (and
keep sample_id distinct from subject_id). The analog of the healthcare EMPI.

## What to do on re-point
1. **Confirm subject vs sample keys are distinct** and how samples map to subjects:
   ```sql
   SELECT COUNT(*) samples, COUNT(DISTINCT subject_id) subjects FROM <schema>.sample;
   ```
   (samples >> subjects ⇒ heavy re-draw/pairing — pick your grain consciously.)
2. **Find any cross-system subject crosswalk** (LIMS id vs biobank id vs MRN-pseudonym).
3. **Tumor/normal + longitudinal** — decide whether a metric is per-sample (lab ops) or per-subject
   (clinical yield), and whether paired samples are one unit.
4. **De-duplicate re-runs** — a failed-then-rerun sample may have two QC rows; count the latest.

## Governance
subject_id is a pseudonym; raw variant sets are themselves identifying (`governance-genomic-pii.md`
§0). Join keys only; suppress counts below `min_cell_size`, especially for rare variants/genes.
