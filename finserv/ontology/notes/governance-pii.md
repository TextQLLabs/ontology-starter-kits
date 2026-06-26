# Governance & PII — fail-closed rules for financial data

**Status:** Adopted · **Owner:** Privacy/Compliance + Data Governance · **Enforced via:** `config/org_context.md`

Non-negotiable defaults. A customer branch can tighten them, never loosen them without a reviewed,
attributable decision.

## 1. Mask sensitive identifiers (PCI-DSS + PII)
- **Card PANs**: never store or emit a full card number — **last 4 digits only** (`pan_last4`).
- **Account numbers / SSN / TIN**: never emit in outputs, charts, or logs; mask or omit.
- Card data handling follows **PCI-DSS** (cardholder data is need-to-know and minimized).

## 2. Need-to-know (GLBA)
Return only what the asker is entitled to; **aggregate by default**. Customer-level financial detail
(NPI — nonpublic personal information) requires an authorized reason. Folder/role RBAC gates access.

## 3. Fair lending (ECOA / Reg B)
**Never use protected-class attributes** — race, color, religion, national origin, sex, marital
status, age — in credit-decision logic or as model features, and don't produce analyses that proxy
them into a lending decision. Decline such requests. (Aggregate fair-lending *monitoring* is a
separate, authorized use — keep it clearly scoped.)

## 4. BSA / AML
Suspicious-activity (SAR) detail and investigation status are restricted; surface only to authorized
AML/compliance roles. Don't expose monitoring thresholds broadly.

## 5. Material non-public information (MNPI) & information walls
For any capital-markets / advisory data: respect information walls. Don't combine restricted data
across walls or surface MNPI to roles on the other side.

## 6. Operating constraints
- **SOX** — controls over financially-material reporting; changes to governed financial metrics are
  reviewed and audited (the PR flow).
- **Data residency** — keep data in the contracted region.
- **No PII/credentials in the repo** — the ontology is a knowledge layer; reference where sensitive
  data lives, never replicate it here.

## 7. Small-population caution
When breaking metrics down finely (geography × product × segment), watch for cells small enough to
identify an individual customer; suppress or aggregate up.
