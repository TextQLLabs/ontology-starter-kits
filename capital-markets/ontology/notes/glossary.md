# Glossary — canonical capital-markets / sell-side terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit *Starter definition* to your
division's reality and keep the structure. The durable asset is the pattern: one term → one governed
definition → one place it resolves. The **variance** column matters: the same word is defined
differently across desks, the market-risk team, finance/product control, and the regulator — name
which.

| Term | Starter definition | Resolves via | Where definitions vary |
|---|---|---|---|
| **Instrument** | A tradeable security/contract; grain `instrument_id`. A dimension, not an activity count. | `relations/instrument.tql` · `notes/grain.md` | Instrument vs. underlying vs. contract; corporate actions can split/merge ids over time. |
| **Asset class** | `instrument.asset_class` — equity / rates / credit / fx / commodity. | `dimensions/instrument.tql` · `reference/terminology/asset_class.csv` | Super-asset-class and desk grouping are bespoke per division (override the seed). |
| **Book / desk** | A trading book (`book_id`); rolls up to desk / trading-business / region. | `relations/book.tql` · `dimensions/book.tql` | Book ≠ desk ≠ legal entity ≠ cost center; mapping is firm-specific. |
| **Trade / execution** | One executed fill; grain `trade_id`. The activity spine. | `relations/trade.tql` · `notes/trading-volume.md` | Fill vs. order vs. allocation; one parent order may be many fills. |
| **Notional** | Trade size/consideration on `trade.notional` (unsigned flow). | `trading_volume.tql` · `notes/trading-volume.md` | Consideration vs. contract notional vs. par; ≠ position market value. |
| **Position** | A holding: one instrument in one book at one `as_of_date`. SNAPSHOT, point-in-time. | `relations/position.tql` · `notes/position-value.md` · `notes/grain.md` | EOD vs. intraday snapshot; which marks; netted vs. gross lots. |
| **Market value (MV)** | Mark-to-market of a position, **SIGNED** (+ long / − short). | `position_value.tql` · `notes/position-value.md` | Clean vs. dirty (accrued interest); official vs. model mark; sign convention. |
| **Long / short** | `market_value > 0` long; `< 0` short (direction lives in the sign). | `relations/position.tql` · `filters/trade.tql` | Some sources store short MV positive with a separate direction flag — breaks the CASE logic. |
| **Net exposure** | `SUM(market_value)` — directional bias (longs − shorts). | `gross_net_exposure.tql` · `notes/gross-net-exposure.md` | MV vs. notional vs. delta/beta-adjusted net. |
| **Gross exposure** | `SUM(ABS(market_value))` — balance-sheet usage (longs + |shorts|). | `gross_net_exposure.tql` · `notes/gross-net-exposure.md` | MV vs. notional vs. delta-adjusted gross. |
| **VaR (Value-at-Risk)** | `risk.var_95` — 1-day 95% VaR; the loss not expected to be exceeded 95% of days. | `var_utilization.tql` · `notes/var-utilization.md` | 1-day vs. 10-day, 95% vs. 99%; historical/parametric/MC; standalone vs. diversified; vs. sVaR/ES. |
| **VaR utilization** | `var_95 / var_limit` at the risk date; > 1.0 = limit breach. | `var_utilization.tql` · `notes/var-utilization.md` | Which limit basis; summed-standalone vs. diversified utilization. |
| **DV01** | `risk.dv01` — $ value of a 1bp parallel rate move (rates sensitivity, signed). | `dv01_exposure.tql` · `notes/dv01-exposure.md` | Sign convention; parallel vs. key-rate; DV01 vs. PV01/BPV vs. duration. |
| **Trading P&L** | `pnl.trading_pnl` — total daily trading result (signed); summed over the window. | `trading_pnl.tql` · `notes/trading-pnl.md` | Gross/net of fees & funding; flash vs. clean vs. official. **Not asserted = realized + unrealized.** |
| **Realized P&L** | `pnl.realized_pnl` — P&L locked in by closing/flattening positions. | `trading_pnl.tql` · `notes/trading-pnl.md` | Crystallization rules; fees in/out; independent column, not a derived split. |
| **Unrealized P&L** | `pnl.unrealized_pnl` — mark-to-market P&L on still-open positions. | `trading_pnl.tql` · `notes/trading-pnl.md` | Mark source; what reserves/adjustments are inside; independent column. |
| **P&L volatility** | `STDDEV(trading_pnl)` over the window; annualized × √252. | `pnl_volatility.tql` · `notes/pnl-volatility.md` | Sample vs. population STDDEV; amount vs. return vol; pooled book-day vs. total-series; day count. |
| **Counterparty exposure** | `SUM(trade.notional)` transacted with a counterparty over a window. | `counterparty_exposure.tql` · `notes/counterparty-exposure.md` | **Notional traded (activity), NOT MTM+PFE credit exposure**; gross vs. net; entity vs. parent. |
| **Concentration** | Largest single name's share of total (gross MV for positions; notional for counterparties). | `position_concentration.tql` · `counterparty_exposure.tql` | Top-1 share vs. HHI vs. top-N; instrument vs. issuer; gross vs. net basis. |
| **Venue** | `trade.venue` — execution venue; typed lit / dark / OTC, with MIC region. | `reference/terminology/venue.csv` · `notes/terminology-join-pattern.md` | Public MIC convention; OTC/RFQ handling is firm-specific. |
| **Rating / IG-HY** | `counterparty.rating` → grade (IG / HY) + numeric notch. | `reference/terminology/cpty_rating.csv` | **Public scale convention, not an agency feed**; agency vs. internal rating; entity vs. issue rating. |

> **Scope note (from `schema.tql`):** this is the **capital-markets / sell-side trading** vertical
> (the markets division of a bank / broker-dealer: volume, trading P&L, positions, market/credit
> risk, counterparty exposure). Buy-side wealth/asset management is the **wealth** sibling; retail
> banking is the **finserv** sibling — don't stretch these terms onto them.

## How to override
1. Edit the row (or add one) with your division's definition; reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge.
