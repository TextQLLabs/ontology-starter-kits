# Governance & quality — FDA-regulated post-market records, MDR/serious-event rates, fail-closed rules

**Status:** Adopted (TEMPLATE — tune §0 and thresholds to YOUR regulatory regime) ·
**Owner:** Regulatory Affairs / Quality Assurance (RAQA) + Data Governance ·
**Enforced via:** `config/org_context.md` · **Surfaces:** `mdr_rate.tql`, `serious_event_rate.tql`
(+ governs `complaint_rate.tql`, `complaint_closure_days.tql`)

These are **non-negotiable defaults.** A deployment branch can tighten them, never loosen them without
a reviewed, attributable decision. The starter ships conservative because complaint and MDR data are
**FDA-regulated quality records** — counts, classifications, and reportability timing are auditable by
the FDA and by notified bodies. This mirrors the provider-ops `governance-phi.md` §0 inventory
discipline; the columns differ (quality records + customer-confidential account data instead of PHI).

## 0. Sensitive-data inventory (fill in per warehouse)

| Data (typical columns) | Role | Rule |
|---|---|---|
| `device_id`, `product_id`, `account_id` | **JOIN KEY ONLY** | allowed in `ON`/`WHERE`/`GROUP BY`; never an output column, chart, or log |
| account / customer name, site/facility identifiers | **AGGREGATE ONLY** | customer-confidential (who bought, who has complaints); roll to region/segment — a single named hospital's complaint count is contractually and competitively sensitive |
| `complaint_id`, complaint narrative / investigation text | **REGULATED — do not free-surface** | the complaint record is an auditable QSR artifact; analytics emit counts/rates, never the narrative or any patient detail it may contain |
| `is_mdr`, `is_serious`, `complaint_type` | **AUDITABLE CLASSIFICATIONS** | these are regulatory determinations (§2); analytics report them faithfully, never re-derive or override the source's flag |
| any patient detail inside a complaint (an injury/death event may reference a patient) | **NEVER OUTPUT** | if complaint narratives carry patient identifiers, treat as PHI — exclude from outputs entirely |

**Using an identifier as a join key is not the same as outputting it.** Every governed surface joins on
`device_id`/`product_id`/`account_id` and outputs none — they return counts, rates, and aggregates only.

## 1. The complaint & MDR records are auditable — report, never re-adjudicate

`complaint`, `is_mdr`, and `is_serious` are the analytic reflection of the company's FDA-regulated
quality system (TrackWise / Veeva QMS or equivalent). The governed surfaces **count and normalize**
these records; they do **not** classify complaints, decide reportability, or override a flag. The
reportability determination is a regulatory/QA process — Ana reports what the source says and flags
discrepancies for QA, it never sets `is_mdr` itself.

- **`mdr_rate` (`mdr_rate.tql`) = SUM(is_mdr) ÷ total complaints received in the window.** Of complaints
  taken in during the period, the share flagged MDR-reportable per **21 CFR 803**. A rising MDR rate is
  an auditable safety/escalation signal — surface it faithfully.
- **`serious_event_rate` (`serious_event_rate.tql`) = serious complaints per 1,000 active devices.**
  `COUNT(*)` of `complaint` where `is_serious` and `received_date` in the window, ×1000 ÷ the active
  installed base (identical denominator to `installed_base.tql`, `notes/installed-base.md`). The
  patient-safety escalation signal — serious = injury / death / serious deterioration.
- Both are windowed on `received_date` (`notes/complaints.md`), the regulatory-clock date.

## 2. The regulations (what the flags mean)

- **21 CFR 820 — Quality System Regulation (QSR).** The overarching device quality system. §820.198
  governs **complaint handling**: complaints must be received, evaluated, investigated where required,
  and closed on a controlled, documented timeline. `complaint_closure_days.tql` reflects that timeline;
  treat open-complaint backlog and closure time as compliance-relevant, not just operational.
- **21 CFR 803 — Medical Device Reporting (MDR).** Manufacturers must report to the FDA when they become
  aware that a device **may have caused or contributed to a death or serious injury**, or **malfunctioned**
  in a way that would likely cause/contribute to a death or serious injury if it recurred. `is_mdr`
  marks a complaint as reportable under this standard.
- **Reportability timing (the audit-critical part):** the MDR clock runs from when the manufacturer
  **became aware** (≈ complaint `received_date`, NOT the device event date). The standard reporting
  windows are **30 calendar days** for most reportable events and **5 working days** for events
  requiring remedial action to prevent unreasonable risk of substantial harm (and for events the FDA
  has designated). This is why `received_date` is the governed window date everywhere
  (`notes/complaints.md`) — it is the date the regulatory obligation starts. Late or missed MDRs are a
  Form 483 / warning-letter exposure; treat any analysis touching reportability timing as auditable.
- **21 CFR 860 — device classification (Class I/II/III).** The risk-class context in
  `device_class_ref` (`notes/terminology-join-pattern.md`).

## 3. Small-cell suppression

Never report a complaint/MDR/serious-event count below **`min_cell_size`** in any cut that could
re-identify a single customer site or a single patient. A serious-event count of 1 at one named account
is both customer-confidential and potentially patient-identifying.

> **`min_cell_size` = 5** (starter default). Configure in `config/org_context.md`. Tighten freely;
> loosening needs RAQA + Compliance sign-off. Applies on the **cross-product** of grouping dimensions —
> account × product × complaint_type can re-identify even when each margin is large.

## 4. Account / customer confidentiality

Who bought what, and which named customer is generating complaints or service issues, is
**customer-confidential** (contractual, and competitively sensitive). Default to **region / segment**
rollups (`dimensions/geography.tql`); account-level complaint, MDR, service, or revenue cuts are
persona-gated (`ana.md`) and small-cell suppressed. Never combine a named account with a serious-event
or MDR detail in the same output.

## 5. Faithful reporting — never massage a regulated number

- Report `is_mdr`, `is_serious`, complaint counts, and closure timing **as the source records them.**
  Do not re-classify, exclude, or "clean" complaints to improve a rate.
- If a rate looks anomalous (a spike, a gap, a suspiciously low MDR share), **flag it for QA** — do not
  silently filter it out. Suppressing or adjusting a regulated count to flatter a metric is a
  data-integrity violation.
- State the basis every time (window on `received_date`, as-of installed base, per-1k denominator) so a
  reported rate is reproducible and auditable.

## 6. Operating constraints

- **Read-only** against the quality/ERP/field-service systems of record; analytics never write back into
  the QMS.
- **Audit** — every governed change (definition, classification mapping, threshold) is proposed →
  reviewed (RAQA) → approved → audited, like code.
- **Data residency / confidentiality** — keep regulated quality data and customer-confidential account
  data in the contracted, access-controlled storage; don't move it across boundaries or into consumer
  cloud drives.

## 7. Scope note
This is the **medical-device / diagnostics company** post-market and commercial view (the manufacturer
side). It is **not** hospital operations (the provider-ops sibling) and **not** pharma commercial (the
biopharma sibling). MDR/QSR are device-specific regimes — don't stretch these surfaces onto a hospital's
incident reporting or a drug's pharmacovigilance.
