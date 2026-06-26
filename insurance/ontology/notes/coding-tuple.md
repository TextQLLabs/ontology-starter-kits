# Classification & identifier discipline

**Status:** Adopted · **Applies to:** LOB, peril/cause-of-loss, policy/claim identifiers ·
**Sources:** `SOURCES.md`

Same structural lesson as the sibling starters: a coded attribute is a **tuple** (original value +
normalized code + system + version), and you analyze **groupers**, not raw codes.

## Group on the normalized classification, not free text
- **Line of business** → roll a granular LOB to the NAIC major line via `terminology.naic_lob`
  (`dimensions/line_of_business.tql`). Don't group on free-text product names.
- **Cause of loss / peril** → roll to a peril group via `terminology.peril`
  (`dimensions/peril.tql`). Catastrophe aggregation keys off the group + cat flag.

## Public vs licensed (the insurance specifics)
| System | Status | Handling |
|---|---|---|
| NAIC annual-statement lines | public | shipped seed (`naic_lob.csv`) |
| Peril grouping (this repo) | public convention | shipped seed (`peril.csv`); override per carrier |
| **ISO** peril / cause-of-loss / rating-territory codes | **licensed** | structural; source from the customer's licensed feed |
| **PCS** catastrophe codes | **licensed** | structural; tag claims from the customer's feed |
| ACORD identifiers | standard | map at integration |

## Identifiers are a tuple too
Policy and claim numbers are often reused across legacy systems and reformatted on migration — the
"original number" is not a safe cross-system key. Resolve to the warehouse surrogate / party master
(`notes/identity-resolution.md`) and join on that. **Name the classification version** (NAIC lines
and ISO codes are revised) when a number depends on it.
