import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="OT PdM & Cyber Monitor", layout="wide")
st.title("High-Pressure Pump Skid: PdM & OT Anomaly Monitor")
df = pd.read_csv("data/sample/scored_telemetry_slice.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
c1, c2, c3, c4 = st.columns(4)
c1.metric("Baseline MTBF", "374.68 h", "+47% Target")
c2.metric("Baseline MTTR", "34.49 h", "-65% Target")
c3.metric("Availability (Ai)", "91.57%", "97.8% Target")
c4.metric("OT Cyber Alerts", int((df["alert_level"] == "OT_CYBER_ALERT").sum()))
st.sidebar.header("Telemetry & Triage Controls")
mode = st.sidebar.selectbox("Filter Alert Level", ["ALL", "NORMAL", "MECHANICAL_PDM_ALERT", "OT_CYBER_ALERT"])
ch = st.sidebar.selectbox("Sensor Channel", ["motor_current_a", "vib_casing_rms_g", "temp_bearing_de_c", "pressure_discharge_bar", "flow_rate_lpm"])
view = df if mode == "ALL" else df[df["alert_level"] == mode]
cmap = {"NORMAL": "#2E86AB", "MECHANICAL_PDM_ALERT": "#F18F01", "OT_CYBER_ALERT": "#D7263D"}
fig = px.scatter(view.iloc[::3], x="timestamp", y=ch, color="alert_level", color_discrete_map=cmap,
                 hover_data=["machine_status", "anomaly_score", "fmea_diagnosis"], title=f"{ch} vs. Triage State")
st.plotly_chart(fig, use_container_width=True)
fig2 = px.line(df.iloc[::5], x="timestamp", y="anomaly_score", title="Isolation Forest Anomaly Score")
st.plotly_chart(fig2, use_container_width=True)
st.subheader("FMEA Diagnosis Summary & Filtered Alerts")
st.dataframe(view[view["alert_level"] != "NORMAL"]["fmea_diagnosis"].value_counts().reset_index())
cols = ["timestamp", "machine_status", "alert_level", "fmea_diagnosis", "anomaly_score"]
st.dataframe(view[view["alert_level"] != "NORMAL"][cols].tail(50), use_container_width=True)
import json, os
st.subheader("Model Validation: Hybrid vs. Static SCADA & Pure ML")
if os.path.exists("data/sample/model_evaluation.json"):
    st.dataframe(pd.DataFrame(json.load(open("data/sample/model_evaluation.json"))).T, use_container_width=True)
st.subheader("Engineering Standards Mapping (ISO 20816-3 & MITRE ICS)")
stds = [{"Rule": "vib_casing_rms_g", "Standard": "ISO 20816-3 (>15 kW)", "Criterion": "Zone C/D Vibration"},
        {"Rule": "rule_plc_setpoint_tamper", "Standard": "MITRE ICS T0836", "Criterion": "Modify Parameter"}]
stds.append({"Rule": "rule_sensor_replay_spoof", "Standard": "MITRE ICS T0856 / IEC 62443", "Criterion": "Spoof Telemetry"})
st.table(pd.DataFrame(stds))
st.subheader("GMAO / SAP PM Work-Order Generator")
alerts = df[df["alert_level"] != "NORMAL"].tail(25)
idx = st.selectbox("Select Incident for Maintenance Ticket:", alerts.index,
                   format_func=lambda i: f"[{df.loc[i, 'alert_level']}] {df.loc[i, 'timestamp']} | {df.loc[i, 'fmea_diagnosis']}")
r = df.loc[idx]
wo = (f"ORDEN GMAO: WO-P101A-{idx} | EQUIPO: Bomba P-101A\nFECHA: {r['timestamp']} | ALERTA: {r['alert_level']}\n"
      f"AMFE: {r['fmea_diagnosis']} | SCORE: {r['anomaly_score']:.3f}\n"
      f"TELEMETRIA: {r['motor_current_a']:.1f} A | {r['vib_casing_rms_g']:.2f} g | {r['pressure_discharge_bar']:.1f} bar\n")
wo += "PRL / LOTO: Bloqueo electrico Q1-P101A, despresurizacion y EPIs obligatorios."
st.code(wo, language="text")
st.download_button("Download GMAO Work Order (.txt)", wo, file_name=f"WO_P101A_{idx}.txt")
