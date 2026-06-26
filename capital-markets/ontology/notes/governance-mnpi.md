# Governance & MNPI — fail-closed rules for capital-markets / sell-side trading data

**Status:** Adopted (TEMPLATE — tune §0 and the thresholds to YOUR compliance regime) ·
**Owner:** Compliance / Surveillance + Market Risk + Data Governance · **Enforced via:**
`config/org_context.md`

These are **non-negotiable defaults**. A deployment branch can tighten them, never loosen them
without a reviewed, attributable decision. The starter ships conservative settings because a markets
book of record carries **material non-public information (MNPI)**, is subject to **information
barriers (Chinese walls)** between desks and between public/private sides, and is **trade-surveillance
and position/VaR-limit governed**. Your compliance, surveillance, and market-risk teams set the final
values. This mirrors the sibling starters' §0 identifier inventory — the discipline is identical, the
sensitivities differ (MNPI/barriers/surveillance instead of PHI/fair-housing).

## 0. Sensitive-attribute inventory (fill in per warehouse)

Inventory every sensitive attribute in the connected schema on day one (dry-run step), then classify
each into exactly one role:

| Attribute (typical columns) | Role | Rule |
|---|---|---|
| `counterparty_id`, counterparty name, LEI | **JOIN KEY ONLY** | May appear in `ON`/`WHERE`/`GROUP BY` internals; **never in an output column, chart, label, or log**. Report counts/shares, not names (`notes/counterparty-exposure.md`). |
| `instrument_id`, issuer, ticker | join key; instrument-level output only in authorized contexts | A single name + a position size can be MNPI (the firm's book in a name). Instrument-level position/exposure cuts are persona-gated and small-cell suppressed. |
| `book_id`, `trade_id`, trader/desk identifiers | operational keys; trader identity is HR/surveillance-sensitive | A single small book or a single trader can re-identify activity; suppress small cells. Trader-level cuts are persona-gated peer/surveillance material. |
| client / order-originator identifiers | **NEVER OUTPUT** (where present) | Client identity, client order flow, and pre-trade intent are highly sensitive (front-running / information-leakage risk) — exclude from outputs. |
| position size, P&L, VaR by name/book | **MNPI — gate by barrier** | The firm's positioning, P&L, and risk in a name are price-sensitive and barrier-controlled; default to aggregate, gate detail to entitled roles (§2, §3). |

**Using an identifier as a join key is not the same as outputting it.** Every governed surface joins
on `instrument_id`/`book_id`/`counterparty_id` and outputs none of them — they return counts, sums,
rates, and shares only.

## 1. Small-cell suppression (the one that bites most)

Never report a cell whose underlying trade/position/counterparty count is **< `min_cell_size`**.
Show `<{n}` or suppress the row.

> **`min_cell_size` = 5** (starter default). Configure in `config/org_context.md`; tighten freely,
> loosening needs Compliance sign-off.

Applies to **every** count/sum/share output, including breakdowns — a single-counterparty notional, a
single-instrument concentration at one small book, or a one-trade venue cell can re-identify a
counterparty relationship or reveal the firm's hand. Suppress complementary cells too if a total plus
one subgroup lets you back out a suppressed cell (a `top_counterparty_share` of 100% names the only
counterparty).

## 2. MNPI & information barriers (Chinese walls) — the markets-specific one

The firm's **positions, P&L, risk, and order flow are price-sensitive (MNPI)** and segregated by
**information barriers**: public side vs. private side (e.g. M&A/advisory), and desk-to-desk barriers
where one desk holds MNPI about a name another desk trades. When a surface returns position, P&L,
exposure, or counterparty detail:
- **default to aggregate**; name-level / book-level / counterparty-level detail requires an explicit,
  authorized entitlement recorded in the thread, and must respect the requester's **barrier side**;
- **never move information across a barrier** — do not surface a private-side name's data to a
  public-side trading persona, or one desk's book to a walled-off desk;
- **no client/counterparty-identifying leakage in outputs** — a counterparty or client identity, an
  order originator, or a single-name holding that exposes the firm's or a client's position must not
  appear in an output, chart, or log (§0);
- flag that the data is MNPI/barrier-controlled when detail is requested without a recorded
  entitlement.

## 3. Persona / entitlement gating

Position-level, P&L-level, VaR-level, instrument-level, counterparty-level, and trader-level detail
are **entitlement-gated** to roles whose mandate and barrier side permit them (`ana.md`). Default
personas see **aggregates within their own scope** (their desk/business, their books). A market-risk
or surveillance persona may see cross-desk risk/surveillance views that a single trading desk may
not — and a trading desk must not see another walled-off desk's book. Never combine a trader/client
identity with position or P&L detail in the same output for an unentitled persona.

## 4. Trade surveillance

Surveillance use (spoofing/layering, front-running, wash trades, mark-the-close, limit/threshold
monitoring) is a **distinct, gated** purpose. Surveillance views may legitimately need finer,
trader-level or order-level granularity than ordinary analytics — that access is its own entitlement,
logged and auditable, and surveillance output (alerts, flagged activity) must not leak to trading
personas. Don't blend surveillance-grade detail into general analytics.

## 5. Position-limit & VaR-limit governance

VaR limits (`risk.var_limit`), position limits, and DV01/sensitivity limits are governance objects:
- a `var_utilization > 1.0` (or a position/sensitivity over its limit) is a **breach** — an
  escalation/attestation event, not just a number; surface it as such (`notes/var-utilization.md`);
- limit data and breach status are sensitive — gate to risk/management personas;
- the limit framework (1-day vs. 10-day VaR, standalone vs. diversified, which limits bind) must be
  stated so a number is never compared against the wrong limit basis.

## 6. Operating constraints

- **No MNPI on consumer cloud / personal storage.** Use the firm's enterprise, barrier-aware,
  audit-logged storage only.
- **Data residency / regulatory perimeter** — keep data in the contracted region and within the
  entitled barrier perimeter; don't move book/position/order data across barriers or borders.
- **Audit** — every governed change is proposed → reviewed → approved → audited (like code); access to
  MNPI-grade detail is logged and attributable.

## 7. Context files are definitions and policy — never raw book/order data

Context, notes, and personal files hold **definitions, policy, and preferences**, never live
positions, client orders, or MNPI. Personal files hold preferences, not the book.
