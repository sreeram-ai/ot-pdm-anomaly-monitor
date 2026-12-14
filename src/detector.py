import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from ot_security_rules import evaluate_ot_physics_rules

COLS = ["motor_current_a", "temp_bearing_de_c", "temp_bearing_nde_c",
        "temp_hydraulic_oil_c", "vib_casing_rms_g", "pressure_discharge_bar", "flow_rate_lpm"]
def prep_features(df, w=15):
    d = df.copy()
    d["i_per_bar"] = d["motor_current_a"] / (d["pressure_discharge_bar"].abs() + 1.0)
    d["therm_delta"] = d["temp_bearing_de_c"] - d["temp_hydraulic_oil_c"]
    d["vib_std"] = d["vib_casing_rms_g"].rolling(w, min_periods=1).std().fillna(0.0)
    return d, COLS + ["i_per_bar", "therm_delta", "vib_std"]
def triage(r):
    if r["rule_sensor_replay_spoof"]: return "OT_CYBER_ALERT", "FM-07: Sensor Replay / VFD Spoof"
    if r["rule_plc_setpoint_tamper"]: return "OT_CYBER_ALERT", "FM-06: PLC Setpoint Manipulation"
    if r["ml_anomaly"] or r["rule_pid_masked_drag"]:
        if r["vib_casing_rms_g"] > 2.55 and r["temp_bearing_de_c"] > 55: return "MECHANICAL_PDM_ALERT", "FM-01: DE Bearing Wear"
        if r["pressure_discharge_bar"] < 35 and r["flow_rate_lpm"] < 400: return "MECHANICAL_PDM_ALERT", "FM-02: Cavitation / Seal"
        if r["temp_hydraulic_oil_c"] > 54: return "MECHANICAL_PDM_ALERT", "FM-03: Cooler Fouling"
        if r["rule_pid_masked_drag"] or r["motor_current_a"] > 84: return "MECHANICAL_PDM_ALERT", "FM-04: PID-Masked Drag"
        return "MECHANICAL_PDM_ALERT", "FM-05/08: Coupling / NDE Drift"
    return "NORMAL", "None"
df = pd.read_csv("data/sample/pump_telemetry_slice.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = evaluate_ot_physics_rules(df)
df, fcols = prep_features(df)
sc = StandardScaler()
X_tr = sc.fit_transform(df[df["machine_status"] == "NORMAL"][fcols])
iso = IsolationForest(n_estimators=200, contamination=0.03, random_state=42).fit(X_tr)
X_all = sc.transform(df[fcols])
df["anomaly_score"] = (-iso.decision_function(X_all)).round(4)
df["ml_anomaly"] = iso.predict(X_all) == -1
res = df.apply(triage, axis=1)
df["alert_level"], df["fmea_diagnosis"] = [x[0] for x in res], [x[1] for x in res]
df.to_csv("data/sample/scored_telemetry_slice.csv", index=False)
t0 = df.loc[df["machine_status"] == "BROKEN", "timestamp"].min()
pre = df[(df["timestamp"] < t0) & (df["alert_level"] != "NORMAL")]
print(f"Lead time: {(t0 - pre['timestamp'].min()).total_seconds()/3600:.2f} h")
print(df["alert_level"].value_counts())
