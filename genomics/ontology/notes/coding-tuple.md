# Classification & coding discipline

**Status:** Adopted · **Applies to:** variants (HGVS/ClinVar/SO), genes (HGNC), genome build · **Sources:** `SOURCES.md`

Same structural lesson as the sibling starters: a coded attribute is a **tuple** (raw + normalized +
system + **version/build**), and you analyze **groupers**, not raw strings.

## Group on the normalized classification
- **Variant** → normalized **HGVS** nomenclature (not free-text), classified by **ClinVar/ACMG**
  significance and **Sequence Ontology** type (`dimensions/variant.tql`,
  `terminology.clinical_significance`, `terminology.variant_type`).
- **Gene** → **HGNC** approved symbol (`terminology.hgnc`) — never an alias/legacy symbol (gene
  symbols are renamed; aliases collide).
- **Significance** → the ClinVar 5-tier scheme; "reportable" = P/LP by default (VUS excluded).

## Public vs licensed/large
| System | Status | Handling |
|---|---|---|
| ClinVar 5-tier scheme, Sequence Ontology, HGNC | public | shipped scheme / fetchable |
| Full ClinVar variant database | public but large + **versioned/reclassified** | fetch + pin release |
| GENCODE / RefSeq annotations | public | fetch + pin to genome build |

## Version AND genome build are part of the citation
- **ClinVar reclassifies** — a variant's significance changes between releases; **name the ClinVar
  version + date** for any pathogenic rate (`notes/variant-analysis.md`).
- **Genome build (GRCh37 vs GRCh38)** changes coordinates — calls aren't comparable across builds
  without lift-over. Pin the build.
- HGNC symbols are renamed over time — map aliases to the current approved symbol before grouping.
- An HGVS/ClinVar result without its **build + ClinVar version** is a half-citation.
