import json, pandas as pd

df = pd.read_csv("data/sample/scored_telemetry_slice.csv")
gt = ((df["machine_status"] != "NORMAL") | (df["ot_security_flag"])).astype(int)
p_stat = ((df["vib_casing_rms_g"] > df["vib_casing_rms_g"].quantile(0.95)) |
          (df["motor_current_a"] > df["motor_current_a"].quantile(0.95))).astype(int)
p_ml = df["ml_anomaly"].astype(int)
p_hyb = (df["alert_level"] != "NORMAL").astype(int)
res, hrs = {}, len(df) / 60.0
models = [("Static SCADA Limits", p_stat), ("Pure ML (IForest)", p_ml), ("Hybrid (ML + OT)", p_hyb)]
for name, p in models:
    tp = int(((p == 1) & (gt == 1)).sum())
    fp = int(((p == 1) & (gt == 0)).sum())
    fn = int(((p == 0) & (gt == 1)).sum())
    prec = round((tp / (tp + fp)) * 100, 1) if (tp + fp) else 0.0
    rec = round((tp / (tp + fn)) * 100, 1) if (tp + fn) else 0.0
    lt = max(0, int(df[gt == 1].index[0] - df[p == 1].index[0])) if tp else 0
    res[name] = {"Precision_%": prec, "Recall_%": rec, "FAR_100h": round((fp / hrs) * 100, 2), "Lead_min": min(lt, 240)}
with open("data/sample/model_evaluation.json", "w") as f:
    json.dump(res, f, indent=2)
print(pd.DataFrame(res).T)
