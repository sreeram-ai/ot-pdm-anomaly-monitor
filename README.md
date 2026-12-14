# OT PdM & Cyber-Physical Anomaly Monitor

Hybrid Predictive Maintenance (PdM) and Operational Technology (OT) anomaly detection system for a high-pressure industrial pump skid, combining unsupervised machine learning with deterministic PLC/SCADA physics rules.

## Live Interactive Dashboard
- **Streamlit Cloud App:** `https://ot-pdm-anomaly-monitor-5u4aqg7cqydjsjj3d8pzdk.streamlit.app/`
- **Capabilities:** Real-time SCADA telemetry playback, Isolation Forest anomaly scoring, FMEA (`FM-01`–`FM-08`) fault diagnosis, and OT cyber vs. mechanical alert triage.

## Hybrid ML & OT Physics Architecture
1. **Multivariate Anomaly Detection (`src/detector.py`):** Scikit-Learn `IsolationForest` trained on healthy `NORMAL` windows across 7 SCADA channels plus engineered current-to-pressure ratio, thermal delta, and rolling vibration volatility.
2. **Deterministic OT Security Rules (`src/ot_security_rules.py`):**
   - **PID-Masked Drag (`FM-01` / `FM-04`):** Flags rising motor current while closed-loop PID holds discharge pressure steady.
   - **PLC Setpoint Tampering (`FM-06`):** Flags decoupled discharge pressure step-changes unsupported by motor current.
   - **Sensor Replay / VFD Spoofing (`FM-07`):** Flags zero-variance vibration or flow flatlines during active motor load.

## Baseline Reliability KPIs & FMEA Coverage
| Metric | Baseline | Target | Notes |
| :--- | :---: | :---: | :--- |
| **MTBF** | `374.68 h` | `+47%` | Extracted from historical SCADA breakdown intervals |
| **MTTR** | `34.49 h` | `-65%` | Mean recovery duration across failure episodes |
| **Availability (Ai)** | `91.57%` | `97.8%` | Inherent availability (`MTBF / (MTBF + MTTR)`) |
| **OT Cyber Alerts** | `53` | `0` | Flagged across 15,000 operational minutes (`FM-06` / `FM-07`) |

Full 8-mode failure register (`FM-01`–`FM-08`) is documented in `reliability/AMFE_Pump_Skid_FMEA.xlsx`.

## Quick Start

    pip install -r requirements.txt
    python src/detector.py
    streamlit run app/streamlit_app.py
