# Data management — query backlog & database-lock readiness

**Status:** Adopted · **Surface:** `query_aging.tql`

EDC data queries (discrepancy/clarification requests) are the clinical-data-management workload.
Their volume and **age** signal whether the database is approaching lock-ready quality.

- **Open queries** — currently unresolved. The backlog.
- **Open rate** — open / total raised.
- **Average open age (days)** — how stale the backlog is, measured to the **data-cut**
  (`analysis_end_date`), not the wall clock. Aging queries block database lock and risk the analysis
  timeline.

## Use
- Trend open count + avg age toward zero approaching database lock.
- Old open queries (e.g. > 30 days) are the priority — a small but stale backlog is worse than a
  large fresh one.
- Cut by site to find sites needing CRA follow-up (add a site join when needed).

This is an **operational** DM metric; it does not assess clinical data *correctness* (that's SDV /
edit checks), only the discrepancy-resolution backlog.
