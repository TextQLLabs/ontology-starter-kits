# Classification & identifier discipline

**Status:** Adopted · **Applies to:** product/molecule/NDC/ATC, HCP specialty · **Sources:** `SOURCES.md`

Same structural lesson as the sibling starters: a coded attribute is a **tuple** (original value +
normalized code + system + version), and you analyze **groupers**, not raw codes.

## Group on the normalized classification
- **Product** → brand → **molecule** → **therapeutic area** / **ATC class**
  (`dimensions/product.tql`, via `terminology.therapeutic_area` + `terminology.atc`). Analyze the
  molecule/TA, not free-text brand strings (brands vary by market; molecule is stable).
- **HCP specialty** → NUCC specialty group (`dimensions/hcp.tql`, `terminology.nucc_specialty`).
- **NDC** is the package-level product identifier (public, FDA); resolve to `product_id`.

## Public vs licensed
| System | Status | Handling |
|---|---|---|
| NDC (FDA), RxNorm (NLM), NUCC taxonomy | public | shipped / fetchable |
| WHO ATC level-1 anatomy | public structure | shipped seed (`atc.csv`) |
| Full WHO ATC↔molecule + DDD | licensed | structural; source from the customer's feed |
| IQVIA / Symphony Rx + prescriber deciles | **licensed** (the big one) | structural; the customer's licensed feed |

## Version / vintage is part of the citation
- **ATC and NDC are revised**; a molecule's class or a product's NDC can change. Name the version
  when a rollup depends on it.
- **Licensed Rx data is restated each delivery** (projection factors, alignments) — pin the **data
  vintage** for any trend (`notes/grain.md`). An Rx number without its vintage is a half-citation.
