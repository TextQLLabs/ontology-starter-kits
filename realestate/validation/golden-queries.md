# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated end-to-end (synthetic `property_core` warehouse on Databricks, 2026-06-24).**
> All 9 surfaces ran live with the corrected generator; the **exact** values below are locked from
> that run and the invariants hold. Mapping + deterministic generation in `schema-mapping.md`;
> horizon **2024-12-31**, window **2024-01-01 … 2024-12-31** (expirations window **2025-01-01 …
> 2025-12-31**). The shipped `schema.tql` stays on the generic `core.*` template (it was repointed
> to `wealth_advisory_demo.realestate_demo.*` only for the run, then reverted).
>
> **These values are exact for the deterministic demo estate** (property 500 / unit 50k / lease 60k /
> lease_ledger 500k / property_financial 6k / work_order 80k) and exist to catch drift — **re-pin
> against your warehouse**; they assert nothing about a customer's portfolio.

| # | Surface | Call (params) | Expected (synthetic `property_core` warehouse) | Status |
|---|---|---|---|---|
| 1 | `occupancy_rate` | defaults (all units, excl. `down`) | 46,489 / 49,019 = **0.9484** | ✅ verified |
| 2 | `rent_roll` | horizon 2024-12-31 | 44,950 active leases · monthly **$112,216,666** (annualized **$1,346,599,992**) | ✅ verified |
| 3 | `collections_rate` | window 2024 | $958,050,383 / $999,843,702 = **0.9582** | ✅ verified |
| 4 | `delinquency_rate` | window 2024, as-of 2024-12-31 | past-due $41,793,319 / billed $999,843,702 = **0.0418** | ✅ verified |
| 5 | `noi` | window 2024 | income $951,415,660 − opex $425,975,247 = NOI **$525,440,412**; margin **0.5523** | ✅ verified |
| 6 | `operating_expense_ratio` | window 2024 | $425,975,247 / $951,415,660 = **0.4477** | ✅ verified |
| 7 | `lease_expirations` | window 2025 (`status='active'`) | **38,753** leases · monthly $96,853,159 · annual $1,162,237,908 | ✅ verified |
| 8 | `renewal_rate` | `basis="lease"`, window 2024 | 7,575 / 15,068 = **0.5027** | ✅ verified |
| 9 | `work_order_resolution` | window 2024 | **80,000** WOs (11,988 open) · avg resolution **15.47 days** · cost $35,973,204 | ✅ verified |

## What each surface measures (and the governed definition it relies on)

1. **`occupancy_rate` — physical occupancy.** Occupied units / rentable units, excluding `down`
   (offline) units from the denominator (`u.status <> 'down'`). The headline operations metric.
   Relies on the rentable-vs-down denominator rule in `notes/occupancy-rent.md` (`relations/unit.tql`
   `is_rentable`). Pinned **0.9484** (46,489 / 49,019).
2. **`rent_roll` — in-place rent roll.** Sum of contractual `monthly_rent` for leases in force at
   the reporting date (term covers `${analysis_end_date}` and `status='active'`), plus annualized
   (× 12). The recurring-revenue base. Caveat: contractual in-place rent, **not** billed or collected
   cash (those are the ledger surfaces) and **not** market/asking rent (`unit.market_rent`). Relies
   on the in-force definition in `notes/occupancy-rent.md`. Pinned **$112,216,666** monthly across
   44,950 active leases.
3. **`collections_rate` — cash efficiency.** `SUM(amount_paid) / SUM(amount_billed)` over the
   window, on the lease ledger. Caveat: window-scoped on `period_month`; a window that ends before
   late payments arrive understates it. Relies on the billed/collected definitions in
   `notes/collections.md`. Pinned **0.9582** ($958,050,383 / $999,843,702).
4. **`delinquency_rate` — arrears / credit risk.** Past-due outstanding (`amount_billed − amount_paid`
   where `due_date < ${analysis_end_date}`) / billed. The arrears signal. Caveat: as-of the pinned
   reporting date, not the wall clock — moving `analysis_end_date` moves the number. Relies on
   `notes/collections.md`. Pinned **0.0418** ($41,793,319 past-due).
5. **`noi` — net operating income & margin.** `(rental_income + other_income) − operating_expense`
   over the window, plus NOI margin = NOI / total income. **Excludes** debt service, capex,
   depreciation, and income tax (below-the-line). Relies on `notes/noi-definition.md`
   (`relations/property_financial.tql` `noi`). Pinned NOI **$525,440,412**, margin **0.5523**.
6. **`operating_expense_ratio` — cost efficiency.** `operating_expense / (rental_income +
   other_income)` over the window. The complement to NOI margin (opex_ratio + noi_margin ≈ 1).
   Relies on the same below-the-line opex definition in `notes/noi-definition.md`. Pinned **0.4477**.
7. **`lease_expirations` — rollover exposure.** Count and rent of `active` leases whose `end_date`
   falls in the window — the re-leasing / rollover risk window. Caveat: defaults to the **2025**
   window (forward-looking); optional `property_type` filter joins `${property}`. Relies on
   `notes/leasing.md`. Pinned **38,753** expiring leases ($96,853,159/mo).
8. **`renewal_rate` — retention.** Of leases coming up for renewal in the window
   (`renewal_status IN ('renewed','non_renewed','month_to_month')`), the share that `renewed`.
   `basis="rent"` weights by `monthly_rent` (dollar retention). Caveat: depends on a renewal-outcome
   column; if renewal is modeled as a successor lease instead, adapt (`notes/leasing.md`). Pinned
   `basis="lease"` **0.5027** (7,575 / 15,068).
9. **`work_order_resolution` — maintenance / resident experience.** Open work orders, average
   resolution time on closed orders (`DATEDIFF(closed_date, opened_date)`), and total cost over the
   window. Relies on `notes/operations.md`. Pinned **80,000** work orders (**11,988** open), avg
   resolution **15.47 days**, total cost **$35,973,204**.

## Invariants asserted
- `operating_expense_ratio + noi_margin = 1` → 0.4477 + 0.5523 = **1.0000** ✅ (same
  `property_financial` window; complements by construction).
- `occupancy_rate ∈ [0, 1]` → 0.9484 ✅; `collections_rate ∈ [0, 1]` → 0.9582 ✅; `renewal_rate ∈
  [0, 1]` → 0.5027 ✅; `delinquency_rate ∈ [0, 1]` → 0.0418 ✅.
- `collections_rate ≈ 1 − (window-scoped delinquency)` — collected share and uncollected share are
  consistent on the same ledger window (0.9582 paid; the residual + aging shows up as delinquency
  0.0418) ✅.
- `rent_roll` (in-force contractual rent, $112.2M/mo) ≥ `lease_expirations` rent ($96.9M/mo) for the
  window — the expiring slice is a subset of the in-force book ✅.
- Down/offline units are excluded from the occupancy **denominator** but counted as physical stock —
  occupancy is *physical*, not economic ✅ (`notes/occupancy-rent.md`).

## Issue found & fixed
The synthetic-ledger **generator** originally emitted the billed-amount column as `billed`, while the
ontology contract (and `relations/ledger.tql` / `schema.tql`) specifies **`amount_billed`**.
`collections_rate` and `delinquency_rate` both reference `${ledger}.amount_billed`, so the live run
failed the column check until the generator was corrected to `amount_billed`. **The ontology was
correct; the synthetic data was wrong** — exactly the class of bug `validate_tql.py --check-sql` is
meant to surface. The 2026-06-24 re-validation ran against the corrected generator (see
`schema-mapping.md`); no ontology change.

> A real property-management warehouse (Yardi/MRI/RealPage/Entrata) with recoverable-charge
> reconciliation, market-rent/loss-to-lease, and capital vs operating expense splits remains the
> target for the recoverables and economic-occupancy extensions. This synthetic run validates the
> governed surfaces end-to-end.
