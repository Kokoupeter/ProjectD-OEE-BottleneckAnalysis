/* ============================================================
   Query 04: Monthly OEE Trend by Machine Type
   ============================================================
   Business Question:
     Is OEE improving or degrading over time? Are any machines
     showing signs of accelerating failure?
   Techniques: CTE, LAG for trend, PARTITION BY machine
   Expected Finding:
     Fiber Laser OEE may show degradation trend, signaling
     need for replacement. Other machines hold steady.
   ============================================================ */
WITH monthly_oee AS (
    SELECT
        run_month,
        machine_type,
        ROUND(AVG(oee_pct), 1) AS avg_oee,
        ROUND(AVG(availability_pct), 1) AS avg_avail,
        COUNT(*) AS run_count,
        SUM(downtime_minutes) AS total_downtime
    FROM production
    GROUP BY run_month, machine_type
)
SELECT
    run_month,
    machine_type,
    avg_oee,
    avg_avail,
    run_count,
    total_downtime,
    LAG(avg_oee, 1) OVER (PARTITION BY machine_type ORDER BY run_month) AS prev_month_oee,
    ROUND(avg_oee - LAG(avg_oee, 1) OVER (PARTITION BY machine_type ORDER BY run_month), 1) AS oee_change
FROM monthly_oee
ORDER BY machine_type, run_month;
