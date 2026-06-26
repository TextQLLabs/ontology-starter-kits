# Identity resolution — the encounter → department → service line and encounter → patient chains

**Status:** Adopted · **Applies to:** every join across the model · **Pairs with:** `notes/grain.md`

The model is a star around the **encounter** spine, held together by five join keys. Most fan-out
bugs (`notes/grain.md`) are really *which key joins to which, and is it 1:1 or 1:N*. Verify the keys
and cardinalities on re-point before trusting any cross-grain number.

## The join keys and the chains
| Key | Lives on (PK) | Referenced as FK by | Cardinality |
|---|---|---|---|
| `patient_id` | `patient` | `encounter`, `appointment` | 1 patient : N encounters / appointments over time |
| `encounter_id` | `encounter` | `or_case`, `charge` | 1 encounter : N OR cases (usually 0–1) ; 1 encounter : N charge lines |
| `provider_id` | `provider` | `encounter` (`attending_provider_id`), `appointment` | 1 provider : N encounters / appointments |
| `facility_id` | `facility` | `department`, `encounter`, `bed_census`, `or_case` | 1 facility : N departments / encounters / census-days / cases |
| `department_id` | `department` | `encounter`, `appointment` | 1 department : N encounters / appointments; 1 department : 1 service_line |

**The chains:**
- `encounter → patient`: `encounter.patient_id = patient.patient_id` (every encounter has one
  patient; a patient has many encounters — distinct-patient counts need `COUNT(DISTINCT patient_id)`,
  not `COUNT(*)`).
- `encounter → department → service_line`: `encounter.department_id = department.department_id`, and
  `department.service_line` is the clinical rollup (`notes/service-line.md`). This is the bridge the
  `length_of_stay`, `case_mix_index`, and `discharge_volume` surfaces use — they JOIN `encounter` to
  `department` to cut by service line. An encounter carries **one** owning/discharging department.
- `encounter → facility`: `encounter.facility_id` directly (also reachable via `department.facility_id`
  — prefer the encounter's own `facility_id` for facility cuts).
- `encounter → attending provider`: `encounter.attending_provider_id = provider.provider_id`.
- `or_case → encounter (→ patient)`: `or_case.encounter_id = encounter.encounter_id`. A case also
  carries `facility_id` directly; OR utilization reads `or_case` alone (no encounter join needed).
- `charge → encounter`: `charge.encounter_id = encounter.encounter_id`. The charge has no
  `department_id`; reach service line through the encounter. Many charge lines per encounter — never
  count charges as encounters (`notes/grain.md`).
- `appointment → patient / provider / department`: ambulatory; not on the encounter spine. An
  appointment is a *scheduled slot*, not a completed visit.
- `bed_census → facility`: `bed_census.facility_id = facility.facility_id`. Census has **no**
  `patient_id` or `encounter_id` — it is a facility-day snapshot (`notes/capacity-definition.md`).

## What to do on re-point
1. **Confirm each PK is unique** (1 row per id) — a non-unique `encounter_id` or `department_id`
   silently fans out:
   ```sql
   SELECT encounter_id, COUNT(*) c FROM core.encounter GROUP BY encounter_id HAVING COUNT(*) > 1; -- expect 0
   ```
2. **Verify FK overlap** — does every `encounter.department_id` resolve to a `department`? Orphan FKs
   drop rows on INNER JOIN:
   ```sql
   SELECT COUNT(*) FROM core.encounter e LEFT JOIN core.department d USING (department_id)
     WHERE d.department_id IS NULL; -- expect 0
   ```
   Repeat for `encounter.patient_id → patient`, `encounter.facility_id → facility`,
   `encounter.attending_provider_id → provider`, `or_case.encounter_id → encounter`,
   `charge.encounter_id → charge` and `appointment.{patient,provider,department}_id`.
3. **Confirm one owning department per encounter.** If the source records every transferred unit as a
   separate department association, the service-line rollup must pick the discharging/owning one — the
   surfaces assume `encounter.department_id` already is that. Decide and document.
4. **Patient identity across encounters.** A patient seen at two facilities may carry two `patient_id`
   / `mrn` values if there's no enterprise master patient index (EMPI). If you need true patient
   counts (unique patients, readmission across sites), confirm an EMPI/crosswalk resolves them —
   otherwise per-patient metrics over-count and cross-site readmissions are missed.

## Governance
`patient_id`/`mrn`/`encounter_id` are direct identifiers — join keys only, never output
(`notes/governance-phi.md` §0). `provider_id`/`npi` identify a clinician — provider-level cuts are
persona-gated and small-cell suppressed. Suppress patient/encounter counts below `min_cell_size`.
