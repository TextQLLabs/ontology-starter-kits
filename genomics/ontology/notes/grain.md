# Grain — subject → sample → assay → variant, and the fan-out trap

**Status:** Adopted · **Read before counting samples or variants**

The hierarchy is **subject → sample → assay (→ run) → variant**, with **qc_metric** at sample grain.
Different grains; joining them naively fans out.

| Table | Grain | Count this for… |
|---|---|---|
| `subject` | 1 / individual | distinct people (a subject may have many samples) |
| `sample` | 1 / specimen | throughput, TAT, the **denominator** for QC/variant rates |
| `qc_metric` | 1 / sample | QC pass, coverage, call rate |
| `assay` | 1 / library | assay mix; links sample → run |
| `variant` | 1 / variant call | variant yield, pathogenic rate (numerators) |

## Traps
- **Samples are the rate denominator; variants are the numerator.** "% samples with a pathogenic
  variant" needs `COUNT(DISTINCT sample_id)` on the variant side, not `COUNT(*)` of variants. The
  surfaces keep sample counts and variant counts in separate scalar subqueries.
- **One sample → many variants** — joining sample↔variant and counting samples multiplies by variant
  count. Use DISTINCT or pre-aggregate.
- **One subject → many samples** — count distinct subjects vs samples deliberately (re-draws, tumor +
  normal pairs). Most lab-ops metrics are per-sample; clinical positive rate may be per-subject.
- **PASS-only** for variants (`notes/variant-analysis.md`); **single genome build**; thresholds are
  **per assay** (`notes/lab-ops.md`).
- **Tumor/normal pairs** — a tumor sample and its matched normal are two samples for one subject;
  somatic analysis pairs them. Don't double-count the subject.
