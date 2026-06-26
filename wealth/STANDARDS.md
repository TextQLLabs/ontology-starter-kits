# Standards this ontology stands on

Aligned to the established wealth/asset-management data and reporting standards so it's credible to
a customer's data team and portable across custody / portfolio-accounting systems. The entity spine
is a least-common-denominator you can map any of them onto.

## Data & reference standards

- **FIBO** (Financial Industry Business Ontology, EDM Council / OMG) — the reference ontology for
  financial instruments, parties, and contracts. Map: Client→party, Account→portfolio,
  Security→financial instrument, Position→holding. Use FIBO terms when aligning with a firm's
  enterprise data model.
- **ISO 20022** — the messaging/data standard for securities and payments (incl. `semt`
  securities-management messages: holdings, transactions, corporate actions). The transaction +
  position spine maps to its business components.
- **OpenFIGI** (Bloomberg) — open, free instrument identifier (`figi`). The public, redistributable
  join key; preferred over licensed CUSIP/ISIN. → `notes/coding-tuple.md`.
- **GICS** (MSCI / S&P) — the equity sector classification. Sector **names + structure are public**;
  the **per-security mapping is licensed** — modeled structurally (`LICENSING.md`).
- **GIPS** (Global Investment Performance Standards, CFA Institute) — why the governed return is
  **time-weighted** and composites/methodology must be disclosed (`notes/return-definition.md`).
- **ISO 4217 / 3166** — currency and country codes (public).

## Why this matters
PMs, advisors, and risk/compliance teams think in **measures and classifications** (AUM, TWR, active
return, asset class, GICS sector, concentration), not raw instruments or tables. Anchoring to these
standards lets us say "this maps to FIBO / ISO 20022" and reuse public classification — which makes
the classification layer robust instead of hand-rolled.

## Convergence with the sibling starters
This repo shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`,
governance template, `ana.md`) with the **Healthcare** and **Banking & Payments** starters, and the
same three structural patterns recur:
1. **An identifier is a tuple** (original + normalized + system + version) — `notes/coding-tuple.md`.
2. **Identity is resolved, not assumed** (households / EMPI / golden record) — `notes/identity-resolution.md`.
3. **Classification is externalized** (FIGI/GICS/asset-class seeds, not hard-coded) —
   `notes/terminology-join-pattern.md`.

## Sources & citations
Full provenance — every standard above with a stable URL, version, and access date — is in
**`SOURCES.md`**. Cite from there, not from memory.
