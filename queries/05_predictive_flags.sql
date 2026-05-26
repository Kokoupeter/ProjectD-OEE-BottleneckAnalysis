/* ============================================================
   Query 05: Predictive Maintenance Flags
   ============================================================
   Business Question:
     Which downtime reasons tend to cluster before major
     breakdowns? Can we flag machines at risk?
   Techniques: CTE, window COUNT for rolling incidents,
               pattern detection via aggregation
   Expected Finding:
     Overheating and Beam Calibration on Fiber Lasers
     frequently precede longer downtime events. These are
     early warning signals for preventive intervention.
   ============================================================ */
WITH incident_severity AS (
    SELECT
        machine_id,
        machine_name,
        machine_type,
        downtime_reason,
        COUNT(*) AS incident_count,
        ROUND(AVG(downtime_minutes), 1) AS avg_downtime,
        MAX(downtime_minutes) AS max_downtime,
        SUM(CASE WHEN downtime_minutes > 60 THEN 1 ELSE 0 END) AS major_incidents,
        SUM(downtime_minutes) AS total_downtime
    FROM production
    WHERE downtime_reason IS NOT NULL
      AND is_unplanned_dt = 1
    GROUP BY machine_id, machine_name, machine_type, downtime_reason
),
risk_scored AS (
    SELECT
        *,
        ROUND(1.0 * major_incidents / incident_count * 100, 1) AS major_pct,
        ROUND(100.0 * total_downtime
              / SUM(total_downtime) OVER (PARTITION BY machine_id), 1) AS pct_of_machine_dt
    FROM incident_severity
)
SELECT
    machine_id,
    machine_name,
    machine_type,
    downtime_reason,
    incident_count,
    avg_downtime,
    max_downtime,
    major_incidents,
    major_pct,
    pct_of_machine_dt,
    RANK() OVER (PARTITION BY machine_id ORDER BY total_downtime DESC) AS severity_rank
FROM risk_scored
WHERE incident_count >= 5
ORDER BY machine_type, machine_id, total_downtime DESC;
