# Identity resolution — subjects across systems and studies

**Status:** Adopted · **Applies to:** subject counts, cross-study analytics · **Pairs with:** `coding-tuple.md`

A subject is identified differently across systems: the **site's** local subject number, the
**EDC** subject id, the CDISC **USUBJID** (study + site + subject), and the IRT/randomization id.
Counting subjects across feeds without resolving to one key double-counts; and the **same person**
can enroll in multiple studies (or re-screen) under different ids.

The shared pattern: resolve the local `(source_system, source_id)` to the canonical **USUBJID** (or
the sponsor's subject master). The analog of the healthcare EMPI / wealth household master.

## What to do on re-point
1. **Confirm the canonical subject key** — usually USUBJID (`STUDYID-SITEID-SUBJID`). Map EDC/IRT/
   lab subject ids to it.
   ```sql
   SELECT table_name FROM information_schema.tables WHERE table_schema='<schema>'
     AND (table_name ILIKE '%subject%map%' OR table_name ILIKE '%usubjid%' OR table_name ILIKE '%enrol%');
   ```
2. **Count distinct subjects on the canonical key**, not raw EDC ids.
3. **Re-screening / re-enrollment** — one person may appear as two subject ids; decide whether
   metrics count subject-records or distinct persons (usually subject-records per protocol).
4. **Cross-study** (pooled safety, a subject in several trials) needs a person-level master beyond
   USUBJID — flag if the question requires it.

## Governance
Subject ids are study pseudonyms; initials/DOB/MRN are PII — join keys only, never output
(`governance-blinding-pii.md` §0). Suppress subject counts below `min_cell_size`.
