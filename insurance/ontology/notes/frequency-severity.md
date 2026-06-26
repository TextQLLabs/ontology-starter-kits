# Frequency & severity — the two levers behind loss ratio

**Status:** Adopted · **Surfaces:** `claim_frequency.tql`, `claim_severity.tql`

Loss cost decomposes into two independently-manageable drivers:

- **Frequency** = claims / exposure. How *often* losses happen.
- **Severity** = incurred / claim count. How *big* the average loss is.
- **Pure premium (loss cost) ≈ frequency × severity** — the technical price before expenses/profit.

Watching the loss ratio alone hides which lever moved (more small claims vs. fewer big ones drive
very different responses). Always pair them.

## Exposure — the denominator that matters
Frequency's denominator should be **earned exposure** (car-years, house-years, payroll for WC) —
the true measure of risk-time on the books. The reference model approximates with **policies in
force** (`claim_frequency.tql` uses PIF), which is fine for a quick read but biased when policies
carry different exposure. If the warehouse has an exposure fact, repoint the denominator to it
(`schema.tql`) and state the basis.

## Per-period, per-LOB
Both are computed by `loss_date` window and optional line of business. Severity mixes wildly across
LOB (a workers-comp claim ≠ an auto glass claim) — almost always report by LOB, not blended.
