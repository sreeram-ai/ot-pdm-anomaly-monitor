import pandas as pd

def evaluate_ot_physics_rules(df, w=15):
    out = df.copy()
    p_m = out["pressure_discharge_bar"].rolling(w, min_periods=1).mean()
    p_s = out["pressure_discharge_bar"].rolling(w, min_periods=1).std().fillna(0.0)
    i_m = out["motor_current_a"].rolling(w, min_periods=1).mean()
    i_s = out["motor_current_a"].rolling(w, min_periods=1).std().fillna(0.0)
    f_s = out["flow_rate_lpm"].rolling(w, min_periods=1).std().fillna(0.0)
    v_s = out["vib_casing_rms_g"].rolling(w, min_periods=1).std().fillna(0.0)
    norm = out["machine_status"] == "NORMAL"
    ib, isd = out.loc[norm, "motor_current_a"].mean(), out.loc[norm, "motor_current_a"].std() or 1.0
    psd = out.loc[norm, "pressure_discharge_bar"].std() or 1.0
    out["rule_pid_masked_drag"] = ((out["motor_current_a"] - ib) / isd > 2.5) & (p_s < 0.75 * psd)
    pz = (out["pressure_discharge_bar"] - p_m).abs() / (p_s + 1e-3)
    iz = (out["motor_current_a"] - i_m).abs() / (i_s + 1e-3)
    out["rule_plc_setpoint_tamper"] = (pz > 4.0) & (iz < 1.2) & norm
    out["rule_sensor_replay_spoof"] = ((v_s < 1e-5) | (f_s < 1e-4)) & (out["motor_current_a"] > 10) & (i_s > 0.05)
    out["ot_security_flag"] = out["rule_plc_setpoint_tamper"] | out["rule_sensor_replay_spoof"]
    return out
