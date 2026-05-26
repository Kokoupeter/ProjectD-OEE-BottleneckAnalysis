"""
00_generate_data.py — Project D: OEE & Bottleneck Analysis
Generates 8,000 production run records across 6 machine types.
Simulates NJ Sullivan-style manufacturing data for 2023.
Fiber Laser is embedded as the bottleneck machine.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(55)
N = 8000

# --------------------------------------------------
# Machines: name, base OEE components, run share
# Fiber Laser intentionally has worst availability
# --------------------------------------------------
machines = {
    "M001": {"name": "Fiber Laser 1",    "type": "Fiber Laser",
             "avail": 0.72, "perf": 0.82, "qual": 0.94, "share": 0.22},
    "M002": {"name": "Fiber Laser 2",    "type": "Fiber Laser",
             "avail": 0.70, "perf": 0.80, "qual": 0.93, "share": 0.18},
    "M003": {"name": "Press Brake A",    "type": "Press Brake",
             "avail": 0.88, "perf": 0.90, "qual": 0.97, "share": 0.15},
    "M004": {"name": "CNC Mill 1",       "type": "CNC Mill",
             "avail": 0.91, "perf": 0.88, "qual": 0.96, "share": 0.15},
    "M005": {"name": "Welding Station",  "type": "Welding",
             "avail": 0.90, "perf": 0.87, "qual": 0.95, "share": 0.15},
    "M006": {"name": "Paint Booth",      "type": "Paint Booth",
             "avail": 0.93, "perf": 0.91, "qual": 0.97, "share": 0.15},
}

machine_ids = list(machines.keys())
machine_shares = [machines[m]["share"] for m in machine_ids]

# --------------------------------------------------
# Downtime reasons by machine type
# --------------------------------------------------
downtime_reasons = {
    "Fiber Laser": {
        "reasons": ["Overheating", "Beam Calibration", "Lens Replacement",
                     "Power Supply Fault", "Scheduled Maintenance", "Material Jam"],
        "weights": [0.25, 0.20, 0.15, 0.15, 0.15, 0.10],
    },
    "Press Brake": {
        "reasons": ["Die Change", "Hydraulic Issue", "Scheduled Maintenance",
                     "Material Jam", "Sensor Fault"],
        "weights": [0.30, 0.25, 0.20, 0.15, 0.10],
    },
    "CNC Mill": {
        "reasons": ["Tool Change", "Coolant Issue", "Scheduled Maintenance",
                     "Spindle Error", "Program Error"],
        "weights": [0.30, 0.20, 0.20, 0.15, 0.15],
    },
    "Welding": {
        "reasons": ["Wire Feed Jam", "Gas Flow Issue", "Scheduled Maintenance",
                     "Tip Replacement", "Sensor Fault"],
        "weights": [0.25, 0.25, 0.20, 0.15, 0.15],
    },
    "Paint Booth": {
        "reasons": ["Filter Change", "Nozzle Clog", "Scheduled Maintenance",
                     "Ventilation Issue", "Color Change"],
        "weights": [0.20, 0.20, 0.20, 0.20, 0.20],
    },
}

# --------------------------------------------------
# Operators and shifts
# --------------------------------------------------
operators = [f"OP{100+i}" for i in range(25)]
shifts = ["Day", "Swing", "Night"]
shift_weights = [0.40, 0.35, 0.25]

# Part numbers
parts = [f"PN-{1000+i}" for i in range(40)]

# --------------------------------------------------
# Build records
# --------------------------------------------------
print("Generating 8,000 production run records...")
records = []

for i in range(N):
    # Pick machine
    mid = np.random.choice(machine_ids, p=machine_shares)
    m = machines[mid]

    # Date: random day in 2023
    run_date = datetime(2023, 1, 1) + timedelta(days=int(np.random.randint(0, 365)))

    # Shift and operator
    shift = np.random.choice(shifts, p=shift_weights)
    operator = np.random.choice(operators)
    part = np.random.choice(parts)

    # Planned run time (minutes): 60-480 depending on job
    planned_minutes = int(np.random.choice([60, 90, 120, 180, 240, 360, 480],
                                            p=[0.05, 0.10, 0.25, 0.25, 0.20, 0.10, 0.05]))

    # --- OEE Components with noise ---
    avail_noise = np.random.normal(0, 0.06)
    perf_noise = np.random.normal(0, 0.05)
    qual_noise = np.random.normal(0, 0.03)

    availability = min(1.0, max(0.3, m["avail"] + avail_noise))
    performance = min(1.0, max(0.4, m["perf"] + perf_noise))
    quality = min(1.0, max(0.7, m["qual"] + qual_noise))

    # Actual run time = planned * availability
    actual_minutes = int(planned_minutes * availability)
    downtime = planned_minutes - actual_minutes

    # Parts
    ideal_cycle = round(np.random.uniform(2.0, 8.0), 1)  # minutes per part
    parts_target = int(planned_minutes / ideal_cycle)
    actual_cycle = round(ideal_cycle / performance, 1)
    parts_produced = int(actual_minutes / actual_cycle)
    defects = int(parts_produced * (1 - quality))
    good_parts = parts_produced - defects

    # OEE
    oee = round(availability * performance * quality * 100, 1)

    # Downtime reason (if any downtime)
    dt_reason = ""
    if downtime > 5:
        mtype = m["type"]
        dt_reason = np.random.choice(
            downtime_reasons[mtype]["reasons"],
            p=downtime_reasons[mtype]["weights"]
        )

    # Setup time
    setup = int(np.random.uniform(5, 30))

    # Queue time (fiber lasers have longer queues = bottleneck signal)
    if m["type"] == "Fiber Laser":
        queue = int(np.random.exponential(scale=45)) + 10
    else:
        queue = int(np.random.exponential(scale=15)) + 5
    queue = min(queue, 300)

    records.append({
        "run_id": f"R{500000 + i}",
        "run_date": run_date.strftime("%Y-%m-%d"),
        "machine_id": mid,
        "machine_name": m["name"],
        "machine_type": m["type"],
        "work_order": f"WO-{np.random.randint(10000, 99999)}",
        "part_number": part,
        "operator_id": operator,
        "shift": shift,
        "planned_run_minutes": planned_minutes,
        "actual_run_minutes": actual_minutes,
        "downtime_minutes": downtime,
        "downtime_reason": dt_reason,
        "setup_minutes": setup,
        "queue_minutes": queue,
        "ideal_cycle_time": ideal_cycle,
        "actual_cycle_time": actual_cycle,
        "parts_target": parts_target,
        "parts_produced": parts_produced,
        "good_parts": good_parts,
        "defect_count": defects,
        "availability_pct": round(availability * 100, 1),
        "performance_pct": round(performance * 100, 1),
        "quality_pct": round(quality * 100, 1),
        "oee_pct": oee,
    })

df = pd.DataFrame(records)
print(f"\nShape: {df.shape}")
print(f"\nMachine type distribution:")
print(df["machine_type"].value_counts())
print(f"\nOEE by machine type:")
print(df.groupby("machine_type")["oee_pct"].mean().round(1).sort_values())
print(f"\nAvg queue time by machine type:")
print(df.groupby("machine_type")["queue_minutes"].mean().round(1).sort_values(ascending=False))

df.to_csv("data/production_runs_raw.csv", index=False)
print(f"\nSaved {len(df)} records to data/production_runs_raw.csv")
