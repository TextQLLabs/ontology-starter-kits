# Identity resolution — prescribers, affiliations, and vendor IDs

**Status:** Adopted · **Applies to:** HCP counts, reach, targeting · **Pairs with:** `coding-tuple.md`

One real prescriber appears under several ids — **NPI**, state license, DEA, the manufacturer's
internal `hcp_id`, and each data vendor's prescriber id (IQVIA, Symphony) — and practices at
multiple sites under multiple group affiliations. **Counting prescribers across feeds without
resolving identity double-counts** reach, targeting, and decile coverage.

The shared pattern: a prescriber's true key is a `(source_system, source_id)` tuple resolved to a
master HCP id via a crosswalk — the analog of the healthcare EMPI and the wealth household master.

## What to do on re-point
1. **Find the HCP master / vendor crosswalk** (`hcp_master`, `npi_xwalk`, `*_alignment`):
   ```sql
   SELECT table_name FROM information_schema.tables WHERE table_schema='<schema>'
     AND (table_name ILIKE '%hcp%master%' OR table_name ILIKE '%npi%' OR table_name ILIKE '%xwalk%'
       OR table_name ILIKE '%alignment%');
   ```
2. **Resolve to the master HCP id** before counting prescribers; map vendor Rx prescriber ids to it.
3. **Affiliation is many-to-many** — an HCP belongs to multiple HCOs/groups; counting HCPs by HCO
   double-counts. Decide the primary affiliation or count distinct HCPs.
4. **Territory alignment is as-of a date** and gets restated (`notes/grain.md`) — pin the alignment
   vintage for territory-level reach/targeting.

## Governance
NPI/DEA/name are direct identifiers — join keys only, never output (`governance-hcp-pii.md` §0).
Suppress prescriber counts below `min_cell_size`.
