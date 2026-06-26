# Governance & PHI — fail-closed rules for health-system operations data

**Status:** Adopted (TEMPLATE — tune §0 and the thresholds to YOUR compliance regime) ·
**Owner:** Privacy/Compliance + Data Governance · **Enforced via:** `config/org_context.md`

These are **non-negotiable defaults**. A deployment branch can tighten them, never loosen them
without a reviewed, attributable decision. The starter ships conservative settings because any real
encounter/ADT/scheduling warehouse is patient-grain PHI; your compliance team sets the final values
for HIPAA Safe Harbor / Expert Determination, state rules, and internal policy. This mirrors the
healthcare-payer sibling's §0 identifier inventory — the discipline is identical, the columns differ
(encounters/ADT instead of claims).

## 0. Direct-identifier inventory (fill in per warehouse)

Inventory every direct identifier in the connected schema on day one (dry-run step), then classify
each into exactly one role:

| Identifier (typical columns) | Role | Rule |
|---|---|---|
| `patient_id`, `mrn`, `encounter_id` | **JOIN KEY ONLY** | May appear in `ON`/`WHERE`/`GROUP BY` internals; **never in an output column, chart, label, or log** |
| `provider_id`, `npi` | join key; provider-level output only in authorized provider-performance work | A clinician is identifiable; provider-level cuts are persona-gated (`ana.md`) and small-cell suppressed |
| patient name, guarantor name | **NEVER OUTPUT** | Not needed for analytics; exclude from any SELECT list |
| SSN, full DOB (`birth_date`), phone, email, full street address | **NEVER OUTPUT** | `birth_date` used *internally* for age math only; only age/age-band leaves — never the raw DOB |
| ZIP code | **AGGREGATE ONLY** | `zip3` (first 3 digits, Safe Harbor) max, and only where the 3-digit area > 20,000 people; the reference model already carries `zip3` |
| `facility_id`, `department_id` | operational keys | Not patient PHI, but a single tiny unit can re-identify; suppress small cells in facility × unit × condition cuts |

**Using an identifier as a join key is not the same as outputting it.** Every governed surface joins
on `patient_id`/`encounter_id`/`provider_id` and outputs none of them — they return counts, rates,
and aggregates only.

## 1. Small-cell suppression (the one that bites most)

Never report a cell whose patient/encounter count is **< `min_cell_size`**. Show `<{n}` or suppress
the row.

> **`min_cell_size` = 11** (starter default — the CMS cell-suppression standard).
> Configure in `config/org_context.md`; common alternatives: 10 (several state agencies), 30 (some
> internal policies). Tighten freely; loosening below 11 needs Compliance sign-off.

Applies to **every** count/rate output, including subgroup breakdowns — service line × facility ×
disposition, or a low-volume DRG at one campus, can re-identify a patient. Suppress complementary
cells too if a total plus one subgroup lets you back out a suppressed cell.

## 2. Minimum necessary (HIPAA) — default to aggregate

Return only the fields needed to answer. **Default to aggregates**; patient-level or
encounter-level detail requires an explicit, authorized reason recorded in the thread. Never emit
direct identifiers (§0) in outputs, charts, or logs. `birth_date` → derive `age`/age-band internally
and emit only the band.

## 3. Sensitive service lines & diagnoses — extra gating

- **42 CFR Part 2** — substance-use-disorder records have heightened federal protection.
- Also gate: **behavioral/mental health** (the `behavioral_health` service line), **HIV/AIDS,
  reproductive/sexual health, genetic.**
Do not surface patient-level detail for these categories without explicit authorization; in
aggregate, apply suppression strictly (these subgroups are small and re-identifiable).

## 4. Re-identification risk — socioeconomic & geographic joins

Patient-level joins to socioeconomic/SDOH data (income, housing, census tract, race/ethnicity
imputation) can **re-identify small groups even in aggregate output**: a rare DRG × a small geography
× an age band may describe one person. Before adding any such join: require an approved purpose,
aggregate the socioeconomic attribute to the coarsest level that answers the question, apply
`min_cell_size` on the **cross-product** of every grouping dimension, and prefer area-level
(census-tract-and-coarser) attributes over person-level ones.

## 5. De-identification reference (HIPAA Safe Harbor)

The 18 identifiers that must be removed for a data set to be "de-identified": names; geographic
subdivisions smaller than state (incl. ZIP, except first 3 digits per rules); all date elements finer
than year (except year) for dates related to an individual, and ages > 89; phone/fax; email; SSN;
MRN; health-plan beneficiary #; account #; certificate/license #; vehicle/device IDs; URLs; IPs;
biometric IDs; full-face photos; any other unique identifier. Note: operational date fields
(`admit_ts`, `discharge_ts`, `census_date`, `case_date`, `scheduled_ts`, `post_date`) are dates
related to an individual — fine for internal LOS/throughput math, but don't emit an individual's
admit/discharge timestamps in patient-level output.

## 6. Operating constraints

- **BAA required** before any PHI flows. No consumer cloud drives (Google/personal). Use the
  customer's enterprise, BAA-covered storage.
- **Data residency** — keep data in the contracted region; don't move PHI across boundaries.
- **Audit** — every governed change is proposed → reviewed → approved → audited (like code).

## 7. Provider performance

Provider-level throughput, OR utilization, and outcome cuts (`provider_id`/`npi`) are sensitive HR /
peer-review material — surface only to entitled roles (`ana.md`), apply suppression, and never
combine with patient PHI in the same output.
