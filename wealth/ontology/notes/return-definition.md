# Return — the governed definition (TWR vs. MWR)

**Status:** Adopted · **Surfaces:** `time_weighted_return.tql`, `benchmark_relative_return.tql`

"What was the return?" has two correct answers that measure different things. The ontology pins
one as governed and exposes the other explicitly — never silently swaps them.

| | Time-weighted return (TWR) | Money-weighted return (MWR / IRR / Modified Dietz) |
|---|---|---|
| Measures | the **manager's** decision skill | the **client's** actual dollar experience |
| Cash flows | **removed** (geometrically links sub-period returns) | **embedded** (large flows move the number) |
| Use for | performance reporting, manager/benchmark comparison (**GIPS**) | a single client's realized growth, financial planning |
| Governed? | **✅ default** | exposed as `definition="money_weighted"`, not the default |

**Why TWR is governed:** it's the GIPS / comparison standard — two managers (or a manager vs. a
benchmark) are only comparable when client-driven flows are removed. A client who wired in cash
right before a rally shouldn't make the manager look good.

**When MWR is right:** answering "how did *my* money actually do?" for one client — flows are part
of *their* reality. Name it when you use it.

## Mechanics (as implemented)

- **TWR** — per-period return `r = (MV_end − MV_begin − flow) / MV_begin`, then geometrically
  linked: `EXP(SUM(LN(1+r))) − 1`. Needs the periodic valuation series with isolated
  `net_external_flow` (`relations/account_value.tql`). ⚠️ `LN(1+r)` requires `r > −1`; a total
  loss in a period needs special handling — flagged in the surface.
- **MWR** — Modified Dietz over the window: `(MV_end − MV_begin − flow) / (MV_begin + 0.5·flow)`.
  A flow-weighted approximation of IRR; for an exact IRR, solve in Python (Ana's sandbox).

## Two things that void a return number

1. **Dirty flows.** If `net_external_flow` mixes market movement with client cash, both numbers
   are wrong. Verify the flow column isolates external flows before trusting returns.
2. **Wrong/with-no benchmark.** Active return is meaningless if the benchmark doesn't match the
   mandate or the cadences differ (`relations/benchmark.tql`). Name the benchmark used.
