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
