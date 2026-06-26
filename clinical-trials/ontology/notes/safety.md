# Safety — AE rate, SAE rate, protocol deviations

**Status:** Adopted · **Surfaces:** `ae_rate.tql`, `sae_rate.tql`, `protocol_deviation_rate.tql`

Operational safety/quality signals — descriptive, **arm-agnostic**, and **not** a substitute for
the regulated pharmacovigilance workflow.

## AE rate vs SAE rate
- **AE rate** — % of enrolled subjects with ≥1 adverse event, and AEs per subject. Incidence
  (subjects affected) and burden (event count) are different — report both.
- **SAE rate** — % with ≥1 **serious** AE (death, life-threatening, hospitalization, disability,
  congenital anomaly, or medically important). Drives **expedited reporting** (§3 of the governance
  note) — the surface is an aggregate signal, not the reporting system.
- **Severity (CTCAE grade 1-5)** vs **seriousness (SAE flag)** are *different axes* — a Grade 3
  (severe) AE is not automatically serious, and a serious AE can be Grade 2. Don't conflate them.
- **Denominator = enrolled subjects** (exposed), not screened.

## Protocol deviations
Deviations per enrolled subject + the **major** share. A GCP quality + inspection-readiness signal;
major (reportable) deviations matter most. Rising deviation rates at a site flag training/oversight gaps.

## Always arm-agnostic in a blinded trial
AE/SAE/deviation by **arm** can unblind — gated to unblinded roles only
(`notes/governance-blinding-pii.md` §1). The shipped surfaces never group by `arm`.
