# Asset classification — the analytic layer

**Status:** Adopted · **Surfaces:** `asset_allocation.tql` · **Dimensions:** `asset_class.tql`, `sector.tql`

Raw instruments are unusable for allocation analysis the same way raw ICD codes are for disease
prevalence — you analyze **groupers**, not individual securities. Three public/structural layers:

1. **Asset class** (default) — equity / fixed income / cash / alternatives / real assets, rolled
   up to a super-class (growth / defensive / diversifier). Public seed:
   `reference/terminology/asset_class.csv`. This is the cross-asset cut every allocation question
   starts from, and it needs no licensed data.
2. **GICS sector** (equities) — the 11-sector hierarchy. The sector **names + structure are
   public** (shipped in `gics_structure.csv`), but the **per-security GICS assignment is licensed**
   (MSCI/S&P) — source it from the customer's feed onto `security.gics_sector`; we never bundle the
   mapping. See `LICENSING.md`.
3. **Issuer** — for single-issuer concentration and look-through; `security.issuer_id`.

## Rules
- **Group on the normalized classification on `security`**, never by parsing instrument names.
- **Name the version.** GICS is revised (the 2018 real-estate split is the well-known one) and
  asset-class taxonomies differ by firm — say which when a number depends on it
  (`notes/coding-tuple.md`).
- **Look-through is a decision.** A fund's headline asset class hides its underlying exposures;
  decide whether allocation is top-level or looks through commingled vehicles, and document it.
- **Multi-asset / unclassified** instruments need a home — don't let them silently drop from the
  denominator (that inflates every other weight).
