# Variant analysis — yield, pathogenic rate, and the PASS/significance traps

**Status:** Adopted · **Surfaces:** `variant_yield.tql`, `pathogenic_variant_rate.tql`

The two variant-level surfaces. Both are **aggregate** — they never emit subject-linked calls
(`notes/governance-genomic-pii.md`).

## Always PASS-only
`filter = 'PASS'` before counting anything. Variant callers emit many low-confidence/no-call records;
counting them inflates yield and pollutes the pathogenic rate. Every variant surface filters to PASS.

## Variant yield
PASS variants per **sequenced sample**. A pipeline-sensitivity signal — yield is fairly stable for a
given assay/build, so a shift flags a pipeline change, reference-build change, or sample-quality
drift. Denominator = sequenced samples (not just samples-with-variants), so "0-variant" samples count.

## Pathogenic-variant rate (diagnostic yield)
% of sequenced samples with ≥1 PASS **pathogenic / likely-pathogenic** variant. The clinical
positive rate. Two pitfalls:
- **Significance is versioned and reclassified.** ClinVar/ACMG calls change over time — a VUS can
  become pathogenic (or the reverse). **Name the ClinVar version + date** for any pathogenic rate
  (`notes/coding-tuple.md`); a rate is only comparable within one classification vintage.
- **VUS is not positive.** "Uncertain significance" is excluded from the reportable rate by default
  (`reportable` = P/LP). Decide your policy and state it.

## Genome build matters
Coordinates/calls depend on the reference build (GRCh37 vs GRCh38). Mixing builds mismatches
variants — confirm a single build (or a lift-over) before pooling (`notes/coding-tuple.md`).
