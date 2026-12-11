import pandas as pd
import numpy as np
from pathlib import Path

# 1. Load raw Kaggle SCADA export
raw_path = Path("data/raw/sensor.csv")
df = pd.read_csv(raw_path)

# Parse timestamps and drop redundant index / dead sensor_15
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp").drop(columns=["Unnamed: 0", "sensor_15"], errors="ignore").reset_index(drop=True)

# 2. Extract exact failure episodes & reliability KPIs (MTBF, MTTR, Availability)
df["is_down"] = df["machine_status"] != "NORMAL"
df["state_block"] = (df["is_down"] != df["is_down"].shift()).cumsum()

blocks = (
    df.groupby("state_block")
    .agg(
        is_down=("is_down", "first"),
        start_time=("timestamp", "first"),
        end_time=("timestamp", "last"),
        duration_min=("timestamp", "count"),
    )
    .reset_index(drop=True)
)

down_events = blocks[blocks["is_down"]].copy()
down_events["event_id"] = range(1, len(down_events) + 1)
down_events["mttr_hours"] = (down_events["duration_min"] / 60.0).round(2)

# Calculate uptime between consecutive failures (MTBF)
down_events["prev_recovery_end"] = down_events["end_time"].shift(1)
down_events["uptime_before_fail_hours"] = (
    (down_events["start_time"] - down_events["prev_recovery_end"]).dt.total_seconds() / 3600.0
).round(2)

mtbf_hours = down_events["uptime_before_fail_hours"].dropna().mean()
mttr_hours = down_events["mttr_hours"].mean()
availability_pct = (mtbf_hours / (mtbf_hours + mttr_hours)) * 100.0

print(f"Total Failure Episodes Detected : {len(down_events)}")
print(f"Baseline MTBF                   : {mtbf_hours:.2f} hours")
print(f"Baseline MTTR                   : {mttr_hours:.2f} hours")
print(f"Inherent Availability (Ai)      : {availability_pct:.2f}%\n")
print(down_events[["event_id", "start_time", "end_time", "mttr_hours", "uptime_before_fail_hours"]])

# Save failure log & KPIs for Step 3 FMEA and Phase 2 dashboard
Path("reliability").mkdir(exist_ok=True)
down_events.to_csv("reliability/kpi_summary.csv", index=False)

# 3. Map clean sensors & impute brief 1-minute SCADA dropouts
sensor_map = {
    "sensor_05": "motor_current_a",
    "sensor_02": "temp_bearing_de_c",
    "sensor_03": "temp_bearing_nde_c",
    "sensor_11": "temp_hydraulic_oil_c",
    "sensor_00": "vib_casing_rms_g",
    "sensor_10": "pressure_discharge_bar",
    "sensor_04": "flow_rate_lpm",
}

clean_df = df[["timestamp", "machine_status"] + list(sensor_map.keys())].rename(columns=sensor_map)
feature_cols = list(sensor_map.values())
clean_df[feature_cols] = clean_df[feature_cols].ffill().bfill()

# 4. Export a 15,000-row (~10.4-day) slice capturing the first 2 full failure-recovery cycles
first_fail_idx = df.index[df["machine_status"] == "BROKEN"][0]
start_idx = max(0, first_fail_idx - 2500)
end_idx = min(len(clean_df), start_idx + 15000)

slice_df = clean_df.iloc[start_idx:end_idx].copy()
Path("data/sample").mkdir(parents=True, exist_ok=True)
slice_df.to_csv("data/sample/pump_telemetry_slice.csv", index=False)

print(f"\nExported {len(slice_df)} rows ({slice_df['timestamp'].min()} -> {slice_df['timestamp'].max()})")
print("Status breakdown in slice:\n", slice_df["machine_status"].value_counts())
