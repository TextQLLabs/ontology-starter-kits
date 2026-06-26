# Standards this ontology stands on

Aligned to the established genomics data standards so it's credible to a lab/bioinformatics team and
portable across LIMS / sequencing / variant systems. The entity spine is a least-common-denominator
you can map onto.

## Data & reference standards
- **GA4GH** — the umbrella interoperability body: **VCF/BCF** (variant calls), **SAM/BAM/CRAM**
  (alignments), **refget** (reference sequences), **Phenopackets** (phenotype). The variant + sample
  spine maps to VCF/sample concepts.
- **HGVS** — variant nomenclature (`hgvs_c`/`hgvs_p`). The normalized variant id — never free text.
- **HGNC** — approved gene symbols. Group on the approved symbol, not aliases.
- **Sequence Ontology (SO)** — variant-type classification (SNV/indel/CNV/SV).
- **ClinVar / ACMG-AMP** — clinical-significance classification (5-tier). Versioned + reclassified.
- **GENCODE / RefSeq** — gene/transcript annotation, pinned to a **genome build (GRCh37/GRCh38)**.
- **CLIA / CAP** — clinical-lab certification: only validated pipelines produce reportable clinical
  results (`notes/governance-genomic-pii.md` §4).
- **OMOP genomic extension** — for genotype-phenotype RWE (the RWE path reuses the healthcare starter).

## Why this matters
Lab-ops, bioinformatics, and clinical-reporting teams think in **operational + classification
metrics** (QC pass, TAT, variant yield, diagnostic yield, significance tiers), not raw VCF rows.
Anchoring to GA4GH + HGVS/HGNC/ClinVar lets us reuse public classification and pin to a genome build.

## Convergence with the sibling starters
Shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`, governance
template, `ana.md`) with the Healthcare, FinServ, and other Life-Sciences starters. Same three
structural patterns recur, with a genomics twist on the third:
1. **A code is a tuple** (raw + normalized + system + **version/genome build**) — `notes/coding-tuple.md`.
2. **Identity is resolved, not assumed** (subject vs sample; cross-system ids) — `notes/identity-resolution.md`.
3. **Classification is externalized** (ClinVar/SO/HGNC, not hard-coded) — `notes/terminology-join-pattern.md`.
Plus a domain-specific governance constraint: **genomic data is inherently identifying**.

## Sources & citations
Full provenance — every standard above with a stable URL — is in **`SOURCES.md`**. Cite from there.
