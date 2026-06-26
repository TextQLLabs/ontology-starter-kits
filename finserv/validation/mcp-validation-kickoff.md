# Finserv Starter Validation — MCP-Only Kickoff Prompt

**Setup (once, in the "ontology" terminal):**
```bash
claude mcp add fde-workbench -- ~/TextQL/fde-jacob/projects/fde-workbench-mcp/run_proxy.sh
```
Then start a session in `~/TextQL/ontology-finserv-starter` and paste the prompt below.

---

```
Validate this finserv ontology starter end-to-end using ONLY the fde-workbench MCP server
(it fronts a core-banking warehouse on AWS Bedrock AgentCore Runtime). Ground rules: every
data fact must come from an MCP tool call — no manual steps in the Ana app, no guessed
values, no fabricated numbers. The point of this exercise is to prove the full validation
loop runs agent-only, so if something blocks you, record it precisely in
validation/blockers.md rather than working around it by hand.

Work the checklist from validation/golden-queries.md:

1. DISCOVER — list_sources, then introspect_schema. Map every table in the warehouse's
   core.* schema against our assumed model in databases/core_banking/tables/*.md. Produce
   a mapping table: assumed table/column → actual table/column → status (exact / renamed /
   missing). Profile the critical fields with introspect_schema's distinct-values mode:
   loan.days_past_due, loan.charged_off_flag, transaction.mcc, transaction.fraud_flag,
   account.average_balance, account.interest_accrued_ytd, product.product_type,
   customer.segment, customer.churned_date.

2. REPOINT — update ontology/schema.tql (and any relation/dimension files that reference
   table backings) to the actual table and column names. Record each change as you make it.

3. GOLDEN QUERIES — for each of the 8 metrics (deposit_balance, net_interest_margin,
   delinquency_rate, charge_off_rate, customer_attrition, products_per_customer,
   transaction_volume, fraud_rate): write the SQL from the metric's .tql definition, then
   execute ALL of them in one run_eval_set call (ids = metric names). For each metric use
   the definition in ontology/queries/, the decision records in ontology/notes/, and these
   conventions: deposits = product_type IN (checking, savings, time_deposit) on open
   accounts; delinquency = days_past_due >= 30 on non-charged-off loans; attrition =
   churned customers / customers active at period start (trailing 12 months);
   NIM = interest_accrued_ytd-based (note the accrual basis caveat); fraud_rate =
   fraud-flagged share of transactions (count basis; note value basis as a variant).

4. PIN — write the returned values into validation/golden-queries.md as the pinned golden
   values, each with: the exact SQL, the value, the run date, and any caveat (e.g. NIM
   accrual basis, attrition window). Then assert the invariants: all rates in [0,1];
   delinquency_rate >= charge_off_rate; products_per_customer >= 1; deposit_balance > 0;
   transaction_volume matches a direct COUNT. Verify re-runnability: re-execute the set and
   diff_vs_target the second run against the pinned values (tolerance 0.0001) — it must
   pass 8/8.

5. FLIP STATUS — update README.md and DEEP_DIVE.md §11: v1 → "validated (synthetic
   core-banking warehouse via fde-workbench MCP, <date>)". Keep the explicit caveat that
   golden values are demo-warehouse values; per-customer revalidation still uses
   validation/dry-run-prompt.md. List anything that could NOT be validated agent-only and
   why.

Finish with a summary: mapping-table stats, the 8 pinned values, invariant results, the
diff_vs_target regression result, and a list of every MCP tool call you made (the audit
trail is part of the deliverable — it's our evidence that the loop needs zero human relay).
```
