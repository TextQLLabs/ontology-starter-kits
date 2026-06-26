# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL and when we
last checked it. `LICENSING.md` governs redistribution; this file is about *provenance*. Cite from
here, not from memory.

> Access date: **2026-06-22**. Versioned artifacts (ClinVar, HGNC, GENCODE, genome build) shift —
> re-check + pin on refresh.

## Classification & coding
| System | Authority | Source URL | Notes |
|---|---|---|---|
| ClinVar (significance) | NCBI | https://www.ncbi.nlm.nih.gov/clinvar/ | Public; **versioned + reclassified** — pin release. |
| ACMG-AMP classification guidelines | ACMG/AMP | https://www.acmg.net/ | The 5-tier framework. |
| HGVS nomenclature | HGVS / HVP | https://hgvs-nomenclature.org/ | Variant naming. |
| HGNC gene symbols | HGNC | https://www.genenames.org/ | Public; approved symbols (aliases renamed). |
| Sequence Ontology | SO consortium | http://www.sequenceontology.org/ | Variant-type classification. |
| GENCODE / RefSeq | GENCODE / NCBI | https://www.gencodegenes.org/ | Gene/transcript annotation; pin to genome build. |

## Data models & formats
| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| GA4GH (VCF, SAM/BAM/CRAM, refget, Phenopackets) | GA4GH | https://www.ga4gh.org/ | Variant/alignment/reference/phenotype interoperability. |
| VCF specification | GA4GH / samtools | https://samtools.github.io/hts-specs/ | Variant-call format; the `variant` spine. |
| Reference builds (GRCh37/GRCh38) | GRC | https://www.ncbi.nlm.nih.gov/grc | Coordinate system; pin the build. |
| OMOP genomic extension | OHDSI | https://ohdsi.github.io/CommonDataModel/ | Genotype-phenotype RWE (reuses healthcare starter). |

## Regulatory references
| Topic | Authority | Source URL |
|---|---|---|
| Clinical lab certification (CLIA) | US CMS | https://www.cms.gov/medicare/quality/clinical-laboratory-improvement-amendments |
| Lab accreditation (CAP) | College of American Pathologists | https://www.cap.org/ |
| Genetic Information Nondiscrimination (GINA) | US EEOC | https://www.eeoc.gov/genetic-information-discrimination |
| Genomic data privacy (HIPAA / GDPR) | US HHS / EU | https://www.hhs.gov/hipaa/ |

## Are we hitting the same sources? (cross-reference)
Yes — the public classification traces to the standards bodies the customer's pipeline already uses.
**VCF/HGVS** name the variants we group; **ClinVar/ACMG** classify them (we ship only the 5-tier
*scheme*, the full database is fetched + pinned); **HGNC/SO/GENCODE** are public releases. Where a
resource is versioned (ClinVar release, GENCODE/build), that's a *version/build* — pin it with the
data extract (`notes/coding-tuple.md`). We never bundle the full reference databases.
