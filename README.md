# OT Predictive Maintenance & Cyber-Physical Anomaly Monitor

End-to-end **Condition-Based Maintenance (CBM)**, **Reliability Engineering (AMFE/MTBF/MTTR)**, and **OT Security Anomaly Detection** system built for a **High-Pressure Cooling & Hydraulic Pump Skid**.

## Baseline Reliability Benchmarks (SCADA Historian Analysis)
Extracted from 220,320 1-minute SCADA observations across 7 documented failure episodes:

| Reliability KPI | Baseline Value | Engineering Notes |
| :--- | :--- | :--- |
| **MTBF** (Mean Time Between Failures) | **374.68 hours** | ~15.6 days average continuous operation between outages |
| **MTTR** (Mean Time To Repair) | **34.49 hours** | Skewed by severe mechanical seizures (51.85 h & 139.85 h) |
| **Inherent Availability ($A_i$)** | **91.57%** | $A_i = \text{MTBF} / (\text{MTBF} + \text{MTTR})$ |

## Mapped SCADA Telemetry Channels
* `motor_current_a` — Drive motor phase current (A)
* `temp_bearing_de_c` / `temp_bearing_nde_c` — Drive-end & non-drive-end bearing temperatures (°C)
* `temp_hydraulic_oil_c` — Cooling/hydraulic oil temperature (°C)
* `vib_casing_rms_g` — Pump casing vibration RMS (g)
* `pressure_discharge_bar` — Discharge header pressure (bar)
* `flow_rate_lpm` — Cooling loop flow rate (L/min)

## Repository Structure
* `src/prepare_data.py` — SCADA cleaning, sensor mapping, and MTBF/MTTR extraction
* `src/build_fmea.py` — Automated AMFE/FMEA risk register generator (`S × O × D`)
* `reliability/AMFE_Pump_Skid_FMEA.xlsx` — Mechanical PdM & OT setpoint-tampering FMEA workbook
* `reliability/kpi_summary.csv` — Timestamped outage log for reliability KPI tracking
* `data/sample/pump_telemetry_slice.csv` — Lightweight 15,000-row telemetry slice (captures Events #1 & #2)
