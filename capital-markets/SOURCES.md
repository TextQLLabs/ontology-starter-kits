# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL and when we
last checked it. `LICENSING.md` governs redistribution; this file is about *provenance*. Cite from
here, not from memory.

> Access date: **2026-06-24**. Versioned artifacts (Basel/FRTB rule text, FIX protocol versions, ISO
> code-list updates, OpenFIGI coverage, MIC operating-list refreshes) shift — re-check on refresh, and
> note the **rule version / fiscal year** when benchmarking risk figures against regulatory numbers.

## Instrument & trade identification
| System | Authority | Source URL | Notes |
|---|---|---|---|
| FIGI (Financial Instrument Global Identifier) | Object Management Group / Bloomberg OpenFIGI | https://www.openfigi.com/ | **Open / free** instrument identifier — the recommended redistributable join key for `instrument_id`. |
| ISIN (ISO 6166) | ISO / ANNA (Association of National Numbering Agencies) | https://www.iso.org/standard/78502.html | International securities identifier; numbering-agency licensed in some jurisdictions — customer-sourced cross-reference. |
| CFI (ISO 10962) | ISO / ANNA | https://www.iso.org/standard/81140.html | Classification of Financial Instruments — maps to `instrument.asset_class` / `sector`. |
| FIX Protocol | FIX Trading Community | https://www.fixtrading.org/ | Execution messaging standard behind the `trade` spine (`side`, `quantity`, `price`, `venue`). |
| ISO 4217 currency codes | ISO | https://www.iso.org/iso-4217-currency-codes.html | `instrument.currency`. |
| MIC (ISO 10383 Market Identifier Code) | ISO / SWIFT (registration authority) | https://www.iso20022.org/market-identifier-codes | Venue → MIC / region; `reference/terminology/venue.csv`. |

## Risk, exposure & reporting standards
| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| Basel market-risk framework / FRTB | Basel Committee on Banking Supervision (BIS) | https://www.bis.org/bcbs/publ/d457.htm | Market-risk capital + VaR/ES conventions; the surface VaR is a **1-day 95% management** figure, not the regulatory 10-day 99% / FRTB ES number. |
| SA-CCR (Standardised Approach for Counterparty Credit Risk) | BCBS (BIS) | https://www.bis.org/bcbs/publ/d424.htm | Counterparty credit-exposure (PFE) convention — **contrast** reference; this repo's counterparty surface is traded notional, NOT SA-CCR. |
| ISDA documentation / netting | ISDA | https://www.isda.org/ | Netting-set / master-agreement context for counterparty exposure (modeled structurally). |
| MiFID II (transaction & transparency reporting) | ESMA | https://www.esma.europa.eu/policy-rules/mifid-ii-and-mifir | Venue / MIC / lit-dark-OTC conventions behind `trade.venue` and the venue seed. |
| DV01 / PV01 rates-sensitivity convention | market convention | (industry standard) | `risk.dv01` — dollar value of a 1bp parallel rate move. |

## Regulatory references
| Topic | Authority | Source URL |
|---|---|---|
| Volcker Rule (proprietary-trading limits) | US regulators (Fed/OCC/FDIC/SEC/CFTC) | https://www.federalreserve.gov/supervisionreg/volcker-rule.htm |
| Large exposures framework | BCBS (BIS) | https://www.bis.org/bcbs/publ/d283.htm |
| Market-abuse / surveillance (MAR) | ESMA | https://www.esma.europa.eu/policy-rules/market-abuse |
| Information barriers / Chinese walls | firm policy + FINRA/SEC, FCA | (jurisdiction-specific) |

## Are we hitting the same sources? (cross-reference)
Yes — the classification traces to the same authorities the enterprise standards reference. **FIX**
and the OMS-EMS organize trades around the same `side`/`quantity`/`price`/`venue` shape; **FIGI / ISIN
/ CFI** are the same instrument identifiers the security master already carries; the **Basel/FRTB**
and **SA-CCR** frameworks are what the firm's market-risk and credit-risk functions already report to;
**ISO MIC** is the venue list MiFID II reporting already uses. Where models differ (a new Basel rule
version, a FIX protocol release, a MIC operating-list refresh), that's a *version*, not a *source*.
The licensed pieces (Bloomberg / Refinitiv / rating-agency reference and market data, the
authoritative ISIN↔FIGI cross-reference, agency rating mappings) are the same ones a markets division
already licenses; we model the columns + join structurally and the customer's licensed feed supplies
the values, so our model and the licensed feed agree by construction (`LICENSING.md`).
