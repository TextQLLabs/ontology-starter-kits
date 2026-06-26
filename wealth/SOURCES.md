# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL, the version
we built against, and when we last checked it. `LICENSING.md` governs what may be redistributed;
this file is about *provenance*. Cite from here, not from memory.

> Access date: **2026-06-17**. Versioned artifacts (GICS revisions, ISO editions) shift — re-check
> on each refresh.

## Classification & identifiers

| System | Authority | Source URL | Notes |
|---|---|---|---|
| OpenFIGI (FIGI) | Bloomberg / OMG | https://www.openfigi.com/ · API https://api.openfigi.com/ | **Public, free.** Preferred normalized instrument id. |
| GICS | MSCI / S&P Global | https://www.msci.com/our-solutions/indexes/gics | Sector **names/structure public**; per-security mapping **licensed**. |
| CUSIP | CUSIP Global Services (S&P/FactSet) | https://www.cusip.com/ | **Licensed** — structural only. |
| ISIN | ANNA | https://www.anna-web.org/standards/isin-iso-6166/ | ISO 6166; structural. |
| ISO 4217 (currency) | ISO | https://www.iso.org/iso-4217-currency-codes.html | Public. |
| ISO 3166 (country) | ISO | https://www.iso.org/iso-3166-country-codes.html | Public. |
| Asset-class taxonomy | (this repo seed) | `reference/terminology/asset_class.csv` | Public convention; override per firm. |

## Data models & reporting standards

| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| FIBO | EDM Council / OMG | https://spec.edmcouncil.org/fibo/ | Enterprise mapping target (parties, instruments, contracts). |
| ISO 20022 | ISO / SWIFT | https://www.iso20022.org/ | Securities/payments message + data model (holdings, transactions, corporate actions). |
| GIPS | CFA Institute | https://www.cfainstitute.org/en/ethics-standards/codes/gips-standards | Why governed return = time-weighted; composite/disclosure rules. |

## Regulatory references

| Topic | Authority | Source URL |
|---|---|---|
| Investment Advisers Act / books & records (17a-4) | US SEC | https://www.sec.gov/investment |
| Reg BI (best interest) / suitability | US SEC / FINRA | https://www.finra.org/rules-guidance/key-topics/regulation-best-interest |
| MiFID II (EU) | ESMA | https://www.esma.europa.eu/ |

## Are we hitting the same sources? (cross-reference)

Yes — the classification this ontology uses traces to the **same authorities** the enterprise
standards point to. **FIBO** and **ISO 20022** both reference **ISIN/FIGI** for instrument identity
and **ISO 4217/3166** for currency/country — the exact public sources we cite. The licensed pieces
(**CUSIP**, the per-security **GICS** mapping) are the same ones a customer already licenses; we
model them structurally and join by code, so our model and the customer's licensed feed agree by
construction. Where models can legitimately differ (a **GICS revision**, a firm's asset-class
taxonomy), that's a *version*, not a *source* — pinned here and discussed in `notes/coding-tuple.md`.
