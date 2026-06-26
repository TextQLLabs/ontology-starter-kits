# The identifier tuple — original + normalized + system + version

**Status:** Adopted · **Applies to:** every security reference (`security`, `position`,
`transaction`) and instrument join · **Sources:** `SOURCES.md`

A security reference is a **tuple**, not a column — the same structural lesson as clinical codes
in the healthcare starter. Independent financial standards agree:

| Part | This ontology | FIBO / ISO 20022 | OpenFIGI |
|---|---|---|---|
| the human/original value | `security.ticker` | display symbol | ticker |
| the standardized id | `security.figi` (prefer) / `cusip` / `isin` | ISIN | `figi` (the normalized key) |
| which **system** | implied by column / `id_type` | scheme (ISIN/CUSIP/SEDOL/FIGI) | `idType` |
| the **version**/context | exchange + currency + as-of | venue + currency | `exchCode`, `marketSector` |

## Group/join on the NORMALIZED, license-clean id

- **FIGI** (Bloomberg OpenFIGI) is **public and redistributable** → the preferred join/group key.
- **CUSIP** and (per-security) **GICS** are **licensed** → structural only; source from the
  customer's feed, never bundle (`LICENSING.md`).
- **Ticker is the "source value"** — ambiguous (reused across venues, changes on corporate
  actions). Never the join key; resolve it to FIGI upstream and join on FIGI
  (`filters/security.tql`).

## The version/context gap (why it bites)

The same economic instrument has different ids by **venue and currency**, and ids **change on
corporate actions** (mergers, ticker changes, re-orgs). Two consequences:
- Joining a holdings feed to a price/classification feed on `ticker` silently mismatches across
  venues and across time. Join on FIGI (or a point-in-time id map).
- A position's classification can drift when GICS is revised — **name the GICS version** in any
  number that depends on it (`asset-classification.md`).

> Rule of thumb, same as the clinical starter: **an identifier without its system + version is a
> half-citation.** When a number could move between id schemes or revisions, that context is part
> of the answer.
