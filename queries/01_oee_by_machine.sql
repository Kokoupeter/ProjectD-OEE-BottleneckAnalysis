/* ============================================================
   Query 01: OEE Breakdown by Machine Type
   ============================================================
   Business Question:
     Which machines have the lowest OEE, and which component
     (Availability, Performance, Quality) is dragging it down?
   Techniques: CTE, RANK, multiple aggregations
   Expected Finding:
     *** HEADLINE: Fiber Laser has lowest OEE (~55%) ***
     Availability is the primary driver — frequent downtime.
   ============================================================ */
WITH machine_oee AS (
    SELECT
        machine_type,
        COUNT(*) AS total_runs,
        ROUND(AVG(availability_pct), 1) AS avg_availability,
        ROUND(AVG(performance_pct), 1) AS avg_performance,
        ROUND(AVG(quality_pct), 1) AS avg_quality,
        ROUND(AVG(oee_pct), 1) AS avg_oee,
        ROUND(AVG(downtime_minutes), 1) AS avg_downtime,
        ROUND(AVG(queue_minutes), 1) AS avg_queue,
        SUM(downtime_minutes) AS total_downtime_hrs,
        SUM(defect_count) AS total_defects
    FROM production
    GROUP BY machine_type
)
SELECT
    machine_type,
    total_runs,
    avg_oee,
    RANK() OVER (ORDER BY avg_oee ASC) AS oee_rank_worst,
    avg_availability,
    avg_performance,
    avg_quality,
    avg_downtime,
    avg_queue,
    ROUND(total_downtime_hrs / 60.0, 1) AS total_downtime_hours,
    total_defects
FROM machine_oee
ORDER BY avg_oee ASC;
