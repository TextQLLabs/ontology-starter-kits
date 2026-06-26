# Standards this ontology aligns with

The entity spine is a least-common-denominator of the established financial-services models — map
any of them onto it.

## Industry models
- **FIBO** (Financial Industry Business Ontology, EDM Council) — the reference ontology for
  financial instruments, parties, and contracts. Our Customer/Party, Account, Loan, and Product
  entities map to FIBO's Party, FinancialAccount, LoanContract, and ProductOffering.
- **BIAN** (Banking Industry Architecture Network) — service-domain reference architecture for
  banking. Useful when aligning to a bank's capability map.
- **ISO 20022** — the messaging standard for payments/securities; the source of structured payment
  fields (debtor/creditor, amount, purpose codes). Our Payment/Transaction entity follows its grain.
- **ACORD** — insurance data standard (for the insurance branch).
- **FIX / FpML** — capital-markets trade messaging (for the capital-markets branch).

## Classification & identifier systems (see `reference/terminology/` + `LICENSING.md`)
- **MCC** (ISO 18245) — merchant category codes on card transactions. Public. The primary
  transaction-classification system (the "what kind of spend" grouper).
- **NAICS** — North American Industry Classification System (US Census, public domain). Hierarchical
  industry codes for commercial customers, counterparties, and merchants.
- **ISO 4217** (currency), **ISO 3166** (country) — public reference dimensions.
- **LEI** (GLEIF) — Legal Entity Identifier; open. **BIC/SWIFT** — bank identifiers.
- **GICS** (MSCI/S&P), **CUSIP/ISIN/SEDOL** (security ids), **rating-agency scales**
  (S&P/Moody's/Fitch) — licensed; modeled structurally, joined to the customer's licensed copy.

## Risk / regulatory groupings (modeled as logic, not licensed data)
- **Delinquency buckets** — current / 1–29 / 30–59 / 60–89 / 90–119 / 120+ DPD → status.
- **CECL / IFRS 9 stages** — Stage 1 (performing) / 2 (significant increase in credit risk) /
  3 (credit-impaired). The risk-grouping analog (computed from delinquency + rating).
- **Basel asset classes** — for regulatory capital views.

## Branching to other verticals
The six-layer pattern is identical; swap the entity spine and reference layer:
- **Insurance** — Policy, Claim, Premium, Coverage; ACORD; loss-ratio / combined-ratio metrics.
- **Capital markets** — Security, Position, Trade, Order; FIX/FpML; P&L, VaR, exposure.
- **Wealth / asset management** — Portfolio, Holding, Account, Benchmark; AUM, returns, flows.
