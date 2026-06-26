# Service line — the department/specialty → service-line rollup

**Status:** Adopted · **The bridge used by `length_of_stay`, `case_mix_index`, `discharge_volume`** ·
**Pairs with:** `notes/identity-resolution.md`, `notes/grain.md`

"Service line" is the clinical business unit a hospital actually manages, budgets, and reports by
(Cardiovascular, Orthopedics, Oncology, Women's & Children's, …). It is **not** a column on the
encounter — it is reached by walking `encounter → department → service_line`, and optionally enriched
through the `service_line` terminology seed.

## How the rollup works

```
encounter.department_id ──→ department.department_id
                              department.service_line  (the rollup attribute)
                                  │  (optional federated enrich)
                                  └──→ service_line_ref.key → service_line_ref.service_line / description
```

- **The fact carries the unit.** Each `encounter` has one owning/discharging `department_id`
  (`notes/identity-resolution.md`). Each `department` carries a `service_line` value (e.g.
  `cardiology`, `orthopedics`, `obstetrics`) and a `dept_type` (`ip`/`ed`/`or`/`clinic`).
- **The seed adds the grouping.** `department.service_line` is the granular specialty key; the
  `service_line` seed (`reference/terminology/service_line.csv`) rolls those keys up to the reported
  service line and adds a description — e.g. `cardiology` and `cardiac_surgery` both roll to
  **Cardiovascular**; `neurology` and `neurosurgery` to **Neurosciences**; `obstetrics` and
  `pediatrics` to **Women's & Children's**. Join federated: `sl.key = d.service_line`
  (`notes/terminology-join-pattern.md`).
- **The governed surfaces filter on the fact.** `length_of_stay.tql`, `case_mix_index.tql`, and
  `discharge_volume.tql` take a `service_line` param and apply `AND d.service_line = ${service_line}`
  after joining `encounter` to `department` — so they run with **zero seed dependency** at the
  granular key level. Join the seed only when a question wants the rolled-up reported group or its
  description.

## The traps

- **Service line lives on `department`, not `encounter`.** Filtering or grouping by service line
  always requires the `encounter → department` join. Skipping it (e.g. trying `e.service_line`) won't
  resolve — there is no such column.
- **Granular key vs. reported rollup.** A `service_line` param value of `cardiology` matches the
  department key; "Cardiovascular" is the *rolled-up* group from the seed and includes
  `cardiac_surgery` too. Decide which level the question means and say so — a "Cardiovascular volume"
  number that only counted `cardiology` (and dropped cardiac surgery) is wrong.
- **`dept_type` is not service line.** `dept_type` (`ip`/`ed`/`or`/`clinic`) is the *kind* of unit, a
  different cut. ED encounters roll to the `emergency` service line via the department regardless of
  `dept_type`.
- **Ambulatory rolls up too.** `appointment.department_id` reaches a service line by the same chain,
  so clinic access can be cut by service line — but appointments are a different grain (`notes/grain.md`).

## On re-point
Every health system's service-line definition is bespoke and politically owned (finance vs. clinical
ops often disagree). Confirm `department.service_line` is populated and matches the seed keys; if the
source maps departments to service lines in its own table, point that as the bridge and **override the
`service_line` seed** to the customer's reported taxonomy. Treat the override like code (PR, review).
