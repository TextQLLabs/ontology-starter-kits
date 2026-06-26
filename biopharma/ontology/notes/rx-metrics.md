# Rx metrics — TRx / NRx / NBRx and market share

**Status:** Adopted · **Surfaces:** `rx_volume.tql`, `market_share.tql`

Prescription volume comes in three flavors that measure different things — naming the right one is
the discipline (the analog of incurred-vs-paid in insurance).

| Metric | What | Reads as |
|---|---|---|
| **TRx** | TOTAL prescriptions (new + refills) dispensed in the period | the headline volume / installed base |
| **NRx** | NEW prescriptions (excludes refills) | a leading indicator — current prescribing decisions |
| **NBRx** | NEW-TO-BRAND (naive starts + switches to the brand) | the sharpest leading signal — genuinely new demand |

- **TRx lags; NBRx leads.** A brand can have flat TRx while NBRx is collapsing (refills coasting on a
  shrinking new-patient base). Watch NBRx for turning points, TRx for the P&L.
- **Standard units vs scripts** — `units` normalizes pack size; use it to compare across
  formulations. Scripts (TRx) is the commercial headline.

## Market share = ours / the market basket
Share is only meaningful within a defined **market basket** (`market_id` — the set of competing
products in a molecule/therapeutic class). `market_share.tql` computes own / total within the basket
and accepts the same TRx/NRx/NBRx metric — **NBRx share** is the leading share signal (where the
brand is winning *new* decisions), **TRx share** is the realized position.

- **Define the basket deliberately.** Too broad (whole TA) understates share; too narrow (only direct
  competitors) overstates it. The basket is a governed business decision — document it.
- **Name the metric + basket + period** in any share number; "share" alone is ambiguous.

## Licensed data caveat
TRx/NRx/NBRx and prescriber deciles come from **licensed** sources (IQVIA, Symphony). The model is
structural; the data is the customer's licensed feed (`LICENSING.md`), and vendor use-restrictions apply.
