import pandas as pd
import numpy as np
import sqlite3
import os

raw_path = "data/production_runs_raw.csv"
print(f"Loading {raw_path}...")
df = pd.read_csv(raw_path)
print(f"  Loaded {len(df)} rows, {len(df.columns)} columns")

# Parse date
df["run_date"] = pd.to_datetime(df["run_date"], errors="coerce")

# Clean strings
for col in ["run_id","machine_id","machine_name","machine_type","work_order",
            "part_number","operator_id","shift","downtime_reason"]:
    df[col] = df[col].astype(str).str.strip()
    df[col] = df[col].replace({"": np.nan, "nan": np.nan})

# Clean numerics
num_cols = ["planned_run_minutes","actual_run_minutes","downtime_minutes",
            "setup_minutes","queue_minutes","ideal_cycle_time","actual_cycle_time",
            "parts_target","parts_produced","good_parts","defect_count",
            "availability_pct","performance_pct","quality_pct","oee_pct"]
for col in num_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Feature: month and quarter
df["run_month"] = df["run_date"].dt.to_period("M").astype(str)
df["run_quarter"] = df["run_date"].dt.to_period("Q").astype(str)

# Feature: is_unplanned_downtime (exclude Scheduled Maintenance)
df["is_unplanned_dt"] = ((df["downtime_minutes"] > 5) & (df["downtime_reason"] != "Scheduled Maintenance")).astype(int)

# Feature: total non-productive time
df["non_productive_minutes"] = df["downtime_minutes"] + df["setup_minutes"] + df["queue_minutes"]

# Feature: defect rate
df["defect_rate_pct"] = round(100.0 * df["defect_count"] / df["parts_produced"].replace(0, np.nan), 1)

# Feature: OEE category
def oee_cat(val):
    if val >= 85: return "World Class"
    elif val >= 70: return "Good"
    elif val >= 55: return "Needs Improvement"
    else: return "Critical"
df["oee_category"] = df["oee_pct"].apply(oee_cat)

print(f"\n  OEE stats: min={df['oee_pct'].min()}, max={df['oee_pct'].max()}, mean={df['oee_pct'].mean():.1f}")
print(f"  OEE categories:")
print(df["oee_category"].value_counts().to_string())

# Convert date for SQLite
df["run_date"] = df["run_date"].dt.strftime("%Y-%m-%d")

# Save
db_path = "data/production.db"
if os.path.exists(db_path):
    os.remove(db_path)
conn = sqlite3.connect(db_path)
df.to_sql("production", conn, index=False, if_exists="replace")
row_count = pd.read_sql("SELECT COUNT(*) as cnt FROM production", conn).iloc[0, 0]
print(f"\n  Saved to {db_path}: {row_count} rows, {len(df.columns)} columns")
for i, col in enumerate(df.columns, 1):
    print(f"    {i:2d}. {col}")
conn.close()
print("\nDone.")
