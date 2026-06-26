# Identity resolution — insureds, policies, and multi-policy households

**Status:** Adopted · **Applies to:** insured/household counts, retention · **Pairs with:** `coding-tuple.md`

One real customer often holds several policies (auto + home + umbrella), appears across legacy
admin systems (post-M&A / book rolls), and may be both a named insured and an additional insured.
**Counting insureds by `policy.policyholder_id` overcounts** people who hold multiple policies, and
every per-insured metric (cross-sell, lifetime value, retention-by-household) inherits the error.

Same pattern as the sibling starters: a true party key is a `(source_system, source_id)` tuple
resolved to a **party/household** id via a crosswalk or MDM master — the analog of the healthcare
EMPI and the wealth household master.

## What to do on re-point
1. **Find the party-resolution layer** (`*_master`, `*_crosswalk`, `party`, `household`,
   `customer_360`):
   ```sql
   SELECT table_name FROM information_schema.tables WHERE table_schema='<schema>'
     AND (table_name ILIKE '%party%' OR table_name ILIKE '%household%'
       OR table_name ILIKE '%master%' OR table_name ILIKE '%crosswalk%' OR table_name ILIKE '%360%');
   ```
2. **Count insureds on the resolved party id**, not raw `policyholder_id`.
3. **Verify the policy fact carries the resolved key** (overlap check) — a legacy book keyed on its
   own id won't join to the party master without the crosswalk.
4. **Renewal linkage for retention** — if renewal is modeled as a *successor policy* (new policy_id
   pointing back to the prior) rather than a `renewal_status` flag, `retention_rate.tql` must follow
   that link instead. Confirm which on discovery.

## Governance
Party/policy/claim ids are direct identifiers — join keys only, never output (`governance-pii.md`
§0). Suppress household/insured counts below `min_cell_size`.
