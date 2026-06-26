# Classification-System Licensing — what's bundled vs. fetched

Financial-services classification and identifier systems carry different licenses, so this ontology
is deliberate about which it **bundles**, which it **models structurally**, and which it **fetches
with the customer's own license**.

| System | Domain | License | In this starter |
|---|---|---|---|
| **MCC** (ISO 18245) | Merchant category codes | Published by networks/IRS; widely usable | ✅ Crosswalk shipped (code → category) |
| **NAICS** | Industry classification | Public domain (US Census) | ✅ Crosswalk shipped (code → sector hierarchy) |
| **ISO 4217** | Currency codes | Public | ✅ |
| **ISO 3166** | Country codes | Public | ✅ |
| **LEI** (GLEIF) | Legal entity identifier | Open / free | ✅ Reference, fetched from GLEIF |
| **BIC / SWIFT** | Bank identifiers | Usage-restricted (SWIFT) | ⚙️ Structure only |
| **Delinquency buckets / CECL stages / Basel classes** | Risk groupings | Standard logic (not proprietary data) | ✅ Modeled as logic |
| **GICS** (MSCI/S&P) | Sector classification (securities) | ❌ Licensed | ⚙️ Structure only |
| **CUSIP / ISIN / SEDOL** | Security identifiers | ❌ Licensed (CUSIP/SEDOL) | ⚙️ Structure only — ISIN/FIGI more open |
| **Rating-agency scales** (S&P/Moody's/Fitch) | Credit ratings | ❌ Licensed (agency data) | ⚙️ Bucket logic only; join to licensed data |

## Rules
1. **Public systems (MCC, NAICS, ISO codes, LEI)** — safe to load and use; commit the crosswalks
   with a provenance line (source + version). The loader builds them; Ana joins them in Python.
2. **Risk groupings (delinquency / CECL / Basel)** — modeled as logic in `.tql`, not as licensed
   data; safe everywhere.
3. **Licensed systems (GICS, CUSIP/SEDOL, agency ratings)** — modeled structurally (columns/joins
   exist) but never bundled; join to the customer's own licensed table. Note license + effective
   date in `ontology/notes/code-systems-overview.md`.
4. **Never** commit cardholder PANs, account numbers, or any PII to the repo — the ontology is a
   knowledge layer, not a data store (see `notes/governance-pii.md`).
