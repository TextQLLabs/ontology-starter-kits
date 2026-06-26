# Identity resolution — the trade → instrument/book/counterparty and position → book/instrument chains

**Status:** Adopted · **Applies to:** every join across the model · **Pairs with:** `notes/grain.md`

The model is two star schemas sharing dimensions: the **trade** spine (activity) and the
**position/pnl/risk** spines (state), joined to the `instrument`, `book`, and `counterparty`
reference tables by three keys. Most fan-out bugs (`notes/grain.md`) are really *which key joins to
which, and is it 1:1 or 1:N*. Verify the keys and cardinalities on re-point before trusting any
cross-grain number.

## The join keys and the chains
| Key | Lives on (PK) | Referenced as FK by | Cardinality |
|---|---|---|---|
| `instrument_id` | `instrument` | `trade`, `position` | 1 instrument : N trades ; 1 instrument : N position-snapshots (1 per book × date) |
| `book_id` | `book` | `trade`, `position`, `pnl`, `risk` | 1 book : N trades / positions / pnl-days / risk-days |
| `counterparty_id` | `counterparty` | `trade` | 1 counterparty : N trades |
| `trade_id` | `trade` | — (leaf fact) | the execution grain; PK only |
| (book_id, pnl_date) | `pnl` | — | composite snapshot/series grain |
| (book_id, risk_date) | `risk` | — | composite snapshot/series grain |
| (book_id, instrument_id, as_of_date) | `position` | — | composite SNAPSHOT grain |

**The chains:**
- `trade → instrument`: `trade.instrument_id = instrument.instrument_id` (every execution references
  one instrument; an instrument has many trades — asset-class/sector cuts join here).
- `trade → book`: `trade.book_id = book.book_id` (the desk/business/region cut — `dimensions/book.tql`).
- `trade → counterparty`: `trade.counterparty_id = counterparty.counterparty_id` (the credit/
  concentration cut — `notes/counterparty-exposure.md`; output counts/shares, never the id).
- `position → book` and `position → instrument`: `position.book_id = book.book_id`,
  `position.instrument_id = instrument.instrument_id`. A position is one holding of one instrument in
  one book at one `as_of_date` — the composite key `(book_id, instrument_id, as_of_date)` is what makes
  it unique (`notes/grain.md`). **Position carries no `counterparty_id`** — it is a holding, not a
  trade; you cannot attribute a position to a counterparty in this model.
- `pnl → book`: `pnl.book_id = book.book_id`, unique per `(book_id, pnl_date)`. **No instrument key** —
  P&L is at the book grain, not per-instrument; you cannot break daily P&L down by instrument here.
- `risk → book`: `risk.book_id = book.book_id`, unique per `(book_id, risk_date)`. **No instrument
  key** — VaR/DV01 are book-level snapshots.

## What you can and cannot reach
- **Trade ties to instrument, book, AND counterparty.** Volume and counterparty exposure can cut by
  asset class, desk, and counterparty.
- **Position ties to book and instrument only.** Exposure/concentration can cut by desk and asset
  class, **not** by counterparty.
- **P&L and risk tie to book only.** They can cut by desk/business/region (via `book`), **not** by
  instrument or counterparty. "P&L by asset class" or "VaR by instrument" is **not answerable** from
  these grains — it needs a finer P&L/risk feed. Say so rather than fabricating a join.

## What to do on re-point
1. **Confirm each dimension PK is unique** (1 row per id):
   ```sql
   SELECT instrument_id, COUNT(*) c FROM core.instrument GROUP BY instrument_id HAVING COUNT(*) > 1; -- expect 0
   ```
   Repeat for `book.book_id`, `counterparty.counterparty_id`.
2. **Confirm the composite snapshot grains are unique:**
   ```sql
   SELECT book_id, instrument_id, as_of_date, COUNT(*) c FROM core.position
     GROUP BY 1,2,3 HAVING COUNT(*) > 1; -- expect 0
   ```
   Repeat for `pnl (book_id, pnl_date)` and `risk (book_id, risk_date)`. A non-unique grain silently
   fans out and double-counts.
3. **Verify FK overlap** — orphan FKs drop rows on INNER JOIN:
   ```sql
   SELECT COUNT(*) FROM core.trade t LEFT JOIN core.instrument i USING (instrument_id)
     WHERE i.instrument_id IS NULL; -- expect 0
   ```
   Repeat for `trade.book_id → book`, `trade.counterparty_id → counterparty`,
   `position.{book_id,instrument_id}`, `pnl.book_id`, `risk.book_id`.
4. **Counterparty hierarchy.** If `counterparty_id` is legal-entity-level, true group exposure needs a
   parent crosswalk (`notes/counterparty-exposure.md`). Confirm whether one exists.

## Governance
`counterparty_id` is sensitive — a join key, never an output (`notes/governance-mnpi.md`). `book_id`/
`instrument_id` are operational keys; a single tiny book or a single instrument can re-identify a
position or counterparty relationship, so suppress small cells in fine breakdowns. Output counts,
sums, ratios, and shares — not ids.
