# Deep Dive — everything in this ontology, and how it works

A technical tour for someone who wants to *really* understand what's been built: the architecture,
every layer and file, the classification engine, the `.tql` language, how queries execute, the
governance model, and a full glossary of the acronyms. If `GETTING_STARTED.md` is "how do I use it,"
this is "what is it, exactly, and why."

---

## 1. The core idea

An **ontology** here is a version-controlled description of *how a financial-services organization
thinks about its data*, expressed as plain files (Markdown + `.tql`) in a git repo. Three jobs:

1. **Name the business objects** — Customer, Account, Transaction, Loan, Card, Payment — and how
   they relate (the *entity spine*).
2. **Define the metrics** — what "30-day delinquency rate" or "net interest margin" precisely means,
   as one governed definition, so the same question always returns the same number.
3. **Encode the rules** — how a transaction's merchant category (MCC) or a customer's industry
   (NAICS) is classified; how PII/PCI is masked; what fair-lending forbids.

**How Ana uses it.** When the repo is connected, Ana reads it as ground truth. "What's our
delinquency rate?" becomes the governed surface (`delinquency_rate.tql`) rendered to warehouse SQL,
run read-only, with the SQL shown — not a guess. Deterministic generation from reviewed definitions,
not probabilistic text-to-SQL.

**Why "just files."** Everything is diff-able, reviewable, portable. Changes go through PRs:
propose → diff → review → approve → audit. No proprietary store, no lock-in.

---

## 2. Repository map

```
README.md / GETTING_STARTED.md / DEEP_DIVE.md / STANDARDS.md / LICENSING.md / NAVIGATION.md
config/org_context.md          Ana's system instructions: dialect, PII rules, classification rules
ontology/
  schema.tql                   central table backings (the one place table names live)
  relations/                   one module per entity: source + key columns + notes
    customer.tql account.tql transaction.tql loan.tql card.tql
  dimensions/                  grouping attributes, each with its join
    merchant.tql               ⭐ MCC classification
    industry.tql               ⭐ NAICS classification
    product.tql time.tql
  filters/
    compare.tql                eq/gte/in/between/like, date_range
    transaction.tql            ⭐ seed-free spend value sets + MCC/fraud predicates
  queries/                     governed metric surfaces (the metrics)
    deposit_balance, net_interest_margin, delinquency_rate, charge_off_rate,
    customer_attrition, products_per_customer, transaction_volume, fraud_rate
  notes/                       decision records + governance + classification rationale
    classification, balance/nim/delinquency/churn-definition, code-systems-overview,
    governance-pii, terminology-join-pattern
reference/terminology/         MCC + NAICS crosswalks (committed, public) + loader
databases/core_banking/        per-table schema docs (assumed model)
validation/                    golden-queries + dry-run playbook
```

---

## 3. The six layers

**Layer 1 — Entity spine.** Source-agnostic backbone; join keys `customer_id` / `account_id`.
Customer, Account, Product, Transaction, Loan, Card, Payment, Merchant, Counterparty. Default grain
is a generic core-banking model (see §4) — repoint backings in `schema.tql` to the customer's tables.

**Layer 2 — Metrics.** Each `.tql` in `queries/` is one metric with a pinned definition (§5).

**Layer 3 — Classification.** Turning raw codes into analyzable groups: MCC → spend category, NAICS →
industry, days-past-due → delinquency bucket, → CECL stage (§6).

**Layer 4 — Governance & PII.** Fail-closed defaults in `config/org_context.md` +
`notes/governance-pii.md`: PCI PAN-masking, GLBA need-to-know, ECOA fair-lending, BSA/AML, MNPI walls.

**Layer 5 — Decision records.** Every definitional choice written down in `notes/` (dollar- vs
account-weighted delinquency, ADB vs point-in-time balance, closed vs inactive churn, NIM earning
assets) — what makes it auditable, not a black box.

**Layer 6 — Validation.** `validation/golden-queries.md` pins known-correct values + invariants;
`dry-run-prompt.md` is the per-customer schema-validation playbook.

---

## 4. The entity spine in detail

| Entity | Backing | Grain | Key columns |
|---|---|---|---|
| Customer | `customer` | 1 / customer | customer_id, customer_type, open/close_date, status, region, naics |
| Account | `account` | 1 / account | account_id, customer_id, product_id, current_balance, average_balance, currency, status |
| Product | `product` | 1 / product | product_id, product_type (deposit/loan/card) |
| Transaction | `transaction` | 1 / posting | account_id, txn_date, amount, direction, mcc, merchant_id, channel, status, fraud_flag |
| Loan | `loan` | 1 / loan | account_id, current_balance, interest_rate, days_past_due, status, charge_off_amount/date, risk_rating |
| Card | `card` | 1 / card | account_id, card_type, **pan_last4** (never full PAN), status |

`schema.tql` is the single place table names live — repoint a backing and everything downstream follows.

---

## 5. The metrics library

Each surface is a `params{} → let → sql''` definition. Golden values are **TBD** (v1 — not yet run
against a live connector; see §11). Each metric exposes its key definitional choice as a param so
the alternate can't be silently swapped.

| Surface | Computes | Key decision (param) |
|---|---|---|
| `deposit_balance` | total / avg deposit balance | basis: **average_daily (ADB)** vs point_in_time |
| `net_interest_margin` | (interest income − expense) / avg earning assets, annualized | earning assets = loans (+investments when present) |
| `delinquency_rate` | delinquent / total | basis: **dollar** vs account; threshold: **30** / 60 / 90 DPD |
| `charge_off_rate` | net charge-offs / avg loans, annualized | net-of-recoveries assumption |
| `customer_attrition` | churned / base | basis: **closed** (hard) vs inactive (behavioral) |
| `products_per_customer` | cross-sell depth | distinct product families per customer |
| `transaction_volume` | count + $ volume of posted txns | optional MCC spend category |
| `fraud_rate` | fraud $ (or count) / total | basis: dollar vs count (→ bps) |

A Redshift gotcha baked in throughout: **no `FILTER (WHERE …)`** on aggregates — use
`SUM(CASE WHEN … THEN 1 ELSE 0 END)`.

---

## 6. The classification engine (the centerpiece)

Raw codes are unusable: a 4-digit MCC or a 6-digit NAICS means nothing on its own. This layer encodes
the **hierarchy + groupings** so Ana resolves "restaurant spend" or "finance-sector exposure"
deterministically.

### MCC — merchant categories (ISO 18245)
4-digit code on every card transaction (5812 restaurants, 5411 groceries, 5541 fuel). Rolled up to a
**category** via `reference/terminology/mcc_codes.csv` (981 codes, public). Seed-free spend value sets
(inline MCC ranges) live in `filters/transaction.tql` for demo use without the crosswalk.

### NAICS — industry (US Census, public domain)
Hierarchical: 2-digit sector → 6-digit national industry (52 Finance & Insurance → 522110 Commercial
Banking). `reference/terminology/naics_codes.csv` (2,122 codes, full 2–6 digit). The 2-digit sector is
a pure string op (`LEFT(naics,2)`).

### Risk groupings (computed logic, not licensed data)
- **Delinquency buckets** — current / 1–29 / 30–59 / 60–89 / 90–119 / 120+ DPD (`relations/loan.tql`).
- **CECL / IFRS-9 stages** — Stage 1 (performing) / 2 (significant increase in credit risk) /
  3 (credit-impaired), from delinquency + rating.

### The federated join — ZERO warehouse writes
The crosswalks live in the repo, not the warehouse. When a surface needs a grouper, **Ana loads the
CSV into its Python sandbox and joins it to a read-only pull of the warehouse data in memory** — no
`CREATE`, no load, no schema change. (Proven out in the healthcare sibling starter, which classified
212K rows this way with zero writes.) An in-warehouse materialization is optional, for BI tools. See
`notes/terminology-join-pattern.md`.

### Licensed systems — modeled, not bundled
GICS, CUSIP/SEDOL, and rating-agency scales are license-gated: the columns/joins exist, but you join
to the customer's licensed copy. See `LICENSING.md`.

---

## 7. The `.tql` language

A typed template that renders to native warehouse SQL. Four constructs:
- **`params { }`** — typed inputs with defaults and closed enums (`basis: Set<"dollar"|"account"> = ["dollar"]`).
- **`let`** — named bindings, including conditionals.
- **`matchSet x { "k" -> sql"…" }`** — pattern-matches a param to a SQL fragment (how a metric
  switches definitions, e.g. dollar vs account delinquency).
- **`sql'' … ''`** — the rendered SQL body, with `${…}` interpolation.

Authored **Redshift-first** (`DATEDIFF`, `NULLIF`, `x::DECIMAL`, `LEAST`), BigQuery equivalents noted
inline.

---

## 8. Governance & PII

Fail-closed defaults (`config/org_context.md` + `notes/governance-pii.md`):
- **PCI-DSS** — never emit a full card PAN (last 4 only); card analytics join via `account_id`.
- **PII masking** — no full account numbers, SSN/TIN in outputs/charts/logs.
- **GLBA** — need-to-know; aggregate by default; NPI gated by role.
- **ECOA / Reg B fair lending** — never use protected-class attributes in credit-decision logic;
  decline such requests.
- **BSA/AML** — SAR/suspicious-activity detail restricted to authorized roles.
- **MNPI** — respect information walls.
- **SOX / data residency** — financially-material metric changes are reviewed + audited (PR flow);
  data stays in the contracted region.
- **Read-only setup** — standing up the ontology needs no warehouse writes (classification federates
  in Python) — a security property and a deployment convenience.

---

## 9. How a question flows, end to end
1. **Question in** → Ana reads `NAVIGATION.md`, maps intent to a surface.
2. **Render** → the `.tql` compiles to warehouse SQL with chosen params.
3. **Classify** → if a grouper is needed, Ana joins the repo CSV in Python against a read-only pull.
4. **Execute** → read-only SQL.
5. **Govern** → PII masking + need-to-know applied to the result.
6. **Answer** → result + the SQL used + which governed definition, so it's traceable.

To change something, you tell Ana in plain English; it makes a targeted edit and opens a PR.

---

## 10. Standards alignment (see `STANDARDS.md`)
- **FIBO** (EDM Council) — reference ontology for instruments/parties/contracts.
- **BIAN** — banking service-domain architecture.
- **ISO 20022** — payments/securities messaging (the Payment/Transaction grain).
- **ACORD** (insurance), **FIX/FpML** (capital markets) — for those branches.

---

## 11. Validation status
**Validated (synthetic core-banking warehouse via fde-workbench MCP, 2026-06-12).** The full loop
ran agent-only — zero human relay: `list_sources` → `introspect_schema` (full schema + 9 critical
fields profiled in distinct-values mode) → backings repointed in `ontology/schema.tql` and the
relation/dimension/filter/query files → all 8 governed metrics executed in one `run_eval_set` call
(8/8) → values pinned in `validation/golden-queries.md` → invariants asserted (all pass) → set
re-executed and `diff_vs_target`-checked against the pins (8/8 MATCH, tolerance 0.0001, all deltas
0.0).

⚠️ **Caveat:** the pinned golden values are **demo-warehouse values** (synthetic data; no customer
data) — they validate the *loop and the definitions*, not any customer's numbers. **Per-customer
revalidation still uses `validation/dry-run-prompt.md`.**

**Not validated (and why):**
- **NIM on a true accrual basis** — the warehouse has no `loan_interest`/`deposit_interest` accrual
  tables; the pinned NIM uses `account.interest_accrued_ytd` (YTD, not annualized, snapshot
  earning-asset denominator) per the fallback in `notes/nim-definition.md`.
- **`customer_attrition` `basis="inactive"`** — no `last_activity_date` column to back it.
- **Region/country params and `dimensions/industry.tql` (NAICS)** — no region or `naics` column on
  any warehouse entity (geography is a US `state` on customer/merchant).
- **`core.payment`, `core.counterparty`, `core.branch`** — tables absent from the warehouse.
- **`terminology.*` crosswalk joins in-warehouse** — not loaded; the seed-free MCC range fallbacks
  were used (the crosswalks remain available via the Ana-sandbox join pattern).
Everything above is a data-availability gap, not an agent-loop gap — no step required manual relay.

---

## 12. Acronym & term glossary

**Classification & identifiers**
- **MCC** — Merchant Category Code (ISO 18245); 4-digit merchant line-of-business on card transactions.
- **NAICS** — North American Industry Classification System; hierarchical industry codes (US Census).
- **ISO 4217 / ISO 3166** — currency / country code standards.
- **LEI** — Legal Entity Identifier (GLEIF); open global entity id. **BIC/SWIFT** — bank identifier.
- **GICS** — Global Industry Classification Standard (MSCI/S&P); licensed. **CUSIP / ISIN / SEDOL** —
  security identifiers (CUSIP/SEDOL licensed; ISIN/FIGI more open).

**Metrics & credit**
- **PMPM-equivalent here is per-account/per-customer** — FinServ normalizes per customer/account, not member-month.
- **ADB** — Average Daily Balance; the standard deposit-balance basis.
- **NIM** — Net Interest Margin; (interest income − interest expense) / average earning assets.
- **DPD** — Days Past Due; drives delinquency buckets.
- **Delinquency / NPL** — past-due loans / non-performing loans.
- **Charge-off** — a loan written off as a loss (net of recoveries).
- **CECL / IFRS 9** — Current Expected Credit Loss (US) / the IFRS impairment standard; **stages 1/2/3**.
- **ECL / PD / LGD / EAD** — Expected Credit Loss and its components (Probability of Default, Loss
  Given Default, Exposure at Default).
- **Basel** — international bank-capital framework (asset classes, risk weights).
- **Interchange** — the fee paid to the card issuer on a card transaction.
- **Cross-sell / products-per-customer** — relationship depth. **Attrition / churn** — customer loss.
- **CLV / LTV** — Customer Lifetime Value. **ROA / ROE** — Return on Assets / Equity.

**Privacy & regulatory**
- **PII** — Personally Identifiable Information. **PAN** — Primary Account Number (the full card number).
- **PCI-DSS** — Payment Card Industry Data Security Standard (cardholder-data handling).
- **GLBA** — Gramm-Leach-Bliley Act (financial-privacy; "nonpublic personal information").
- **ECOA / Reg B** — Equal Credit Opportunity Act; bars protected-class use in credit decisions.
- **BSA / AML / KYC / SAR** — Bank Secrecy Act / Anti-Money-Laundering / Know Your Customer /
  Suspicious Activity Report.
- **MNPI** — Material Non-Public Information (information walls). **SOX** — Sarbanes-Oxley.

**Data models & platform**
- **FIBO / BIAN / ISO 20022 / ACORD / FIX / FpML** — financial-services data & messaging standards.
- **Ana** — TextQL's analyst agent; reads this ontology, renders SQL, executes, answers.
- **`.tql`** — TextQL's typed, SQL-rendering query-surface language.
- **Federated join** — joining a repo CSV to warehouse data in Ana's Python sandbox (zero writes).

---

## 13. Extending it
- **New metric** → copy a `queries/*.tql` template; add a `notes/*.md` decision record; PR it.
- **New spend/industry grouping** → extend `filters/transaction.tql` (seed-free) or the crosswalks.
- **New data source** → add backings in `schema.tql`, a relation module, and `databases/*` docs.
- **Other vertical** (insurance / capital markets / wealth) → branch the six-layer pattern (`STANDARDS.md`).
- **Tighten governance** → edit `notes/governance-pii.md`; never loosen the defaults without a
  reviewed decision.
