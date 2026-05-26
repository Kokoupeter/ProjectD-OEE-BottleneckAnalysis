/* ============================================================
   Query 03: Bottleneck Identification — Queue & Throughput
   ============================================================
   Business Question:
     Which machine is the production bottleneck based on
     queue times, throughput gaps, and capacity utilization?
   Techniques: CTE, multiple bottleneck indicators, RANK
   Expected Finding:
     Fiber Laser is the clear bottleneck: longest queues,
     biggest gap between target and actual throughput,
     highest non-productive time ratio.
   ============================================================ */
WITH bottleneck AS (
    SELECT
        machine_type,
        COUNT(*) AS total_runs,
        ROUND(AVG(queue_minutes), 1) AS avg_queue_min,
        ROUND(MAX(queue_minutes), 0) AS max_queue_min,
        SUM(queue_minutes) AS total_queue_min,
        ROUND(AVG(non_productive_minutes), 1) AS avg_non_prod_min,
        ROUND(100.0 * SUM(non_productive_minutes)
              / SUM(planned_run_minutes + queue_minutes + setup_minutes), 1) AS non_prod_pct,
        SUM(parts_target) AS total_target,
        SUM(parts_produced) AS total_produced,
        SUM(parts_target) - SUM(parts_produced) AS throughput_gap
    FROM production
    GROUP BY machine_type
)
SELECT
    machine_type,
    total_runs,
    avg_queue_min,
    max_queue_min,
    ROUND(total_queue_min / 60.0, 0) AS total_queue_hours,
    avg_non_prod_min,
    non_prod_pct,
    total_target,
    total_produced,
    throughput_gap,
    ROUND(100.0 * total_produced / total_target, 1) AS throughput_attain_pct,
    RANK() OVER (ORDER BY avg_queue_min DESC) AS queue_rank,
    RANK() OVER (ORDER BY throughput_gap DESC) AS gap_rank
FROM bottleneck
ORDER BY avg_queue_min DESC;
