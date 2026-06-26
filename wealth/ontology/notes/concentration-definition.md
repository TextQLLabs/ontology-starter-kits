# Concentration risk — definition

**Status:** Adopted · **Surface:** `concentration_risk.tql`

A holding's **weight in its own portfolio** above a threshold — the core suitability/diversification
guardrail. Two scopes:

- **position** — a single security as % of the account (e.g. a legacy single-stock position).
- **issuer** — all securities of one issuer combined (catches "5 share classes of the same name").
  Uses `security.issuer_id`; the more conservative, correct risk view.

## Decisions to pin per deployment
- **Threshold.** Default **10%** (`threshold` param). Firms set house limits (often 5–10% single
  position); IPS/mandate limits may be tighter — wire the limit, don't hardcode a guess.
- **Look-through.** A diversified fund at 30% of a portfolio is *not* concentrated; a single stock
  at 30% is. Decide whether funds are exempt or looked-through to underlying issuers before
  flagging — top-level-only will false-positive on fund-heavy books.
- **Denominator.** Weight is vs. the **account** total at the snapshot (`notes/grain.md`), not the
  firm book. Cash: decide whether it's in the denominator (usually yes).
- **As-of.** One snapshot date — concentration is a point-in-time measure.

Output is aggregate (counts of breaches, accounts affected, max weight); per-account detail is
gated by persona/RBAC and suppressed below `min_cell_size` (`governance-mnpi-pii.md`).
