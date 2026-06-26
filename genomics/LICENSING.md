# Licensing — what ships vs. what you source

This starter ships **only free / public** classification *schemes*. Large public reference resources
are **fetched per release + pinned to a genome build**, not hand-bundled. There is little
proprietary licensing in core genomics (most references are public) — the discipline here is
**versioning/build pinning** and **privacy**, not paid licenses.

## Ships in this repo (public schemes)
| System | Form | Where |
|---|---|---|
| ClinVar 5-tier significance scheme | seed CSV | `reference/terminology/clinical_significance.csv` |
| Sequence Ontology variant types | seed CSV | `reference/terminology/variant_type.csv` |
| Assay-type categories | seed CSV | `reference/terminology/assay_type.csv` |

## Public but large — fetch per release + PIN (do not hand-bundle)
| Resource | Why pin | Handling |
|---|---|---|
| **ClinVar** (full variant significance) | **versioned + reclassified** — significance changes between releases | fetch release; record the ClinVar version with every pathogenic-rate number |
| **HGNC** (full gene set) | symbols renamed over time | fetch current; map aliases → approved symbol |
| **GENCODE / RefSeq** annotation | tied to a **genome build** (GRCh37/GRCh38) | fetch + pin to the build the data was called on |
| **Sequence Ontology** | versioned | fetch current |

## Privacy + certification gates (not licensing, but access)
- **Subject-linked variant calls** — gated; genomic data is inherently identifying
  (`notes/governance-genomic-pii.md`). Stays in the customer's controlled store; ontology read-only.
- **Clinical reporting** requires a **CLIA/CAP-validated** pipeline — research-grade calls are not
  clinical results.

## Rule of thumb
Public references are reusable but **only meaningful with their version + genome build pinned** — an
unpinned ClinVar rate is not reproducible. We ship the small classification *scheme*; the full
release + the customer's variant data stay in their warehouse, joined by key.
