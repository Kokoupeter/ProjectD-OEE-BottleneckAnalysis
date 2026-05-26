import pandas as pd
import numpy as np
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import os

db_path = "data/production.db"
vis_path = "visuals"
conn = sqlite3.connect(db_path)
sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 150

def run_query(f):
    with open(f, "r") as fh:
        return pd.read_sql_query(fh.read(), conn)

# ---- Q01: OEE by Machine ----
print("Q01: OEE by Machine Type")
df1 = run_query("queries/01_oee_by_machine.sql")
print(df1.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 6))
x = np.arange(len(df1))
w = 0.25
ax.bar(x - w, df1["avg_availability"], w, label="Availability", color="#3498db")
ax.bar(x, df1["avg_performance"], w, label="Performance", color="#f39c12")
ax.bar(x + w, df1["avg_quality"], w, label="Quality", color="#2ecc71")
ax.plot(x, df1["avg_oee"], "D-", color="#e74c3c", markersize=8, linewidth=2, label="OEE", zorder=5)
ax.set_xticks(x)
ax.set_xticklabels(df1["machine_type"], fontsize=10)
ax.set_ylabel("Percentage (%)", fontsize=12)
ax.set_title("OEE Breakdown by Machine Type — Fiber Laser is the Weak Link", fontsize=13, fontweight="bold")
ax.legend()
ax.set_ylim(50, 105)
for i, val in enumerate(df1["avg_oee"]):
    ax.text(i, val - 3, f"{val}%", ha="center", fontweight="bold", fontsize=10, color="#e74c3c")
plt.tight_layout()
plt.savefig(f"{vis_path}/01_oee_by_machine.png")
plt.close()
print("  -> Saved 01\n")

# ---- Q02: Downtime Analysis ----
print("Q02: Downtime Root Cause")
df2 = run_query("queries/02_downtime_analysis.sql")
print(df2.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 7))
df2_top = df2.head(12).sort_values("total_downtime_hrs", ascending=True)
labels = df2_top["machine_type"] + ": " + df2_top["downtime_reason"]
colors = ["#e74c3c" if "Fiber" in mt else "#3498db" for mt in df2_top["machine_type"]]
ax.barh(labels, df2_top["total_downtime_hrs"], color=colors, edgecolor="white")
ax.set_xlabel("Total Downtime (Hours)", fontsize=12)
ax.set_title("Top 12 Downtime Causes — Fiber Laser Dominates", fontsize=13, fontweight="bold")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color="#e74c3c", label="Fiber Laser"), Patch(color="#3498db", label="Other")])
plt.tight_layout()
plt.savefig(f"{vis_path}/02_downtime_analysis.png")
plt.close()
print("  -> Saved 02\n")

# ---- Q03: Bottleneck Evidence ----
print("Q03: Bottleneck Evidence")
df3 = run_query("queries/03_bottleneck_evidence.sql")
print(df3.to_string(index=False))

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
# Queue time
axes[0].bar(df3["machine_type"], df3["avg_queue_min"], color=["#e74c3c" if "Fiber" in m else "#3498db" for m in df3["machine_type"]])
axes[0].set_title("Avg Queue Time (min)", fontweight="bold")
axes[0].tick_params(axis="x", rotation=45)
# Throughput attainment
axes[1].bar(df3["machine_type"], df3["throughput_attain_pct"], color=["#e74c3c" if "Fiber" in m else "#3498db" for m in df3["machine_type"]])
axes[1].set_title("Throughput Attainment %", fontweight="bold")
axes[1].axhline(y=100, color="gray", linestyle="--")
axes[1].tick_params(axis="x", rotation=45)
# Non-productive %
axes[2].bar(df3["machine_type"], df3["non_prod_pct"], color=["#e74c3c" if "Fiber" in m else "#3498db" for m in df3["machine_type"]])
axes[2].set_title("Non-Productive Time %", fontweight="bold")
axes[2].tick_params(axis="x", rotation=45)
fig.suptitle("Bottleneck Evidence: Fiber Laser Fails All 3 Tests", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{vis_path}/03_bottleneck_evidence.png")
plt.close()
print("  -> Saved 03\n")

# ---- Q04: Monthly OEE Trend ----
print("Q04: Monthly OEE Trend")
df4 = run_query("queries/04_monthly_oee_trend.sql")
print(df4.to_string(index=False))

fig, ax = plt.subplots(figsize=(12, 6))
for mtype in df4["machine_type"].unique():
    sub = df4[df4["machine_type"] == mtype]
    style = {"linewidth": 3, "color": "#e74c3c"} if "Fiber" in mtype else {"linewidth": 1.5, "alpha": 0.6}
    ax.plot(sub["run_month"], sub["avg_oee"], "o-", label=mtype, markersize=4, **style)
ax.set_xlabel("Month", fontsize=12)
ax.set_ylabel("Average OEE (%)", fontsize=12)
ax.set_title("Monthly OEE Trend by Machine Type", fontsize=13, fontweight="bold")
ax.legend(loc="lower left", fontsize=9)
ax.tick_params(axis="x", rotation=45)
plt.tight_layout()
plt.savefig(f"{vis_path}/04_monthly_oee_trend.png")
plt.close()
print("  -> Saved 04\n")

# ---- Q05: Predictive Flags ----
print("Q05: Predictive Maintenance Flags")
df5 = run_query("queries/05_predictive_flags.sql")
print(df5.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 6))
df5_fl = df5[df5["machine_type"] == "Fiber Laser"].sort_values("avg_downtime", ascending=True)
colors = ["#c0392b" if mp > 30 else "#f39c12" for mp in df5_fl["major_pct"]]
labels = df5_fl["machine_name"] + ": " + df5_fl["downtime_reason"]
ax.barh(labels, df5_fl["avg_downtime"], color=colors, edgecolor="white")
for i, (val, mc) in enumerate(zip(df5_fl["avg_downtime"], df5_fl["major_incidents"])):
    ax.text(val + 0.5, i, f"{val} min | {mc} major", va="center", fontsize=9)
ax.set_xlabel("Avg Downtime per Incident (min)", fontsize=12)
ax.set_title("Fiber Laser Failure Patterns — Predictive Maintenance Targets", fontsize=13, fontweight="bold")
ax.legend(handles=[Patch(color="#c0392b", label=">30% major"), Patch(color="#f39c12", label="<30% major")])
plt.tight_layout()
plt.savefig(f"{vis_path}/05_predictive_flags.png")
plt.close()
print("  -> Saved 05\n")

conn.close()
print("ALL 5 QUERIES + CHARTS COMPLETE")
for f in sorted(os.listdir(vis_path)):
    print(f"  [OK] {vis_path}/{f}")
