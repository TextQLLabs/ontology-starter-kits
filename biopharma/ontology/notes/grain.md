# Grain — Rx vs. sales vs. calls, and the licensed-data restatement trap

**Status:** Adopted · **Read before joining facts**

Biopharma commercial facts sit at different grains; joining them naively fans out and double-counts.

| Fact | Grain | Count this for… |
|---|---|---|
| `rx_fact` | prescriber × product × month | TRx/NRx/NBRx, market share, decile coverage |
| `sales_fact` | product × territory × month | gross/net revenue, units |
| `call_activity` | rep call/detail on an HCP | reach, frequency, calls |
| `formulary` | product × plan × month | market access (weight by plan `lives`) |

## Traps
- **Rx is prescriber-grain; sales is territory-grain.** They don't join 1:1. Aggregate each to a
  common grain (e.g. product × month) before comparing; never join rx↔sales row-to-row.
- **Calls are events, not prescribers.** Reach needs `COUNT(DISTINCT hcp_id)`; total calls is
  `COUNT(*)`. Mixing them inverts the reach/frequency split (`reach_frequency.tql` keeps them separate).
- **Formulary access weights by lives**, not by plan count — one big plan ≠ one tiny plan. Always
  multiply by `payer_plan.lives`.
- **Rx-to-call attribution is correlational** — same period overlap ≠ causation (`notes/targeting.md`).

## The licensed-data restatement trap
Licensed Rx data (IQVIA/Symphony) is **restated** — projection factors and prescriber-to-territory
alignments change with each delivery, and historical months get revised. Two consequences:
- A number pulled today for "last quarter" may differ from the same query run next month — pin the
  **data vintage** when reporting a trend.
- Prescriber→territory alignment is as-of a date; re-aligned books restate territory-level history.
Confirm the vintage/alignment basis on discovery and state it — the analog of the bi-temporal
record-version lesson in the other starters.
