# NAICS — North American Industry Classification System

**What:** the standard hierarchical industry classification for commercial customers, counterparties,
and merchants. Hierarchical like ICD-10 chapters: 2-digit **sector** → 3 subsector → 4 industry group
→ 5 industry → 6 national industry. (e.g. 52 Finance & Insurance → 522 Credit Intermediation →
5221 Depository Credit Intermediation → 522110 Commercial Banking.)

**Source (free, public domain):** US Census Bureau (https://www.census.gov/naics/). Revised every
5 years (2022 is current). The loader pulls the full 2–6 digit file.

## Table: `terminology.naics_codes` / `naics_codes.csv`
| column | notes |
|---|---|
| `naics` | 2–6 digit code |
| `sector_name` | 2-digit sector label |
| `industry_name` | label at the code's level |

The shipped seed is **sector-level** (2-digit); load the full Census file for subsector/industry
detail. The 2-digit sector is a pure string op: `LEFT(CAST(naics AS VARCHAR), 2)`.

## Join
`dimensions/industry.tql`: `CAST(e.naics AS VARCHAR) = naics_codes.naics` (or join on the 2-digit
sector for a sector rollup). Note manufacturing (31–33), retail (44–45), and transport (48–49) span
multiple 2-digit codes — the seed includes each member.
