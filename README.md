# Project D: OEE & Bottleneck Analysis with Predictive Machine Monitoring

## Overview
Analysis of 8,000 production run records across 6 machine types in a metal fabrication facility (NJ Sullivan-style). Calculates OEE per machine, identifies the production bottleneck, and flags predictive maintenance patterns.

## Key Finding
**Fiber Laser is the clear production bottleneck.** Lowest OEE (~55%), driven by poor availability. Queue times 3x longer than any other machine. Overheating and Beam Calibration failures are early warning signals for major breakdowns.

**Recommendation:** Acquire a new fiber laser to relieve the bottleneck.

## Tools & Techniques
- Python (pandas, matplotlib, seaborn)
- SQL (SQLite) with CTEs, RANK, LAG, NTILE, PERCENT_RANK, PARTITION BY

## Queries

| # | Query | Technique | Business Question |
|---|-------|-----------|-------------------|
| 01 | OEE by Machine | CTE + RANK | Which machine has worst OEE? |
| 02 | Downtime Analysis | SUM OVER | What causes the most downtime? |
| 03 | Bottleneck Evidence | Multi-indicator | Which machine is the bottleneck? |
| 04 | Monthly OEE Trend | LAG + PARTITION BY | Is OEE improving or degrading? |
| 05 | Predictive Flags | Pattern detection | Which failures predict breakdowns? |

## Visualizations

### OEE Breakdown by Machine Type
![OEE by Machine](visuals/01_oee_by_machine.png)

### Downtime Root Cause
![Downtime](visuals/02_downtime_analysis.png)

### Bottleneck Evidence
![Bottleneck](visuals/03_bottleneck_evidence.png)

### Monthly OEE Trend
![Trend](visuals/04_monthly_oee_trend.png)

### Predictive Maintenance Flags
![Predictive](visuals/05_predictive_flags.png)

## Author
**Kokou Peter** — Data Analyst | [GitHub](https://github.com/kokoupeter)
