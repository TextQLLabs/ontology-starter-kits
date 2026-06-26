# Identity resolution — clients, households, and multi-custodian books

**Status:** Adopted · **Applies to:** `household_grain` (schema.tql), every client/AUM count ·
**Pairs with:** `coding-tuple.md`

The reference model has one clean `client_id`. Real wealth firms rarely do — the same investor
appears under different ids across **custodians**, **legacy books** (post-M&A), and **account
types**, and a relationship spans multiple people (joint, trust, family office). **Counting
clients or AUM before resolving identity double-counts**, and every per-client / per-household
number inherits the error.

The pattern (shared with the healthcare + banking starters): a member's true key is a
`(source_system, source_id)` tuple resolved to a **household / relationship** id via a crosswalk
or master — the same shape as a CRM golden record or an EMPI in healthcare.

## What to do on re-point
1. **Find the resolution layer** (`*_crosswalk`, `household`, `relationship`, `master`,
   `golden_record`):
   ```sql
   SELECT table_name FROM information_schema.tables
   WHERE table_schema='<schema>'
     AND (table_name ILIKE '%household%' OR table_name ILIKE '%relationship%'
       OR table_name ILIKE '%master%'   OR table_name ILIKE '%crosswalk%');
   ```
2. **Point `household_grain` at the resolved id** and collapse on it for relationship-level AUM and
   client counts — not on a raw custodian `client_id`.
3. **Verify the facts carry the resolved key.** If accounts at custodian A key on one id space and
   custodian B on another, a naive join gives ~0% overlap — that's the signal to route through the
   crosswalk, not that the join is broken.
4. **State the grain.** "Clients" almost always means *distinct households/relationships*, not
   distinct custodian records. Decide and say which.

## Governance
Resolved ids and source ids are direct identifiers — join keys only, never output
(`governance-mnpi-pii.md` §0). Resolving identity does not de-identify. Suppress household counts
below `min_cell_size`.
