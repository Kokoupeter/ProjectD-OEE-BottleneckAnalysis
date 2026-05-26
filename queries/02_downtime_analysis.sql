/* ============================================================
   Query 02: Downtime Root Cause Analysis
   ============================================================
   Business Question:
     What are the top downtime reasons, and which are
     unplanned vs scheduled? Where is time being lost?
   Techniques: CTE, SUM OVER for share, filtered aggregation
   Expected Finding:
     Fiber Laser dominates unplanned downtime. Overheating
     and Beam Calibration are the top recurring failures.
   ============================================================ */
WITH dt_stats AS (
    SELECT
        machine_type,
        downtime_reason,
        COUNT(*) AS occurrences,
        SUM(downtime_minutes) AS total_downtime_min,
        ROUND(AVG(downtime_minutes), 1) AS avg_downtime_min,
        SUM(is_unplanned_dt) AS unplanned_count
    FROM production
    WHERE downtime_reason IS NOT NULL
    GROUP BY machine_type, downtime_reason
)
SELECT
    machine_type,
    downtime_reason,
    occurrences,
    total_downtime_min,
    ROUND(total_downtime_min / 60.0, 1) AS total_downtime_hrs,
    avg_downtime_min,
    unplanned_count,
    ROUND(100.0 * total_downtime_min / SUM(total_downtime_min) OVER (), 1) AS pct_of_all_downtime,
    ROUND(100.0 * total_downtime_min
          / SUM(total_downtime_min) OVER (PARTITION BY machine_type), 1) AS pct_within_machine
FROM dt_stats
ORDER BY total_downtime_min DESC
LIMIT 20;
